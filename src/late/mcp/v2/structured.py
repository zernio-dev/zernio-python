from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from fastmcp.exceptions import ToolError, ValidationError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools import ToolResult
from mcp.types import CallToolRequestParams, TextContent
from pydantic import ValidationError as PydanticValidationError

from late.mcp.middleware.well_formed_output import well_formed, well_formed_value
from late.mcp.response_format import format_payload

if TYPE_CHECKING:
    from late.mcp.v2.spec import JsonObject

TOOL_FAILED = "tool_failed"
INVALID_ARGUMENTS = "invalid_arguments"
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
    text = well_formed(format_payload(value))
    return ToolResult(
        content=[TextContent(type="text", text=text)],
        structured_content=structured_of(text),
    )


def text_answer(text: str) -> ToolResult:
    return ToolResult(content=[TextContent(type="text", text=text)])


def failed_answer(exc: ToolError) -> ToolResult:
    return ToolResult(
        content=[TextContent(type="text", text=str(exc))],
        structured_content=well_formed_value(envelope_of(exc)),
        is_error=True,
    )


def refused_arguments(exc: ValidationError, tool: str) -> EnvelopeError:
    cause = exc.__cause__
    issues = (
        [
            {
                "path": ".".join(str(part) for part in error["loc"]),
                "message": error["msg"],
            }
            for error in cause.errors(include_input=False, include_url=False)
        ]
        if isinstance(cause, PydanticValidationError)
        else []
    )
    envelope: JsonObject = {
        "code": INVALID_ARGUMENTS,
        "message": f"The arguments do not match {tool}; nothing was sent.",
    }
    if issues:
        envelope["issues"] = issues
    return EnvelopeError(envelope)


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
        except ValidationError as exc:
            return failed_answer(refused_arguments(exc, context.message.name))
