"""
Base HTTP client with sync/async support.
"""

from __future__ import annotations

import math
import re
import time
import uuid
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from importlib.metadata import PackageNotFoundError, version
from typing import TYPE_CHECKING, Any

import httpx

from .binary_response import BinaryResponse, is_json_content_type
from .exceptions import (
    LateAPIError,
    LateAuthenticationError,
    LateConnectionError,
    LateForbiddenError,
    LateNotFoundError,
    LateRateLimitError,
    LateTimeoutError,
    LateValidationError,
)
from .rate_limiter import RateLimiter

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Iterator


def _resolve_sdk_version() -> str:
    for dist_name in ("zernio-sdk", "late-sdk"):
        try:
            return version(dist_name)
        except PackageNotFoundError:
            continue
    return "0.0.0+unknown"


def _parse_error_body(response: httpx.Response) -> dict[str, Any]:
    """Best-effort parse of an error response body.

    Returns {} when the body is empty, when it isn't valid JSON (e.g. an
    HTML 401 from a proxy in front of the API), or when the parsed value
    isn't a dict.
    """
    if not response.content:
        return {}
    try:
        data = response.json()
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _retry_after_seconds(value: str | None) -> float | None:
    """Seconds from a Retry-After header: delay-seconds or an HTTP-date."""
    if not value:
        return None
    try:
        seconds = float(value)
    except ValueError:
        pass
    else:
        return max(0.0, seconds) if math.isfinite(seconds) else None
    try:
        when = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    return max(0.0, (when - datetime.now(timezone.utc)).total_seconds())


# What h11 (under httpx) sends: printable ASCII, with spaces or tabs only
# between other characters.
_UNSENDABLE_HEADER_CHAR = re.compile(r"[^\x20-\x7e\t]")
_SECRET_HEADER_HINTS = ("token", "authorization", "secret", "cookie", "api-key")
_HEADER_VALUE_FIXES = {
    "idempotency-key": "Use a plain ASCII key, e.g. a UUID.",
    "x-request-id": "Use a plain ASCII id, e.g. a UUID.",
}


def _check_header_value(name: str, value: str) -> None:
    """Raise LateValidationError when httpx/h11 could not send ``value``.

    httpx raised a bare UnicodeEncodeError for a caller's Idempotency-Key
    holding human text (Sentry ZERNIO-MCP-11) and h11 a LocalProtocolError for
    a leading or trailing space. The message names the header and the first
    offending character and position, never the value itself, and hides even
    the character for headers that carry secrets.
    """
    message = _unsendable_header_message(name, value)
    if message is not None:
        raise LateValidationError(message, field=name)


def _unsendable_header_message(name: str, value: str) -> str | None:
    bad = _UNSENDABLE_HEADER_CHAR.search(value)
    if bad:
        secret = any(hint in name.lower() for hint in _SECRET_HEADER_HINTS)
        char = "a character that cannot be sent" if secret else repr(bad.group())
        problem = f"a value with {char} at position {bad.start()}"
    elif value[:1] in (" ", "\t"):
        problem = "a value with leading whitespace"
    elif value[-1:] in (" ", "\t"):
        problem = "a value with trailing whitespace"
    else:
        return None
    fix = _HEADER_VALUE_FIXES.get(name.lower(), "Use a plain ASCII value.")
    return (
        f"{name} header value must contain only printable ASCII characters "
        f"(no accents, emoji, line breaks or leading/trailing spaces); got "
        f"{problem}. {fix}"
    )


# The characters httpx refuses in a URL.
_CONTROL_CHAR = re.compile(r"[\x00-\x1f\x7f]")


def _unsendable_id_message(value: str) -> str | None:
    bad = _CONTROL_CHAR.search(value)
    if bad is None:
        return None
    return (
        f"An id in this call has {bad.group()!r} at position {bad.start()}. Ids cannot "
        "contain line breaks, tabs or other control characters. Nothing was sent; "
        "send the id again without them."
    )


def _check_path(path: str) -> None:
    """Raise LateValidationError when an id in ``path`` holds a control character.

    httpx raised an InvalidURL that gave a position in the whole URL, which
    the caller never sees.
    """
    for segment in path.split("/"):
        message = _unsendable_id_message(segment)
        if message is not None:
            raise LateValidationError(message)


def _with_request_id(headers: dict[str, str] | None) -> dict[str, str]:
    merged = dict(headers or {})
    for name, value in merged.items():
        if isinstance(value, str):
            _check_header_value(name, value)
    merged.setdefault("x-request-id", str(uuid.uuid4()))
    return merged


# Raw-bytes POST bodies (e.g. KYC document uploads) must override the client's
# default JSON Content-Type.
_OCTET_STREAM_HEADERS = {"Content-Type": "application/octet-stream"}

_LONG_RUNNING_POST_PATHS = frozenset(
    {
        "/v1/ads/boost",
        "/v1/ads/call",
        "/v1/ads/create",
        "/v1/ads/ctwa",
        "/v1/ads/messaging",
        "/v1/ads/videos",
        "/v1/media/prepare",
    }
)
_LONG_RUNNING_POST_PATH_PATTERN = re.compile(
    r"/v1/(?:ads/(?:ad-sets/|campaigns/)?[^/]+/duplicate|posts/[^/]+/retry)"
)
_LONG_RUNNING_UPDATE_PREFIX = "/v1/ads/"
_POST_PATH = re.compile(r"/v1/posts(?:/[^/]+)?")


def _has_media(data: object) -> bool:
    if not isinstance(data, dict):
        return False
    targets = data.get("platforms")
    return bool(data.get("mediaItems")) or any(
        isinstance(target, dict) and target.get("customMedia")
        for target in (targets if isinstance(targets, list) else ())
    )


def _copies_media(method: str, path: str, data: dict[str, Any] | None) -> bool:
    """Whether the API copies the post's files before it answers: a video of a
    few GB takes over a minute."""
    return (
        method in ("POST", "PUT")
        and _POST_PATH.fullmatch(path) is not None
        and _has_media(data)
    )


def _runs_long_inside_request(
    method: str, path: str, data: dict[str, Any] | None
) -> bool:
    if isinstance(data, dict) and data.get("publishNow"):
        return True
    if _copies_media(method, path, data):
        return True
    if method == "POST":
        return path in _LONG_RUNNING_POST_PATHS or bool(
            _LONG_RUNNING_POST_PATH_PATTERN.fullmatch(path)
        )
    return method in ("PUT", "PATCH") and path.startswith(_LONG_RUNNING_UPDATE_PREFIX)


def _not_retried_message(
    method: str, path: str, problem: str, error: httpx.TransportError
) -> str:
    return (
        f"{method.upper()} {path} {problem} and was NOT retried: the request may "
        f"have completed server-side. Check before retrying; retrying may repeat "
        f"it or create a duplicate. ({error})"
    )


class BaseClient:
    """
    Base HTTP client supporting both sync and async operations.

    Uses HTTPX for modern Python HTTP with connection pooling,
    automatic retries, and full HTTP/2 support.
    """

    DEFAULT_BASE_URL = "https://zernio.com/api"
    DEFAULT_TIMEOUT = 30.0
    # A publishNow create runs the whole cross-platform publish inside the
    # request. One measured Threads publish took 222s against DEFAULT_TIMEOUT's
    # 30s, so httpx aborted while the server was still working and the retry
    # loop replayed the POST - two live posts, and a 409 for the one that
    # actually published.
    DEFAULT_PUBLISH_TIMEOUT = 300.0
    DEFAULT_MAX_RETRIES = 3
    SDK_VERSION = _resolve_sdk_version()

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        publish_timeout: float = DEFAULT_PUBLISH_TIMEOUT,
        transport: httpx.BaseTransport | None = None,
        async_transport: httpx.AsyncBaseTransport | None = None,
        async_client: httpx.AsyncClient | None = None,
        user_agent: str | None = None,
    ) -> None:
        """
        Initialize the base client.

        Args:
            api_key: Late API key for authentication
            base_url: Base URL for the API (default: https://zernio.com/api)
            timeout: Request timeout in seconds (default: 30)
            max_retries: Maximum total attempts (default: 3). Zero sends once.
            publish_timeout: Timeout in seconds for writes that do their work
                              inside the request and can outlast `timeout`:
                              publishNow creates and updates, creates and
                              updates of posts with media, post retries, ad
                              creates, updates and duplicates, ad video uploads
                              and media prepares
                              (default: 300)
            transport: Sync transport shared across requests and clients, so
                       connections and TLS sessions are reused. The caller owns
                       it: the client never closes it. Default: a new
                       connection per request.
            async_transport: Async transport shared across requests and clients,
                             so connections and TLS sessions are reused without
                             sharing cookies or default headers across tenants.
                             The caller owns it: the client never closes it.
                             Mutually exclusive with `async_client`.
            async_client: Pre-configured `httpx.AsyncClient` shared across
                          requests. The caller owns it: the client never closes
                          it. Mutually exclusive with `async_transport`. Prefer
                          `async_transport` when sharing across multiple API
                          keys/tenants, as `httpx.AsyncClient` shares a cookie
                          jar and default headers across requests.
            user_agent: Product token of the integration built on the SDK,
                        sent ahead of the SDK's own in the User-Agent header
                        (e.g. "my-app/1.2" sends "my-app/1.2 late-python-sdk/<ver>")
        """
        if not api_key:
            raise ValueError("API key is required")
        if async_client is not None and async_transport is not None:
            raise ValueError("Pass either async_client or async_transport, not both.")

        self.api_key = api_key
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.publish_timeout = publish_timeout
        self._transport = transport
        self._async_transport = async_transport
        self._async_client_override = async_client
        self._rate_limiter = RateLimiter()

        self._headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": " ".join(
                filter(None, [user_agent, f"late-python-sdk/{self.SDK_VERSION}"])
            ),
        }

    def _resolve_timeout(
        self, method: str, path: str, data: dict[str, Any] | None
    ) -> float:
        """
        Pick the request timeout from the path and, for posts, by sniffing
        publishNow out of the JSON body.

        Sniffing a domain field in the transport layer is a deliberate stopgap.
        It is the only place that covers all three publish callers at once - the
        hand-written posts.create, the generated create_post, and the MCP server -
        and it survives regeneration, which base.py does and _generated/ does not.
        The proper fix is for scripts/generate_resources.py to emit an explicit
        timeout= on publish-capable operations; that needs a 58-file regen and is
        deliberately out of scope here.
        """
        if _runs_long_inside_request(method, path, data):
            return max(self.timeout, self.publish_timeout)
        return self.timeout

    @property
    def rate_limit_info(self) -> dict[str, Any]:
        """Get current rate limit information."""
        info = self._rate_limiter.info
        return {
            "limit": info.limit,
            "remaining": info.remaining,
            "reset": info.reset.isoformat() if info.reset else None,
        }

    # =========================================================================
    # Sync Client
    # =========================================================================

    @contextmanager
    def _sync_client(
        self, headers: dict[str, str] | None = None
    ) -> Iterator[httpx.Client]:
        """Create a sync HTTP client context."""
        client = httpx.Client(
            base_url=self.base_url,
            headers=self._headers if headers is None else headers,
            timeout=self.timeout,
            transport=self._transport,
        )
        try:
            yield client
        finally:
            # Closing a client closes its transport, and a shared one belongs
            # to the caller.
            if self._transport is None:
                client.close()

    def _handle_response(self, response: httpx.Response) -> dict[str, Any]:
        """Handle HTTP response and raise appropriate exceptions."""
        # Update rate limit info
        self._rate_limiter.update_from_headers(response.headers)

        # Handle errors
        if response.status_code == 401:
            error_data = _parse_error_body(response)
            raise LateAuthenticationError(
                error_data.get("error", "Invalid API key"), details=error_data
            )

        if response.status_code == 403:
            error_data = _parse_error_body(response)
            raise LateForbiddenError(
                error_data.get("error", "Access forbidden - check your plan"),
                details=error_data,
            )

        if response.status_code == 404:
            error_data = _parse_error_body(response)
            raise LateNotFoundError(
                error_data.get("error", "Resource not found"), details=error_data
            )

        if response.status_code == 429:
            error_data = _parse_error_body(response)
            raise LateRateLimitError(
                error_data.get("error") or "Rate limit exceeded",
                reset_time=self._rate_limiter.reset_time,
                limit=self._rate_limiter.limit,
                remaining=self._rate_limiter.remaining,
                retry_after=_retry_after_seconds(response.headers.get("Retry-After")),
                details=error_data,
            )

        if response.status_code >= 400:
            error_data = _parse_error_body(response)
            # Pass the entire response body through as `details` so callers
            # (and __str__) can surface the field name (`param`), the stable
            # error code (`code`), and platform-specific context. The API
            # returns `{error, type, code, param, ...}` at the top level -
            # not nested under a `details` key - so the previous
            # `error_data.get("details")` was always None.
            raise LateAPIError(
                message=error_data.get("error", f"HTTP {response.status_code}"),
                status_code=response.status_code,
                details=error_data,
            )

        # Return parsed JSON, the raw bytes of a file, or an empty dict
        if not response.content:
            return {}
        if is_json_content_type(response.headers.get("content-type")):
            return response.json()  # type: ignore[no-any-return]
        return BinaryResponse.from_response(response)

    def _request_with_retry(
        self,
        client: httpx.Client,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Make a request with automatic retry on transient errors."""
        last_error: Exception | None = None

        # Mint the id once, outside the loop: every attempt must carry the SAME
        # x-request-id or the server cannot match a replay to the original. httpx
        # copies this dict per attempt rather than mutating it, so one assignment
        # here is genuinely reused. setdefault keeps a caller-supplied id.
        kwargs["headers"] = _with_request_id(kwargs.get("headers"))
        _check_path(path)

        for attempt in range(1 if self.max_retries == 0 else self.max_retries):
            try:
                response = client.request(method, path, **kwargs)
                return self._handle_response(response)

            except LateRateLimitError:
                # Don't retry rate limit errors, let caller handle
                raise

            except (LateAuthenticationError, LateNotFoundError, LateForbiddenError):
                # Don't retry client errors
                raise

            except httpx.TimeoutException as e:
                if method.upper() == "POST" or _runs_long_inside_request(
                    method.upper(), path, kwargs.get("json")
                ):
                    last_error = LateTimeoutError(
                        _not_retried_message(method, path, "timed out", e)
                    )
                    # A POST that timed out client-side may have fully succeeded server-side:
                    # replaying it creates a second live post. The server keys idempotency on
                    # x-request-id, but its content-hash dedup runs first and answers 409 while
                    # the original is still publishing, so the window is unreachable. Other
                    # PUT, PATCH and DELETE stay retryable - they are idempotent by contract.
                    raise last_error from e
                last_error = LateTimeoutError(f"Request timed out: {e}")

            except httpx.ConnectError as e:
                last_error = LateConnectionError(f"Connection failed: {e}")

            except (httpx.NetworkError, httpx.RemoteProtocolError) as e:
                # The connection dropped after the request went out, so the same
                # rule as a timeout applies: the API may have done the work.
                if method.upper() == "POST" or _runs_long_inside_request(
                    method.upper(), path, kwargs.get("json")
                ):
                    raise LateConnectionError(
                        _not_retried_message(method, path, "lost its connection", e)
                    ) from e
                last_error = LateConnectionError(f"Connection lost: {e}")

            except httpx.HTTPStatusError:
                # Already handled in _handle_response
                raise

            # Exponential backoff
            if attempt < self.max_retries - 1:
                wait_time = (2**attempt) * 0.5
                time.sleep(wait_time)

        if last_error:
            raise last_error
        raise LateAPIError("Request failed after retries")

    def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make a sync GET request."""
        with self._sync_client() as client:
            return self._request_with_retry(
                client, "GET", path, params=params, headers=headers
            )

    def _post(
        self,
        path: str,
        data: dict[str, Any] | None = None,
        files: dict[str, Any] | list[tuple[str, Any]] | None = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        content: bytes | None = None,
    ) -> dict[str, Any]:
        """Make a sync POST request."""
        if files:
            # For file uploads, create a fresh client without Content-Type
            # (httpx sets the correct multipart Content-Type automatically)
            client_headers = {
                k: v for k, v in self._headers.items() if k != "Content-Type"
            }
            with self._sync_client(client_headers) as client:
                return self._request_with_retry(
                    client, "POST", path, files=files, params=params, headers=headers
                )

        if content is not None:
            with self._sync_client() as client:
                return self._request_with_retry(
                    client,
                    "POST",
                    path,
                    content=content,
                    params=params,
                    headers={**_OCTET_STREAM_HEADERS, **(headers or {})},
                )

        with self._sync_client() as client:
            return self._request_with_retry(
                client,
                "POST",
                path,
                json=data,
                params=params,
                headers=headers,
                timeout=self._resolve_timeout("POST", path, data),
            )

    def _put(
        self,
        path: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make a sync PUT request.

        Accepts both ``data`` (JSON body) and ``params`` (query string). Some
        write endpoints take a body plus query params, e.g. GBP updates carry
        the payload in the body and a ``locationId`` query param that selects
        which location the write targets; without it the API falls back to the
        account's stored location.
        """
        with self._sync_client() as client:
            return self._request_with_retry(
                client,
                "PUT",
                path,
                json=data,
                params=params,
                headers=headers,
                timeout=self._resolve_timeout("PUT", path, data),
            )

    def _patch(
        self,
        path: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make a sync PATCH request.

        Accepts both ``data`` (JSON body) and ``params`` (query string).
        Most PATCH endpoints use a body, but a few (e.g. the Telegram
        connect poll) use query params only — both must work.
        """
        with self._sync_client() as client:
            return self._request_with_retry(
                client,
                "PATCH",
                path,
                json=data,
                params=params,
                headers=headers,
                timeout=self._resolve_timeout("PATCH", path, data),
            )

    def _delete(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make a sync DELETE request.

        ``data`` is sent as the JSON body: some DELETE endpoints take their
        input there (e.g. the list of ids to remove), not in the query string.
        """
        with self._sync_client() as client:
            return self._request_with_retry(
                client, "DELETE", path, params=params, json=data, headers=headers
            )

    # =========================================================================
    # Async Client
    # =========================================================================

    def _async_request_url(self, path: str) -> str:
        """Resolve relative paths against ``base_url`` for a caller-owned AsyncClient."""
        if self._async_client_override is not None and not path.startswith(
            ("http://", "https://")
        ):
            return f"{self.base_url}/{path.lstrip('/')}"
        return path

    @staticmethod
    def _merge_headers(
        base: dict[str, str], override: dict[str, str] | None
    ) -> dict[str, str]:
        """Merge per-request headers over default headers, case-insensitively."""
        if not override:
            return dict(base)
        override_lower = {k.lower() for k in override}
        merged = {k: v for k, v in base.items() if k.lower() not in override_lower}
        merged.update(override)
        return merged

    @asynccontextmanager
    async def _async_client(
        self, headers: dict[str, str] | None = None
    ) -> AsyncIterator[httpx.AsyncClient]:
        """Create an async HTTP client context."""
        if self._async_client_override is not None:
            yield self._async_client_override
            return
        client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=self._headers if headers is None else headers,
            timeout=self.timeout,
            transport=self._async_transport,
        )
        try:
            yield client
        finally:
            # Closing a client closes its transport, and a shared one belongs
            # to the caller.
            if self._async_transport is None:
                await client.aclose()

    async def _arequest_with_retry(
        self,
        client: httpx.AsyncClient,
        method: str,
        path: str,
        *,
        _default_headers: dict[str, str] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Make an async request with automatic retry on transient errors."""
        import asyncio

        last_error: Exception | None = None

        # Mint the id once, outside the loop: every attempt must carry the SAME
        # x-request-id or the server cannot match a replay to the original. httpx
        # copies this dict per attempt rather than mutating it, so one assignment
        # here is genuinely reused. setdefault keeps a caller-supplied id.
        request_headers = kwargs.get("headers")
        if self._async_client_override is not None:
            base = self._headers if _default_headers is None else _default_headers
            request_headers = self._merge_headers(base, request_headers)
            kwargs.setdefault("timeout", self.timeout)
        kwargs["headers"] = _with_request_id(request_headers)
        _check_path(path)
        request_url = self._async_request_url(path)

        for attempt in range(1 if self.max_retries == 0 else self.max_retries):
            try:
                if (
                    self._async_client_override is not None
                    and "files" in kwargs
                    and "content-type" in client.headers
                ):
                    # Build directly so a default Content-Type on the caller's
                    # AsyncClient does not override httpx's multipart boundary.
                    request = httpx.Request(
                        method,
                        request_url,
                        params=kwargs.get("params"),
                        files=kwargs["files"],
                        headers=kwargs["headers"],
                        extensions={
                            "timeout": httpx.Timeout(kwargs["timeout"]).as_dict()
                        },
                    )
                    response = await client.send(request)
                else:
                    response = await client.request(method, request_url, **kwargs)
                return self._handle_response(response)

            except LateRateLimitError:
                raise

            except (LateAuthenticationError, LateNotFoundError, LateForbiddenError):
                raise

            except httpx.TimeoutException as e:
                if method.upper() == "POST" or _runs_long_inside_request(
                    method.upper(), path, kwargs.get("json")
                ):
                    last_error = LateTimeoutError(
                        _not_retried_message(method, path, "timed out", e)
                    )
                    # A POST that timed out client-side may have fully succeeded server-side:
                    # replaying it creates a second live post. The server keys idempotency on
                    # x-request-id, but its content-hash dedup runs first and answers 409 while
                    # the original is still publishing, so the window is unreachable. Other
                    # PUT, PATCH and DELETE stay retryable - they are idempotent by contract.
                    raise last_error from e
                last_error = LateTimeoutError(f"Request timed out: {e}")

            except httpx.ConnectError as e:
                last_error = LateConnectionError(f"Connection failed: {e}")

            except (httpx.NetworkError, httpx.RemoteProtocolError) as e:
                # The connection dropped after the request went out, so the same
                # rule as a timeout applies: the API may have done the work.
                if method.upper() == "POST" or _runs_long_inside_request(
                    method.upper(), path, kwargs.get("json")
                ):
                    raise LateConnectionError(
                        _not_retried_message(method, path, "lost its connection", e)
                    ) from e
                last_error = LateConnectionError(f"Connection lost: {e}")

            except httpx.HTTPStatusError:
                raise

            # Exponential backoff
            if attempt < self.max_retries - 1:
                wait_time = (2**attempt) * 0.5
                await asyncio.sleep(wait_time)

        if last_error:
            raise last_error
        raise LateAPIError("Request failed after retries")

    async def _aget(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make an async GET request."""
        async with self._async_client() as client:
            return await self._arequest_with_retry(
                client, "GET", path, params=params, headers=headers
            )

    async def _apost(
        self,
        path: str,
        data: dict[str, Any] | None = None,
        files: dict[str, Any] | list[tuple[str, Any]] | None = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        content: bytes | None = None,
    ) -> dict[str, Any]:
        """Make an async POST request."""
        if files:
            # For file uploads, create a fresh client without Content-Type
            # (httpx sets the correct multipart Content-Type automatically)
            client_headers = {
                k: v for k, v in self._headers.items() if k != "Content-Type"
            }
            async with self._async_client(client_headers) as client:
                return await self._arequest_with_retry(
                    client,
                    "POST",
                    path,
                    _default_headers=client_headers,
                    files=files,
                    params=params,
                    headers=headers,
                )

        if content is not None:
            async with self._async_client() as client:
                return await self._arequest_with_retry(
                    client,
                    "POST",
                    path,
                    content=content,
                    params=params,
                    headers={**_OCTET_STREAM_HEADERS, **(headers or {})},
                )

        async with self._async_client() as client:
            return await self._arequest_with_retry(
                client,
                "POST",
                path,
                json=data,
                params=params,
                headers=headers,
                timeout=self._resolve_timeout("POST", path, data),
            )

    async def _aput(
        self,
        path: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make an async PUT request.

        Accepts both ``data`` (JSON body) and ``params`` (query string). Some
        write endpoints take a body plus query params, e.g. GBP updates carry
        the payload in the body and a ``locationId`` query param that selects
        which location the write targets; without it the API falls back to the
        account's stored location.
        """
        async with self._async_client() as client:
            return await self._arequest_with_retry(
                client,
                "PUT",
                path,
                json=data,
                params=params,
                headers=headers,
                timeout=self._resolve_timeout("PUT", path, data),
            )

    async def _apatch(
        self,
        path: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make an async PATCH request.

        Accepts both ``data`` (JSON body) and ``params`` (query string).
        Most PATCH endpoints use a body, but a few (e.g. the Telegram
        connect poll) use query params only — both must work.
        """
        async with self._async_client() as client:
            return await self._arequest_with_retry(
                client,
                "PATCH",
                path,
                json=data,
                params=params,
                headers=headers,
                timeout=self._resolve_timeout("PATCH", path, data),
            )

    async def _adelete(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Make an async DELETE request (``data`` is the JSON body, see ``_delete``)."""
        async with self._async_client() as client:
            return await self._arequest_with_retry(
                client, "DELETE", path, params=params, json=data, headers=headers
            )
