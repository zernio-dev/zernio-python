from __future__ import annotations

import math
from typing import TYPE_CHECKING, Literal

import httpx
from typing_extensions import TypedDict

from ..client.base import _retry_after_seconds

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    from ._generated.types import Job
    from .json_value import JsonValue

JobFailureReason = Literal["failed", "timeout"]


class V2Issue(TypedDict):
    path: str
    code: str
    message: str


class ZernioV2Error(Exception):
    def __init__(
        self,
        *,
        status: int,
        code: str,
        type: str,
        message: str,
        retryable: bool,
        param: str | None = None,
        issues: list[V2Issue] | None = None,
        accepted: list[str] | None = None,
        details: dict[str, JsonValue] | None = None,
        request_id: str | None = None,
        doc_url: str | None = None,
        headers: httpx.Headers
        | Mapping[str, str]
        | Sequence[tuple[str, str]]
        | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.type = type
        self.message = message
        self.retryable = retryable
        self.param = param
        self.issues: list[V2Issue] = issues or []
        self.accepted = accepted
        self.details = details
        self.request_id = request_id
        self.doc_url = doc_url
        self.headers: httpx.Headers = (
            headers.copy()
            if isinstance(headers, httpx.Headers)
            else httpx.Headers(headers)
        )

    @property
    def retry_after(self) -> float | None:
        header = _retry_after_seconds(self.headers.get("Retry-After"))
        if header is not None:
            return header
        asked = (self.details or {}).get("retryAfterSeconds")
        if (
            isinstance(asked, (int, float))
            and not isinstance(asked, bool)
            and math.isfinite(asked)
            and asked >= 0
        ):
            return float(asked)
        if isinstance(self.__cause__, ZernioV2Error):
            return self.__cause__.retry_after
        return None

    def __reduce__(self) -> tuple[Callable[..., Exception], tuple[object, ...]]:
        fields = {
            "status": self.status,
            "code": self.code,
            "type": self.type,
            "message": self.message,
            "retryable": self.retryable,
            "param": self.param,
            "issues": self.issues,
            "accepted": self.accepted,
            "details": self.details,
            "request_id": self.request_id,
            "doc_url": self.doc_url,
            "headers": list(self.headers.multi_items()),
        }
        return (restore_error, (type(self), fields))


class ZernioV2JobError(Exception):
    def __init__(
        self, *, job_id: str, reason: JobFailureReason, job: Job | None
    ) -> None:
        super().__init__(_job_message(job_id=job_id, reason=reason, job=job))
        self.job_id = job_id
        self.reason = reason
        self.job = job

    def __reduce__(self) -> tuple[Callable[..., Exception], tuple[object, ...]]:
        fields = {"job_id": self.job_id, "reason": self.reason, "job": self.job}
        return (restore_error, (type(self), fields))


def restore_error(
    error_class: Callable[..., Exception], fields: dict[str, object]
) -> Exception:
    return error_class(**fields)


def _job_message(*, job_id: str, reason: JobFailureReason, job: Job | None) -> str:
    if reason == "timeout":
        return f"Job {job_id} did not finish in time"
    errors = job.get("errors") if job is not None else None
    first = errors[0] if isinstance(errors, list) and errors else None
    message = first.get("message") if isinstance(first, dict) else None
    return (
        f"Job {job_id} failed: {message}"
        if isinstance(message, str)
        else f"Job {job_id} failed"
    )


_NOT_IMPLEMENTED = 501


def _is_retryable_status(status: int) -> bool:
    return status == 429 or (status >= 500 and status != _NOT_IMPLEMENTED)


def error_from_response(response: httpx.Response) -> ZernioV2Error:
    envelope = _envelope_of(response)
    header_request_id = response.headers.get("x-request-id")
    code = envelope.get("code") if isinstance(envelope, dict) else None
    if not isinstance(envelope, dict) or not isinstance(code, str):
        return ZernioV2Error(
            status=response.status_code,
            code=f"http_{response.status_code}",
            type="api_error",
            message=envelope
            if isinstance(envelope, str)
            else f"HTTP {response.status_code} {response.reason_phrase}".strip(),
            retryable=_is_retryable_status(response.status_code),
            request_id=header_request_id,
            headers=response.headers,
        )
    return ZernioV2Error(
        status=response.status_code,
        code=code,
        type=_string(envelope.get("type")) or "api_error",
        message=_string(envelope.get("message")) or f"HTTP {response.status_code}",
        retryable=envelope.get("retryable") is True,
        param=_string(envelope.get("param")),
        issues=_issues(envelope.get("issues")),
        accepted=_strings(envelope.get("accepted")),
        details=_details(envelope.get("details")),
        request_id=_string(envelope.get("requestId")) or header_request_id,
        doc_url=_string(envelope.get("docUrl")),
        headers=response.headers,
    )


def connection_error(
    *, timed_out: bool, replay_safe: bool, cause: Exception
) -> ZernioV2Error:
    error = ZernioV2Error(
        status=0,
        code="timeout" if timed_out else "network_error",
        type="connection_error",
        message="The request timed out before the API answered"
        if timed_out
        else f"The API could not be reached: {cause}",
        retryable=replay_safe,
    )
    error.__cause__ = cause
    return error


def cancelled_error(
    *, cause: ZernioV2Error | None = None, request_id: str | None = None
) -> ZernioV2Error:
    error = ZernioV2Error(
        status=0,
        code="cancelled",
        type="cancelled",
        message="The call was cancelled by the caller",
        retryable=False,
        request_id=request_id,
        headers=cause.headers if cause is not None else None,
    )
    error.__cause__ = cause
    return error


def deadline_exceeded_error(
    *, budget: float, cause: ZernioV2Error | None, request_id: str | None
) -> ZernioV2Error:
    error = ZernioV2Error(
        status=0,
        code="deadline_exceeded",
        type="deadline_exceeded",
        message=f"The call did not finish within its {budget:g} s deadline",
        retryable=False,
        request_id=request_id,
        headers=cause.headers if cause is not None else None,
    )
    error.__cause__ = cause
    return error


def _envelope_of(response: httpx.Response) -> object:
    try:
        body: object = response.json()
    except ValueError:
        return None
    return body.get("error") if isinstance(body, dict) else None


def _string(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _strings(value: object) -> list[str] | None:
    if not isinstance(value, list):
        return None
    return [item for item in value if isinstance(item, str)]


def _details(value: object) -> dict[str, JsonValue] | None:
    return value if isinstance(value, dict) else None


def _issues(value: object) -> list[V2Issue]:
    if not isinstance(value, list):
        return []
    return [
        V2Issue(
            path=str(item.get("path", "")),
            code=str(item.get("code", "")),
            message=str(item.get("message", "")),
        )
        for item in value
        if isinstance(item, dict)
    ]
