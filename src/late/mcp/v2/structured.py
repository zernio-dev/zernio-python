from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools import ToolResult
from mcp.types import CallToolRequestParams, TextContent

from late.mcp.response_format import format_payload

if TYPE_CHECKING:
    from late.mcp.v2.spec import JsonObject

TOOL_FAILED = "tool_failed"
WRAPPED_VALUE_KEY = "result"


class EnvelopeError(ToolError):
    def __init__(self, envelope: JsonObject) -> None:
        super().__init__(format_payload(envelope))
        self.envelope = envelope


def envelope_of(exc: ToolError) -> JsonObject:
    if isinstance(exc, EnvelopeError):
        return exc.envelope
    return {"code": TOOL_FAILED, "message": str(exc)}


def with_next_step(exc: ToolError, next_step: str) -> ToolError:
    if isinstance(exc, EnvelopeError):
        return EnvelopeError({**exc.envelope, "next": next_step})
    return ToolError(f"{exc}\n{next_step}")


def structured_of(text: str) -> JsonObject:
    try:
        value = json.loads(text)
    except ValueError:
        return {WRAPPED_VALUE_KEY: text}
    return value if isinstance(value, dict) else {WRAPPED_VALUE_KEY: value}


def structured_answer(value: object) -> ToolResult:
    text = format_payload(value)
    return ToolResult(
        content=[TextContent(type="text", text=text)],
        structured_content=structured_of(text),
    )


def text_answer(text: str) -> ToolResult:
    return ToolResult(content=[TextContent(type="text", text=text)])


def failed_answer(exc: ToolError) -> ToolResult:
    return ToolResult(
        content=[TextContent(type="text", text=str(exc))],
        structured_content=envelope_of(exc),
        is_error=True,
    )


class StructuredErrorsMiddleware(Middleware):
    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        try:
            return await call_next(context)
        except ToolError as exc:
            return failed_answer(exc)
