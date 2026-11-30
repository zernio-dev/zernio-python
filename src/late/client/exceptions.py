"""
Custom exceptions for Late SDK.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from datetime import datetime


class LateError(Exception):
    """Base exception for Late SDK."""

    pass


class LateAPIError(LateError):
    """Exception raised for API errors."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)

    def __str__(self) -> str:
        # Surface field name + error code from the API envelope when present.
        # The API returns {error, type, code, param} on validation failures;
        # __str__ used to drop everything but `error`, leaving callers
        # (notably the MCP wrapper, which prints str(exc)) staring at
        # cryptic messages like "Number must be greater than 0" with no clue
        # which field tripped it.
        prefix = f"[{self.status_code}] " if self.status_code else ""
        suffix_parts: list[str] = []
        param = self.details.get("param") if self.details else None
        code = self.details.get("code") if self.details else None
        if param:
            suffix_parts.append(f"field: {param}")
        if code:
            suffix_parts.append(f"code: {code}")
        suffix = f" ({'; '.join(suffix_parts)})" if suffix_parts else ""
        return f"{prefix}{self.message}{suffix}"


class LateAuthenticationError(LateAPIError):
    """Exception raised for authentication errors (401)."""

    def __init__(
        self,
        message: str = "Authentication failed",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code=401, details=details)


class LateRateLimitError(LateAPIError):
    """Exception raised when rate limit is exceeded (429).

    `retry_after` is the API's Retry-After in seconds. It covers every 429:
    the Zernio API limit and platform quotas (Meta, Google, Reddit, ...),
    where `reset_time` (the Zernio API window) says nothing about when the
    platform accepts requests again.
    """

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        reset_time: datetime | None = None,
        limit: int | None = None,
        remaining: int | None = None,
        retry_after: float | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code=429, details=details)
        self.reset_time = reset_time
        self.limit = limit
        self.remaining = remaining
        self.retry_after = retry_after

    def __str__(self) -> str:
        base = super().__str__()
        if self.retry_after is not None:
            return f"{base} (retry after {math.ceil(self.retry_after)}s)"
        # The Zernio API window only times a 429 from the Zernio API itself.
        if self.reset_time and not self.details.get("platform"):
            return f"{base} (resets at {self.reset_time.isoformat()})"
        return base


class LateNotFoundError(LateAPIError):
    """Exception raised when a resource is not found (404)."""

    def __init__(
        self,
        message: str = "Resource not found",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code=404, details=details)


class LateForbiddenError(LateAPIError):
    """Exception raised for forbidden access (403)."""

    def __init__(
        self,
        message: str = "Access forbidden",
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code=403, details=details)


class LateTrackError(LateAPIError):
    """``track()`` could not deliver the event to the Zernio API.

    ``code`` is the API's machine-readable code, ``field`` the ``track()``
    argument at fault (``currency``, ``user.email``, ``profile_id``...), and
    ``status_code`` is None when the API could not be reached at all.
    Resending with the same ``event_id`` is safe: an event is never counted twice.
    """

    def __init__(
        self,
        message: str,
        *,
        event_id: str,
        attempts: int,
        status_code: int | None = None,
        details: dict[str, Any] | None = None,
        field: str | None = None,
        retry_after: float | None = None,
    ) -> None:
        super().__init__(message, status_code=status_code, details=details)
        self.event_id = event_id
        self.attempts = attempts
        self.field = field
        self.retry_after = retry_after
        self.code: str | None = self.details.get("code")

    def __reduce__(self) -> tuple[Any, ...]:
        # BaseException rebuilds from self.args alone, which lacks the
        # keyword-only arguments: pickling (Celery, multiprocessing) would fail.
        return (_rebuild_track_error, (self.__dict__,))

    def __str__(self) -> str:
        prefix = f"[{self.status_code}] " if self.status_code else ""
        context = [f"field: {self.field}"] if self.field else []
        if self.code:
            context.append(f"code: {self.code}")
        suffix = f" ({'; '.join(context)})" if context else ""
        text = f"{prefix}{self.message}{suffix}. event_id={self.event_id}"
        if self.attempts > 1:
            text += f", gave up after {self.attempts} attempts"
        if self.retry_after is not None:
            text += f", retry after {math.ceil(self.retry_after)}s"
        if (
            self.status_code is None
            or self.status_code in (409, 429)
            or (self.status_code >= 500)
        ):
            text += ". Resending with the same event_id is safe"
        return text


def _rebuild_track_error(state: dict[str, Any]) -> LateTrackError:
    error = LateTrackError.__new__(LateTrackError)
    error.__dict__.update(state)
    error.args = (state.get("message"),)
    return error


class LateValidationError(LateError):
    """Exception raised for client-side validation errors."""

    def __init__(self, message: str, field: str | None = None) -> None:
        self.field = field
        super().__init__(message)


class LateConnectionError(LateError):
    """Exception raised for connection errors."""

    pass


class LateTimeoutError(LateError):
    """Exception raised when a request times out."""

    pass


# ---------------------------------------------------------------------------
# Zernio-branded aliases (backwards-compatible, all old names still work)
# ---------------------------------------------------------------------------
ZernioError = LateError
ZernioAPIError = LateAPIError
ZernioAuthenticationError = LateAuthenticationError
ZernioRateLimitError = LateRateLimitError
ZernioNotFoundError = LateNotFoundError
ZernioForbiddenError = LateForbiddenError
ZernioValidationError = LateValidationError
ZernioConnectionError = LateConnectionError
ZernioTimeoutError = LateTimeoutError
ZernioTrackError = LateTrackError
