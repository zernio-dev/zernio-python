from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from typing_extensions import TypedDict

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    import httpx

    from .events import AttemptEvent, ResponseInfo


class CancelToken(Protocol):
    def is_set(self) -> bool: ...

    def wait(self, timeout: float | None = None) -> bool: ...


class CallOptions(TypedDict, total=False):
    headers: Mapping[str, str]
    idempotency_key: str
    timeout: float | None
    cancel: CancelToken
    max_retries: int
    deadline: float | None
    on_attempt: Callable[[AttemptEvent], None]
    on_response: Callable[[ResponseInfo], None]


class V2Options(TypedDict, total=False):
    base_url: str
    timeout: float | None
    max_retries: int
    deadline: float | None
    on_attempt: Callable[[AttemptEvent], None]
    async_transport: httpx.AsyncBaseTransport | None
    async_client: httpx.AsyncClient | None
