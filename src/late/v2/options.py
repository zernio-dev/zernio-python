from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from typing_extensions import TypedDict

if TYPE_CHECKING:
    from collections.abc import Mapping


class CancelToken(Protocol):
    def is_set(self) -> bool: ...

    def wait(self, timeout: float | None = None) -> bool: ...


class CallOptions(TypedDict, total=False):
    headers: Mapping[str, str]
    idempotency_key: str
    timeout: float | None
    cancel: CancelToken


class V2Options(TypedDict, total=False):
    base_url: str
    timeout: float | None
    max_retries: int
