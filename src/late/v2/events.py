from __future__ import annotations

import contextlib
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal, TypeVar

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    import httpx

AttemptReason = Literal[
    "success",
    "retryable_error",
    "rate_limited",
    "rate_limited_before_work",
    "service_unavailable",
    "network_error",
    "timeout",
    "not_retryable",
    "not_replay_safe",
    "max_retries",
    "retry_after_too_long",
    "deadline_exceeded",
    "cancelled",
]

Event = TypeVar("Event")


@dataclass(frozen=True, kw_only=True)
class AttemptEvent:
    operation_id: str
    attempt: int
    status: int
    code: str | None
    request_id: str | None
    retryable: bool
    retry: bool
    reason: AttemptReason
    wait_seconds: float | None


@dataclass(frozen=True, kw_only=True)
class ResponseInfo:
    operation_id: str
    status: int
    request_id: str | None
    headers: httpx.Headers


def notify(hooks: Iterable[Callable[[Event], None] | None], event: Event) -> None:
    for hook in hooks:
        if hook is None:
            continue
        with contextlib.suppress(Exception):
            hook(event)
