from __future__ import annotations

import asyncio
import json
import math
import random
import re
import threading
import time
import uuid
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from urllib.parse import quote

import httpx

from ..client.base import _retry_after_seconds, _unsendable_header_message
from ._generated.operations import OPERATIONS
from .errors import (
    ZernioV2Error,
    cancelled_error,
    connection_error,
    deadline_exceeded_error,
    error_from_response,
)
from .events import AttemptEvent, ResponseInfo, notify
from .options import CallOptions

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Callable, Iterator, Mapping

    from .events import AttemptReason
    from .operation import OperationSpec
    from .options import CancelToken

MAX_RETRY_WAIT_SECONDS = 60.0
BASE_BACKOFF_SECONDS = 0.5
MIN_ATTEMPT_SECONDS = 1.0
MIN_BUDGET_ATTEMPT_SECONDS = 0.01
CANCEL_CHECK_SECONDS = 0.05
_UNSENT_ERRORS = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
_PATH_PARAMETER = re.compile(r"\{([^}]+)\}")


@dataclass(frozen=True, kw_only=True)
class Connection:
    api_key: Callable[[], str]
    base_url: str
    headers: Mapping[str, str]
    timeout: float | None
    max_retries: int
    transport: httpx.BaseTransport | None
    async_transport: httpx.AsyncBaseTransport | None = None
    async_client: httpx.AsyncClient | None = None
    deadline: float | None = None
    on_attempt: Callable[[AttemptEvent], None] | None = None

    def __post_init__(self) -> None:
        if self.async_client is not None and self.async_transport is not None:
            raise ValueError("Pass either async_client or async_transport, not both.")


@dataclass(frozen=True, kw_only=True)
class RequestInput:
    path: Mapping[str, str] | None = None
    query: Mapping[str, object] | None = None
    body: object = None
    options: CallOptions = field(default_factory=CallOptions)


@dataclass(frozen=True, kw_only=True)
class Deadline:
    at: float
    error: Callable[[ZernioV2Error], Exception]
    floor: float = MIN_ATTEMPT_SECONDS


@dataclass(frozen=True)
class SentResponse:
    data: object
    headers: httpx.Headers
    status: int


@dataclass(frozen=True, kw_only=True)
class PreparedRequest:
    method: str
    url: str
    params: tuple[tuple[str, str], ...]
    headers: dict[str, str]
    content: bytes | None
    replay_safe: bool
    binary: bool


@dataclass(frozen=True)
class Answered:
    sent: SentResponse


@dataclass(frozen=True)
class Refused:
    error: ZernioV2Error
    retry_after: float | None


@dataclass(frozen=True)
class Unsent:
    error: ZernioV2Error


@dataclass(frozen=True)
class Lost:
    error: ZernioV2Error


Failure = Refused | Unsent | Lost
Outcome = Answered | Failure


@dataclass(frozen=True)
class RetryPlan:
    wait: float | None
    reason: AttemptReason


@dataclass(kw_only=True)
class Call:
    operation_id: str
    prepared: PreparedRequest
    timeout: float | None
    max_retries: int
    budget: float | None
    wait_deadline: Deadline | None
    cancel: CancelToken | None
    on_attempt: tuple[Callable[[AttemptEvent], None] | None, ...]
    on_response: Callable[[ResponseInfo], None] | None
    attempt: int = 1
    last_error: ZernioV2Error | None = None
    request_id: str | None = None
    budget_deadline: Deadline | None = field(init=False)
    deadline: Deadline | None = field(init=False)

    def __post_init__(self) -> None:
        self.budget_deadline = self.start_budget()
        self.deadline = earliest(self.wait_deadline, self.budget_deadline)

    def start_budget(self) -> Deadline | None:
        if self.budget is None:
            return None
        return Deadline(
            at=time.monotonic() + self.budget,
            error=self.budget_error,
            floor=MIN_BUDGET_ATTEMPT_SECONDS,
        )

    def budget_error(self, cause: ZernioV2Error | None) -> ZernioV2Error:
        return deadline_exceeded_error(
            budget=self.budget or 0.0, cause=cause, request_id=self.request_id
        )

    def cancelled(self) -> ZernioV2Error:
        return cancelled_error(cause=self.last_error, request_id=self.request_id)

    def check_before_attempt(self) -> None:
        if is_cancelled(self.cancel):
            raise self.cancelled()
        spent = self.budget_deadline
        if spent is not None and time.monotonic() >= spent.at:
            raise self.budget_error(self.last_error)

    def attempt_timeout(self) -> float | None:
        return bounded_timeout(self.timeout, self.deadline)

    def answered(self, answered: Answered) -> SentResponse:
        sent = answered.sent
        request_id = sent.headers.get("x-request-id")
        self.report(
            status=sent.status,
            error=None,
            plan=RetryPlan(None, "success"),
            request_id=request_id,
        )
        response = ResponseInfo(
            operation_id=self.operation_id,
            status=sent.status,
            request_id=request_id,
            headers=sent.headers,
        )
        notify((self.on_response,), response)
        return sent

    def failed(self, failure: Failure) -> float:
        if not self.cut_in_flight(failure):
            self.request_id = failure.error.request_id
        self.last_error = failure.error
        plan, stop = self.decide(failure)
        self.report(
            status=failure.error.status,
            error=failure.error,
            plan=plan,
            request_id=failure.error.request_id,
        )
        if stop is not None or plan.wait is None:
            raise stop or failure.error
        self.attempt += 1
        return plan.wait

    def cut_in_flight(self, failure: Failure) -> bool:
        return (
            failure.error.code == "timeout"
            and self.deadline is not None
            and time.monotonic() >= self.deadline.at
        )

    def decide(self, failure: Failure) -> tuple[RetryPlan, Exception | None]:
        plan = retry_plan(
            failure=failure,
            attempt=self.attempt,
            max_retries=self.max_retries,
            replay_safe=self.prepared.replay_safe,
        )
        if self.deadline is not None and cut_by_deadline(
            failure=failure,
            plan=plan,
            replay_safe=self.prepared.replay_safe,
            deadline=self.deadline,
        ):
            return RetryPlan(None, "deadline_exceeded"), self.deadline.error(
                failure.error
            )
        if plan.wait is not None and is_cancelled(self.cancel):
            return RetryPlan(None, "cancelled"), self.cancelled()
        return plan, None

    def report(
        self,
        *,
        status: int,
        error: ZernioV2Error | None,
        plan: RetryPlan,
        request_id: str | None,
    ) -> None:
        event = AttemptEvent(
            operation_id=self.operation_id,
            attempt=self.attempt,
            status=status,
            code=None if error is None else error.code,
            request_id=request_id,
            retryable=False if error is None else error.retryable,
            retry=plan.wait is not None,
            reason=plan.reason,
            wait_seconds=plan.wait,
        )
        notify(self.on_attempt, event)


def start_call(
    *,
    connection: Connection,
    operation_id: str,
    request: RequestInput,
    deadline: Deadline | None,
) -> Call:
    options = request.options
    return Call(
        operation_id=operation_id,
        prepared=prepare_request(
            connection=connection,
            operation=OPERATIONS[operation_id],
            request=request,
        ),
        timeout=timeout_of(connection, options),
        max_retries=retries_or(options.get("max_retries"), connection.max_retries),
        budget=budget_of(connection, options),
        wait_deadline=deadline,
        cancel=options.get("cancel"),
        on_attempt=(connection.on_attempt, options.get("on_attempt")),
        on_response=options.get("on_response"),
    )


def send_request(
    *,
    connection: Connection,
    operation_id: str,
    request: RequestInput,
    deadline: Deadline | None = None,
) -> SentResponse:
    call = start_call(
        connection=connection,
        operation_id=operation_id,
        request=request,
        deadline=deadline,
    )
    with _client(connection) as client:
        while True:
            call.check_before_attempt()
            outcome = _attempt(
                client=client, prepared=call.prepared, timeout=call.attempt_timeout()
            )
            if isinstance(outcome, Answered):
                return call.answered(outcome)
            pause(call, call.failed(outcome))


async def asend_request(
    *,
    connection: Connection,
    operation_id: str,
    request: RequestInput,
    deadline: Deadline | None = None,
) -> SentResponse:
    call = start_call(
        connection=connection,
        operation_id=operation_id,
        request=request,
        deadline=deadline,
    )
    async with _aclient(connection) as client:
        while True:
            call.check_before_attempt()
            outcome = await _aattempt(
                client=client, prepared=call.prepared, timeout=call.attempt_timeout()
            )
            if isinstance(outcome, Answered):
                return call.answered(outcome)
            await apause(call, call.failed(outcome))


def pause(call: Call, seconds: float) -> None:
    try:
        sleep(seconds, call.cancel)
    except ZernioV2Error:
        raise call.cancelled() from call.last_error


async def apause(call: Call, seconds: float) -> None:
    try:
        await asleep(seconds, call.cancel)
    except ZernioV2Error:
        raise call.cancelled() from call.last_error


def normalize_timeout(timeout: float | None) -> float | None:
    if timeout is None or timeout != timeout or timeout <= 0 or timeout == float("inf"):
        return None
    return float(timeout)


def timeout_of(connection: Connection, options: CallOptions) -> float | None:
    if "timeout" in options:
        return normalize_timeout(options["timeout"])
    return connection.timeout


def budget_of(connection: Connection, options: CallOptions) -> float | None:
    if "deadline" in options:
        return normalize_timeout(options["deadline"])
    return connection.deadline


def retries_or(value: object, fallback: int) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        return fallback
    return int(value)


def earliest(*deadlines: Deadline | None) -> Deadline | None:
    present = [deadline for deadline in deadlines if deadline is not None]
    return min(present, key=lambda deadline: deadline.at, default=None)


def bounded_timeout(timeout: float | None, deadline: Deadline | None) -> float | None:
    if deadline is None:
        return timeout
    remaining = max(deadline.at - time.monotonic(), deadline.floor)
    return remaining if timeout is None else min(timeout, remaining)


def prepare_request(
    *, connection: Connection, operation: OperationSpec, request: RequestInput
) -> PreparedRequest:
    options = request.options
    headers: dict[str, str] = {"Accept": "application/json"}
    for source in (connection.headers, options.get("headers") or {}):
        for name, value in source.items():
            set_header(headers, (name, value))
    set_header(headers, ("Authorization", f"Bearer {connection.api_key()}"))
    caller_key = options.get("idempotency_key") or header_value(
        options.get("headers") or {}, "Idempotency-Key"
    )
    idempotency_key = caller_key or (
        str(uuid.uuid4()) if operation.idempotency_required else None
    )
    if idempotency_key is not None:
        set_header(headers, ("Idempotency-Key", idempotency_key))
    content = None
    if request.body is not None:
        set_header(headers, ("Content-Type", "application/json"))
        content = json.dumps(request.body).encode()
    return PreparedRequest(
        method=operation.method,
        url=connection.base_url.rstrip("/")
        + resolve_path(operation.path, request.path),
        params=query_params(request.query),
        headers=headers,
        content=content,
        replay_safe=operation.replay_safe,
        binary=operation.binary,
    )


def resolve_path(template: str, values: Mapping[str, str] | None) -> str:
    def segment(match: re.Match[str]) -> str:
        name = match.group(1)
        value = (values or {}).get(name)
        text = "" if value is None else str(value)
        if text in ("", ".", ".."):
            raise ZernioV2Error(
                status=0,
                code="invalid_path_parameter",
                type="invalid_request_error",
                message=f'Path parameter "{name}" cannot be missing, empty, "." or "..".',
                retryable=False,
                param=name,
            )
        return quote(text, safe="")

    return _PATH_PARAMETER.sub(segment, template)


def query_params(query: Mapping[str, object] | None) -> tuple[tuple[str, str], ...]:
    params: list[tuple[str, str]] = []
    for name, value in (query or {}).items():
        items = value if isinstance(value, (list, tuple)) else [value]
        params.extend((name, query_value(item)) for item in items if item is not None)
    return tuple(params)


def query_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def set_header(headers: dict[str, str], header: tuple[str, str]) -> None:
    name, value = header
    problem = _unsendable_header_message(name, value)
    if problem is not None:
        raise ZernioV2Error(
            status=0,
            code="invalid_header",
            type="invalid_request_error",
            message=problem,
            retryable=False,
            param=name,
        )
    for existing in [key for key in headers if key.lower() == name.lower()]:
        del headers[existing]
    headers[name] = value


def header_value(headers: Mapping[str, str], name: str) -> str | None:
    return next(
        (value for key, value in headers.items() if key.lower() == name.lower()), None
    )


@contextmanager
def _client(connection: Connection) -> Iterator[httpx.Client]:
    client = httpx.Client(transport=connection.transport)
    try:
        yield client
    finally:
        if connection.transport is None:
            client.close()


@asynccontextmanager
async def _aclient(connection: Connection) -> AsyncIterator[httpx.AsyncClient]:
    if connection.async_client is not None:
        yield connection.async_client
        return
    client = httpx.AsyncClient(transport=connection.async_transport)
    try:
        yield client
    finally:
        if connection.async_transport is None:
            await client.aclose()


def _attempt(
    *, client: httpx.Client, prepared: PreparedRequest, timeout: float | None
) -> Outcome:
    try:
        response = client.request(
            prepared.method,
            prepared.url,
            params=prepared.params,
            headers=prepared.headers,
            content=prepared.content,
            timeout=httpx.Timeout(timeout),
        )
    except _UNSENT_ERRORS as error:
        return Unsent(_connection_failure(prepared, error))
    except httpx.TransportError as error:
        return Lost(_connection_failure(prepared, error))
    return outcome_of(response, binary=prepared.binary)


async def _aattempt(
    *, client: httpx.AsyncClient, prepared: PreparedRequest, timeout: float | None
) -> Outcome:
    try:
        response = await asyncio.wait_for(
            client.request(
                prepared.method,
                prepared.url,
                params=prepared.params,
                headers=prepared.headers,
                content=prepared.content,
                timeout=httpx.Timeout(timeout),
            ),
            timeout,
        )
    except _UNSENT_ERRORS as error:
        return Unsent(_connection_failure(prepared, error))
    except (httpx.TransportError, asyncio.TimeoutError) as error:
        return Lost(_connection_failure(prepared, error))
    return outcome_of(response, binary=prepared.binary)


def _connection_failure(prepared: PreparedRequest, error: Exception) -> ZernioV2Error:
    timed_out = isinstance(error, (httpx.TimeoutException, asyncio.TimeoutError))
    return connection_error(
        timed_out=timed_out, replay_safe=prepared.replay_safe, cause=error
    )


def outcome_of(response: httpx.Response, *, binary: bool) -> Outcome:
    if response.is_success:
        return Answered(
            SentResponse(
                success_body(response, binary=binary),
                response.headers,
                response.status_code,
            )
        )
    error = error_from_response(response)
    return Refused(error, retry_after_of(response, error))


def success_body(response: httpx.Response, *, binary: bool) -> object:
    if binary:
        return response.content
    if not response.content:
        return None
    try:
        body: object = response.json()
    except ValueError:
        return response.text
    return body


def retry_after_of(response: httpx.Response, error: ZernioV2Error) -> float | None:
    header = _retry_after_seconds(response.headers.get("Retry-After"))
    if header is not None:
        return header
    return error.retry_after


def cut_by_deadline(
    *, failure: Failure, plan: RetryPlan, replay_safe: bool, deadline: Deadline
) -> bool:
    if time.monotonic() + (plan.wait or 0.0) < deadline.at:
        return False
    if plan.wait is not None:
        return True
    wanted = wanted_retry(failure=failure, attempt=1, replay_safe=replay_safe)
    return wanted.wait is not None or failure.error.code == "timeout"


def retry_plan(
    *, failure: Failure, attempt: int, max_retries: int, replay_safe: bool
) -> RetryPlan:
    wanted = wanted_retry(failure=failure, attempt=attempt, replay_safe=replay_safe)
    if wanted.wait is None or attempt <= max_retries:
        return wanted
    return RetryPlan(None, "max_retries")


def wanted_retry(*, failure: Failure, attempt: int, replay_safe: bool) -> RetryPlan:
    if isinstance(failure, Refused):
        return refusal_retry(failure=failure, attempt=attempt, replay_safe=replay_safe)
    reason: AttemptReason = (
        "timeout" if failure.error.code == "timeout" else "network_error"
    )
    if isinstance(failure, Lost) and not replay_safe:
        return RetryPlan(None, "not_replay_safe")
    return RetryPlan(backoff_seconds(attempt), reason)


def refusal_retry(*, failure: Refused, attempt: int, replay_safe: bool) -> RetryPlan:
    reason = refusal_reason(failure.error, replay_safe=replay_safe)
    if reason in ("not_retryable", "not_replay_safe"):
        return RetryPlan(None, reason)
    if failure.retry_after is None:
        return RetryPlan(backoff_seconds(attempt), reason)
    if failure.retry_after > MAX_RETRY_WAIT_SECONDS:
        return RetryPlan(None, "retry_after_too_long")
    return RetryPlan(failure.retry_after, reason)


def refusal_reason(error: ZernioV2Error, *, replay_safe: bool) -> AttemptReason:
    if not replay_safe:
        if refused_before_any_work(error):
            return "rate_limited_before_work"
        return "not_replay_safe" if is_retryable_refusal(error) else "not_retryable"
    if not is_retryable_refusal(error):
        return "not_retryable"
    if error.status == 429:
        return "rate_limited"
    if error.status == 503:
        return "service_unavailable"
    return "retryable_error"


def is_retryable_refusal(error: ZernioV2Error) -> bool:
    return error.retryable or error.status in (429, 503)


def refused_before_any_work(error: ZernioV2Error) -> bool:
    return error.status == 429 and isinstance((error.details or {}).get("scope"), str)


def backoff_seconds(attempt: int) -> float:
    ceiling = BASE_BACKOFF_SECONDS * 2 ** (attempt - 1)
    return ceiling / 2 + random.random() * (ceiling / 2)


def is_cancelled(cancel: CancelToken | None) -> bool:
    return cancel is not None and cancel.is_set()


def raise_if_cancelled(cancel: CancelToken | None) -> None:
    if is_cancelled(cancel):
        raise cancelled_error()


def sleep(seconds: float, cancel: CancelToken | None) -> None:
    bounded = min(seconds, threading.TIMEOUT_MAX)
    if cancel is None:
        time.sleep(bounded)
    elif cancel.wait(bounded):
        raise cancelled_error()


async def asleep(seconds: float, cancel: CancelToken | None) -> None:
    if cancel is None:
        await asyncio.sleep(min(seconds, threading.TIMEOUT_MAX))
        return
    deadline = time.monotonic() + seconds
    while True:
        raise_if_cancelled(cancel)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return
        await asyncio.sleep(min(remaining, CANCEL_CHECK_SECONDS))
