from __future__ import annotations

import asyncio
import os
import re
import time
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from urllib.parse import quote

import httpx

from late.client.base import (
    BaseClient,
    _has_media,
    _retry_after_seconds,
    _unsendable_header_message,
    _unsendable_id_message,
)
from late.client.exceptions import LateAPIError
from late.mcp.auth import forget_rejected_token
from late.mcp.middleware.payment_required import billing_step
from late.mcp.middleware.rate_limit import wait_hint
from late.mcp.response_format import format_payload
from late.mcp.user_agent import mcp_user_agent
from late.mcp.v2.input_schema import (
    BODY_ARGUMENT,
    IDEMPOTENCY_ARGUMENT,
    IDEMPOTENCY_HEADER,
    argument_name,
)
from late.mcp.v2.structured import INVALID_ARGUMENTS, EnvelopeError

if TYPE_CHECKING:
    from late.mcp.v2.slim import Shape
    from late.mcp.v2.spec import JsonObject, Operation

API_URL_ENV = "ZERNIO_V2_API_URL"
DEFAULT_API_URL = "https://api.zernio.com/v2"
REQUEST_TIMEOUT_SECONDS = 30.0
TOTAL_BUDGET_SECONDS = 55.0
# The API copies a post's files before it answers: over a minute for a video of
# a few GB.
MEDIA_COPY_SECONDS = BaseClient.DEFAULT_PUBLISH_TIMEOUT
_MEDIA_COPYING_OPERATIONS = frozenset({"createPost", "updatePost"})
MIN_ATTEMPT_SECONDS = 5.0
MAX_ATTEMPTS = 3
MAX_RETRY_WAIT_SECONDS = 10.0
_REPLAY_SAFE_RETRIED_STATUSES = frozenset({429, 503})
_NEVER_SENT_ERRORS = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
_CHECK_RUNS_FIRST = (
    "Check the automation's runs with list_automation_runs before starting another, "
    "or the person may get the messages twice."
)
_JOB_LOCATION = re.compile(r"/jobs/([^/?#]+)/?(?:[?#]|$)")
_TEXT_CONTENT_TYPES = ("application/json", "+json", "text/")
_ERROR_FIELDS = (
    "code",
    "type",
    "message",
    "param",
    "issues",
    "accepted",
    "details",
    "requestId",
    "retryable",
    "docUrl",
)

Sleep = Callable[[float], Awaitable[None]]
Clock = Callable[[], float]


@dataclass(frozen=True)
class PreparedRequest:
    method: str
    path: str
    params: JsonObject = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    body: object = None
    idempotency_key: str | None = None
    starts_run: bool = False
    copies_media: bool = False

    @property
    def replay_safe(self) -> bool:
        return self.method == "GET" or self.idempotency_key is not None

    @property
    def replay_safe_after_lost_answer(self) -> bool:
        return self.replay_safe and not self.starts_run

    @property
    def total_seconds(self) -> float:
        return MEDIA_COPY_SECONDS if self.copies_media else TOTAL_BUDGET_SECONDS

    @property
    def attempt_seconds(self) -> float:
        # Cutting a keyed write early gains nothing: while the first run holds
        # the key, the replay is refused with a 409.
        if self.idempotency_key is not None or self.copies_media:
            return self.total_seconds
        return REQUEST_TIMEOUT_SECONDS


def api_url() -> str:
    return os.getenv(API_URL_ENV, DEFAULT_API_URL).rstrip("/")


def prepare_request(operation: Operation, arguments: JsonObject) -> PreparedRequest:
    path = operation.path
    params: JsonObject = {}
    headers: dict[str, str] = {}
    for parameter in operation.parameters:
        if parameter["name"].lower() == IDEMPOTENCY_HEADER:
            continue
        value = arguments.get(argument_name(parameter))
        if value is None:
            continue
        if parameter["in"] == "path":
            path = path.replace(
                "{" + parameter["name"] + "}",
                quote(
                    _sendable_id(str(value), argument=argument_name(parameter)),
                    safe="",
                ),
            )
        elif parameter["in"] == "query":
            params[parameter["name"]] = value
        elif parameter["in"] == "header":
            headers[parameter["name"]] = _sendable_header(
                parameter["name"], str(value), argument=argument_name(parameter)
            )
    idempotency_key = None
    if operation.needs_idempotency_key:
        idempotency_key = str(arguments.get(IDEMPOTENCY_ARGUMENT) or uuid.uuid4())
        headers["Idempotency-Key"] = _sendable_header(
            "Idempotency-Key", idempotency_key, argument=IDEMPOTENCY_ARGUMENT
        )
    body = arguments.get(BODY_ARGUMENT)
    return PreparedRequest(
        method=operation.method,
        path=path,
        params=params,
        headers=headers,
        body=body,
        idempotency_key=idempotency_key,
        starts_run=operation.starts_run,
        copies_media=operation.operation_id in _MEDIA_COPYING_OPERATIONS
        and _has_media(body),
    )


def _sendable_id(value: str, *, argument: str) -> str:
    problem = _unsendable_id_message(value)
    if problem is not None:
        raise EnvelopeError(
            {"code": INVALID_ARGUMENTS, "message": problem, "param": argument}
        )
    return value


def _sendable_header(name: str, value: str, *, argument: str) -> str:
    problem = _unsendable_header_message(name, value)
    if problem is not None:
        raise EnvelopeError(
            {
                "code": INVALID_ARGUMENTS,
                "message": f"{problem} Nothing was sent.",
                "param": argument,
            }
        )
    return value


async def send(
    request: PreparedRequest,
    *,
    bearer: str,
    sleep: Sleep = asyncio.sleep,
    clock: Clock = time.monotonic,
) -> httpx.Response:
    headers = {
        "Authorization": f"Bearer {bearer}",
        "Accept": "application/json",
        "User-Agent": mcp_user_agent(),
        **request.headers,
    }
    deadline = clock() + request.total_seconds
    async with httpx.AsyncClient(base_url=api_url()) as client:
        attempt = 1
        while True:
            try:
                response = await client.request(
                    request.method,
                    request.path,
                    params=request.params or None,
                    headers=headers,
                    json=request.body,
                    timeout=min(request.attempt_seconds, deadline - clock()),
                )
            except httpx.TransportError as exc:
                wait = _backoff_seconds(attempt)
                if not _may_resend(exc, request) or not _has_time(
                    attempt=attempt, wait=wait, remaining=deadline - clock()
                ):
                    raise EnvelopeError(_lost_answer(exc, request)) from exc
                await sleep(wait)
                attempt += 1
                continue
            wait_or_none = _retry_wait(response, request)
            if wait_or_none is None or not _has_time(
                attempt=attempt, wait=wait_or_none, remaining=deadline - clock()
            ):
                break
            await sleep(wait_or_none)
            attempt += 1
    if response.status_code == 401:
        forget_rejected_token(bearer)
    return response


def _has_time(*, attempt: int, wait: float, remaining: float) -> bool:
    return attempt < MAX_ATTEMPTS and remaining - wait >= MIN_ATTEMPT_SECONDS


def _may_resend(exc: httpx.TransportError, request: PreparedRequest) -> bool:
    return isinstance(exc, _NEVER_SENT_ERRORS) or request.replay_safe_after_lost_answer


def _backoff_seconds(attempt: int) -> float:
    return float(2 ** (attempt - 1))


def _retry_wait(response: httpx.Response, request: PreparedRequest) -> float | None:
    if not _is_retried(response, request):
        return None
    retry_after = _retry_after_seconds(response.headers.get("Retry-After"))
    if retry_after is None:
        return 1.0
    return retry_after if retry_after <= MAX_RETRY_WAIT_SECONDS else None


def _is_retried(response: httpx.Response, request: PreparedRequest) -> bool:
    if response.status_code == 429 and _refused_by_zernio_limit(response):
        return True
    if not request.replay_safe:
        return False
    if response.status_code in _REPLAY_SAFE_RETRIED_STATUSES:
        return True
    return response.status_code >= 500 and _error_of(response).get("retryable") is True


def _refused_by_zernio_limit(response: httpx.Response) -> bool:
    details = _error_of(response).get("details")
    return isinstance(details, dict) and isinstance(details.get("scope"), str)


def _lost_answer(exc: httpx.TransportError, request: PreparedRequest) -> JsonObject:
    if isinstance(exc, _NEVER_SENT_ERRORS):
        code, retryable = "api_unreachable", True
    else:
        code, retryable = "answer_lost", request.replay_safe_after_lost_answer
    return {
        "code": code,
        "message": _lost_answer_message(exc, request),
        "retryable": retryable,
    }


def _lost_answer_message(exc: httpx.TransportError, request: PreparedRequest) -> str:
    failure = type(exc).__name__
    if isinstance(exc, _NEVER_SENT_ERRORS):
        return f"The Zernio API could not be reached ({failure}). Nothing was sent; retry in a moment."
    if request.starts_run:
        return (
            f"The run may have started: the request was sent but its answer did not arrive ({failure}). "
            f"Long runs answer late and keep going. {_CHECK_RUNS_FIRST}"
        )
    if request.idempotency_key is not None:
        return (
            f"The request was sent but its answer was lost ({failure}). Retry with idempotencyKey "
            f"{request.idempotency_key}: the API runs it at most once."
        )
    if request.method == "GET":
        return f"The Zernio API did not answer ({failure}). Retry in a moment."
    return (
        f"The request was sent but its answer was lost ({failure}), so it may have been applied. "
        "Read the resource to check before sending it again."
    )


def body_of(response: httpx.Response) -> object:
    if not response.content:
        return None
    try:
        return response.json()
    except ValueError:
        return response.text[:2000]


def _error_of(response: httpx.Response) -> JsonObject:
    body = body_of(response)
    error = body.get("error") if isinstance(body, dict) else None
    return error if isinstance(error, dict) else {}


def answer_text(
    response: httpx.Response,
    request: PreparedRequest,
    *,
    shape: Shape | None = None,
) -> str:
    return format_payload(answer_of(response, request, shape=shape))


def answer_of(
    response: httpx.Response,
    request: PreparedRequest,
    *,
    shape: Shape | None = None,
) -> object:
    if response.status_code >= 400:
        raise EnvelopeError(error_envelope(response, request)) from _api_error(response)
    if _is_file(response):
        return _file_answer(response)
    body = body_of(response)
    if response.status_code == 202:
        return _accepted_answer(response, body)
    if body is None:
        return {"status": response.status_code}
    return body if shape is None else shape(body)


def _is_file(response: httpx.Response) -> bool:
    content_type = response.headers.get("Content-Type", "").lower()
    if not response.content or not content_type:
        return False
    return not any(marker in content_type for marker in _TEXT_CONTENT_TYPES)


def _file_answer(response: httpx.Response) -> JsonObject:
    return {
        "status": response.status_code,
        "contentType": response.headers.get("Content-Type"),
        "bytes": len(response.content),
        "next": "This operation answers a file, which a tool cannot return. Download it from the REST API.",
    }


def _accepted_answer(response: httpx.Response, body: object) -> object:
    if isinstance(body, dict) and "id" in body and "progress" in body:
        return _job_answer(body)
    match = _JOB_LOCATION.search(response.headers.get("Location", ""))
    if match is None:
        return {"status": response.status_code} if body is None else body
    return {"data": body, **_job_answer({"id": match.group(1)})}


def _job_answer(job: JsonObject) -> JsonObject:
    kept = {key: job[key] for key in ("id", "type", "status", "progress") if key in job}
    return {
        "job": kept,
        "next": f"The work runs in the background. Call get_job with jobId {job['id']} to follow it.",
    }


def _api_error(response: httpx.Response) -> LateAPIError:
    error = _error_of(response)
    message = error.get("message")
    return LateAPIError(
        message if isinstance(message, str) else f"HTTP {response.status_code}",
        status_code=response.status_code,
        details=error,
    )


def _resets_at(error: JsonObject) -> str | None:
    details = error.get("details")
    resets_at = details.get("resetsAt") if isinstance(details, dict) else None
    return resets_at if isinstance(resets_at, str) else None


def _payment_step(error: JsonObject) -> str | None:
    details = error.get("details")
    if not isinstance(details, dict):
        return None
    action = details.get("nextAction")
    asks_manager = (
        isinstance(action, dict) and action.get("type") == "ask_billing_manager"
    )
    return billing_step(
        may_fix=False if asks_manager else details.get("canAddCard"),
        dashboard_url=details.get("dashboardUrl"),
    )


def error_envelope(response: httpx.Response, request: PreparedRequest) -> JsonObject:
    error = _error_of(response)
    compact: JsonObject = {
        name: error[name]
        for name in _ERROR_FIELDS
        if error.get(name) not in (None, [], "")
    }
    if "message" not in compact:
        compact["message"] = f"Zernio API returned HTTP {response.status_code}"
    answer: JsonObject = {"status": response.status_code, **compact}
    if response.status_code == 429:
        retry_after = _retry_after_seconds(response.headers.get("Retry-After"))
        answer["next"] = wait_hint(retry_after, resets_at=_resets_at(error))
    elif response.status_code == 402:
        step = _payment_step(error)
        if step is not None:
            answer["next"] = step
    elif request.starts_run and error.get("retryable") is True:
        answer["next"] = _CHECK_RUNS_FIRST
        if error.get("code") == "idempotency_conflict":
            answer["message"] = (
                "An earlier start with this idempotencyKey has no saved answer yet, "
                "so its run may have started."
            )
            answer["retryable"] = False
    elif request.idempotency_key is not None and error.get("retryable") is True:
        answer["next"] = f"Retry with idempotencyKey {request.idempotency_key}."
    return answer
