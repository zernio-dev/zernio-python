from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
CursorLocation = Literal["query", "body"]


@dataclass(frozen=True, kw_only=True, slots=True)
class OperationSpec:
    method: HttpMethod
    path: str
    idempotency_required: bool = False
    cursor: CursorLocation | None = None
    job: bool = False
    binary: bool = False

    @property
    def replay_safe(self) -> bool:
        return self.method == "GET" or self.idempotency_required
