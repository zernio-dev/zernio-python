"""Records every tool call: one mcp_tool_call log line and one Sentry transaction."""

import asyncio
import json
import re
import time
from collections.abc import Callable
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any

import sentry_sdk
from fastmcp.exceptions import ValidationError as InvalidArgumentsError
from fastmcp.server.auth import AccessToken
from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from mcp.types import CallToolRequestParams, ReadResourceRequestParams, TextContent
from pydantic import ValidationError as PydanticValidationError

from late.client.exceptions import LateAPIError, LateRateLimitError
from late.mcp.auth import token_cache_key
from late.mcp.response_format import format_stats
from late.mcp.telemetry import (
    TOOL_TRANSACTION_OP,
    argument_errors_without_input,
    is_expected_failure,
    is_synthetic_tool_refusal,
    tool_call_logger,
)
from late.mcp.user_agent import calling_client, calling_user_agent

_REJECTED_RESULT_PREFIX = "❌"

# The API's error envelope carries a stable `code`, the rejected `param` and,
# for platform errors, the `platform`. Only short identifier-like strings are
# logged: a value with spaces or other characters is message text, which may
# hold user data.
_ERROR_DETAIL_FIELDS = {
    "code": "error_code",
    "param": "error_param",
    "platform": "error_platform",
}
_MACHINE_CODE = re.compile(r"[A-Za-z0-9_.:-]+")
_MAX_ERROR_CODE_CHARS = 64

# The profile a call acts on, the only argument value logged: v1 tools take
# profile_id, v2 tools and call_operation take profileId (call_operation nests
# it under `arguments`, in its query or in its JSON `body`). Only a 24-hex
# profile id is kept, so a field holding anything else logs nothing.
_PROFILE_ID_KEYS = ("profile_id", "profileId")
_PROFILE_ID = re.compile(r"[0-9a-fA-F]{24}")

_SENTRY_STATUS_BY_OUTCOME = {
    "ok": "ok",
    "rejected": "invalid_argument",
    "cancelled": "cancelled",
    "error": "internal_error",
}

_CALL_TOOL = "call_tool"
# Tools the in-flight call_tool dispatched. FastMCP runs the middleware again
# for the dispatched tool, which records itself with via=call_tool, so the
# wrapper records only when it failed before dispatching anything: each call
# counts once in the logs and in Sentry.
_dispatched_by_call_tool: ContextVar[list[str] | None] = ContextVar(
    "dispatched_by_call_tool", default=None
)


def _current_token() -> AccessToken | None:
    try:
        return get_access_token()
    except Exception:
        return None


def _caller_key() -> str | None:
    token = _current_token()
    return token_cache_key(token.token)[:12] if token and token.token else None


def _auth_fields() -> dict[str, Any]:
    token = _current_token()
    claims = token.claims if token else {}
    if "resolved_by" not in claims:
        return {}
    fields = {"auth": claims["resolved_by"], "auth_wait_ms": claims.get("waited_ms", 0)}
    if claims.get("user_id"):
        fields["user_id"] = claims["user_id"]
    if claims.get("oauth_client_id"):
        fields["oauth_client_id"] = claims["oauth_client_id"]
    return fields


def _request_fields(arguments: dict[str, Any] | None) -> dict[str, Any]:
    fields: dict[str, Any] = {}
    limit = (arguments or {}).get("limit")
    if isinstance(limit, int):
        fields["limit"] = limit
    operation_id = (arguments or {}).get("operation_id")
    if isinstance(operation_id, str):
        fields["operation_id"] = operation_id[:_MAX_ERROR_CODE_CHARS]
    client = calling_client()
    if client:
        fields["client"] = client
    return fields


def _profile_id_in(arguments: Any) -> str | None:
    if not isinstance(arguments, dict):
        return None
    for key in _PROFILE_ID_KEYS:
        value = arguments.get(key)
        if isinstance(value, str) and _PROFILE_ID.fullmatch(value):
            return value
    return None


def _profile_fields(arguments: dict[str, Any] | None) -> dict[str, Any]:
    arguments = arguments or {}
    operation_arguments = arguments.get("arguments")
    candidates = [arguments, operation_arguments]
    if isinstance(operation_arguments, dict):
        candidates.append(operation_arguments.get("body"))
    for candidate in candidates:
        profile_id = _profile_id_in(candidate)
        if profile_id:
            return {"profile_id": profile_id}
    return {}


def _is_rejected(result: Any) -> bool:
    content = getattr(result, "content", None) or []
    first = content[0] if content else None
    return isinstance(first, TextContent) and first.text.startswith(
        _REJECTED_RESULT_PREFIX
    )


def _result_chars(result: Any) -> int:
    content = getattr(result, "content", None) or []
    return sum(len(block.text) for block in content if isinstance(block, TextContent))


def _invalid_arguments_fields(exc: InvalidArgumentsError) -> dict[str, Any]:
    # Named apart from ValidationError, which an SDK model rejecting an API
    # response also raises: this one never reached the API.
    fields: dict[str, Any] = {"error_type": "InvalidArguments"}
    if isinstance(exc.__cause__, PydanticValidationError):
        errors = exc.__cause__.errors(
            include_url=False, include_context=False, include_input=False
        )
        fields["invalid_arguments"] = argument_errors_without_input(errors)
    return fields


def _api_error_detail_fields(exc: LateAPIError) -> dict[str, Any]:
    details = exc.details if isinstance(exc.details, dict) else {}
    fields: dict[str, Any] = {}
    for key, field in _ERROR_DETAIL_FIELDS.items():
        value = details.get(key)
        if isinstance(value, str) and _MACHINE_CODE.fullmatch(value):
            fields[field] = value[:_MAX_ERROR_CODE_CHARS]
    return fields


def _error_fields(exc: Exception) -> dict[str, Any]:
    if isinstance(exc, InvalidArgumentsError):
        return _invalid_arguments_fields(exc)
    cause = exc.__cause__ if isinstance(exc.__cause__, Exception) else exc
    # FastMCP 4 tags a pydantic error raised by a tool body as _ToolBodyError.
    if isinstance(cause.__cause__, PydanticValidationError):
        cause = cause.__cause__
    fields: dict[str, Any] = {"error_type": type(cause).__name__}
    # A v2 operation's own schema check names the fields it refused.
    invalid_arguments = getattr(exc, "invalid_arguments", None)
    if isinstance(invalid_arguments, str):
        return {"error_type": type(exc).__name__, "invalid_arguments": invalid_arguments}
    if isinstance(cause, LateAPIError):
        fields["status_code"] = cause.status_code
        fields.update(_api_error_detail_fields(cause))
    if isinstance(cause, LateRateLimitError) and cause.retry_after is not None:
        fields["retry_after_s"] = cause.retry_after
    return fields


def _misuse_fields(arguments: dict[str, Any] | None, exc: Exception) -> dict[str, Any]:
    # Counts agents wrapping call_tool in itself, which FastMCP refuses.
    if not is_synthetic_tool_refusal(exc):
        return {}
    requested = (arguments or {}).get("name")
    return {"misuse": "nested_call_tool" if requested == _CALL_TOOL else "proxied_search_tool"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


class ToolTelemetryMiddleware(Middleware):
    def __init__(self, surface: str) -> None:
        self._surface = surface

    async def on_read_resource(
        self,
        context: MiddlewareContext[ReadResourceRequestParams],
        call_next: CallNext[ReadResourceRequestParams, Any],
    ) -> Any:
        outcome = "error"
        try:
            result = await super().on_read_resource(context, call_next)
            outcome = "ok"
            return result
        finally:
            tool_call_logger.info(
                json.dumps(
                    {
                        "event": "mcp_resource_read",
                        "ts": _now(),
                        "surface": self._surface,
                        "uri": str(context.message.uri),
                        "outcome": outcome,
                        "caller": _caller_key(),
                        **_auth_fields(),
                    }
                )
            )

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        tool = context.message.name
        if tool != _CALL_TOOL:
            dispatched = _dispatched_by_call_tool.get()
            if dispatched is not None:
                dispatched.append(tool)
            via = _CALL_TOOL if dispatched is not None else "direct"
            return await self._record(context, call_next, via=via)

        dispatched = []
        token = _dispatched_by_call_tool.set(dispatched)
        try:
            return await self._record(
                context, call_next, via="direct", silent=lambda: bool(dispatched)
            )
        finally:
            _dispatched_by_call_tool.reset(token)

    async def _record(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
        *,
        via: str,
        silent: Callable[[], bool] = lambda: False,
    ) -> Any:
        tool = context.message.name
        caller = _caller_key()
        request = _request_fields(context.message.arguments)
        profile = _profile_fields(context.message.arguments)
        auth = _auth_fields()
        user_agent = calling_user_agent()
        fields: dict[str, Any] = {"outcome": "ok"}
        stats: dict[str, Any] = {}
        stats_token = format_stats.set(stats)
        started = time.perf_counter()
        with (
            sentry_sdk.new_scope() as scope,
            sentry_sdk.start_transaction(
                op=TOOL_TRANSACTION_OP, name=f"tools/call {tool}"
            ) as transaction,
        ):
            if auth.get("user_id"):
                scope.set_user({"id": auth["user_id"]})
            transaction.set_tag("mcp.tool", tool)
            transaction.set_tag("mcp.surface", self._surface)
            transaction.set_tag("mcp.via", via)
            if caller:
                transaction.set_tag("mcp.caller", caller)
            for name, value in request.items():
                transaction.set_tag(f"mcp.{name}", value)
            if auth:
                transaction.set_tag("mcp.auth", auth["auth"])
                transaction.set_data("mcp.auth.wait_ms", auth["auth_wait_ms"])
            try:
                result = await call_next(context)
                if _is_rejected(result):
                    fields["outcome"] = "rejected"
                fields["result_chars"] = _result_chars(result)
                transaction.set_data("mcp.tool.result.chars", fields["result_chars"])
                if "raw_chars" in stats:
                    fields["raw_chars"] = stats["raw_chars"]
                    fields["truncated"] = bool(stats.get("truncated"))
                    transaction.set_data(
                        "mcp.tool.result.raw_chars", stats["raw_chars"]
                    )
                    transaction.set_tag("mcp.truncated", fields["truncated"])
                return result
            except asyncio.CancelledError:
                fields = {"outcome": "cancelled"}
                raise
            except Exception as exc:
                fields = {
                    "outcome": "error",
                    **_error_fields(exc),
                    **_misuse_fields(context.message.arguments, exc),
                }
                transaction.set_tag("mcp.error_type", fields["error_type"])
                if "misuse" in fields:
                    transaction.set_tag("mcp.misuse", fields["misuse"])
                if "invalid_arguments" in fields:
                    transaction.set_tag(
                        "mcp.invalid_arguments", fields["invalid_arguments"]
                    )
                if not is_expected_failure(exc):
                    sentry_sdk.capture_exception(exc)
                raise
            finally:
                format_stats.reset(stats_token)
                transaction.set_tag("mcp.outcome", fields["outcome"])
                transaction.set_status(_SENTRY_STATUS_BY_OUTCOME[fields["outcome"]])
                if silent():
                    # The tool call_tool dispatched recorded itself; an
                    # unsampled transaction is dropped at finish, not sent.
                    transaction.sampled = False
                else:
                    tool_call_logger.info(
                        json.dumps(
                            {
                                "event": "mcp_tool_call",
                                "ts": _now(),
                                "surface": self._surface,
                                "tool": tool,
                                "via": via,
                                "duration_ms": round(
                                    (time.perf_counter() - started) * 1000
                                ),
                                "caller": caller,
                                **({"user_agent": user_agent} if user_agent else {}),
                                **request,
                                **profile,
                                **auth,
                                **fields,
                            }
                        )
                    )
