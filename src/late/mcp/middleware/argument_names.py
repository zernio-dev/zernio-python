"""Renames camelCase arguments to the snake_case parameters the tools take.

Agents send the names the REST API and its docs use (postId, accountId,
contentType, mediaItems); every tool takes snake_case, so pydantic rejected
several hundred calls a day from 100+ users (Axiom zernio-mcp, 2026-11).

A key the tool does not take is renamed when, with case, underscores and
hyphens ignored, it names exactly one parameter, or when it is one of the
tool's aliases. Keys naming one parameter with equal values collapse into it;
with different values the call is refused naming the keys, so an explicit value
is never silently overwritten. Nested keys are left as they are (dict
parameters go to the API verbatim), and an unknown key is left for validation
to reject. FastMCP runs the middleware again for the tool call_tool
dispatches, so proxied arguments are covered too.
"""

from collections.abc import Mapping
from typing import Any

from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from mcp.types import CallToolRequestParams


def _folded(name: str) -> str:
    return name.replace("_", "").replace("-", "").lower()


def _may_need_renaming(key: str) -> bool:
    return key != key.lower() or "-" in key


def _may_need_renaming_to_camel_case(key: str) -> bool:
    return _may_need_renaming(key) or "_" in key


class ArgumentNamesMiddleware(Middleware):
    def __init__(
        self,
        *,
        aliases: Mapping[str, Mapping[str, str]] | None = None,
        camel_case_parameters: bool = False,
    ) -> None:
        # Per tool, names that do not fold to the parameter: call_tool's
        # tool_name for name, say.
        self._aliases = {tool: dict(names) for tool, names in (aliases or {}).items()}
        # Tool name -> its parameters by folded name; a folded name two
        # parameters share maps to None. Tools never change at runtime.
        self._parameters: dict[str, tuple[frozenset[str], dict[str, str | None]]] = {}
        self._may_need_renaming = (
            _may_need_renaming_to_camel_case
            if camel_case_parameters
            else _may_need_renaming
        )

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        params = context.message
        arguments = params.arguments
        if not arguments:
            return await call_next(context)
        aliases = self._aliases.get(params.name, {})
        # Nearly every call already uses snake_case: skip the tool lookup.
        if not any(self._may_need_renaming(key) or key in aliases for key in arguments):
            return await call_next(context)
        parameters = await self._tool_parameters(params.name, context)
        if parameters is None:
            return await call_next(context)
        try:
            renamed = _renamed(arguments, *parameters, aliases)
        except ConflictingArgumentsError as exc:
            raise ToolError(str(exc)) from None
        if renamed is None:
            return await call_next(context)
        return await call_next(
            context.copy(message=params.model_copy(update={"arguments": renamed}))
        )

    async def _tool_parameters(
        self, name: str, context: MiddlewareContext[CallToolRequestParams]
    ) -> tuple[frozenset[str], dict[str, str | None]] | None:
        cached = self._parameters.get(name)
        if cached is not None:
            return cached
        ctx = context.fastmcp_context
        if ctx is None:
            return None
        try:
            tool = await ctx.fastmcp.get_tool(name)
        except Exception:
            # An unknown or hidden tool fails in call_next with its own error.
            return None
        if tool is None:
            return None
        names = frozenset((tool.parameters or {}).get("properties") or {})
        by_folded: dict[str, str | None] = {}
        for parameter in names:
            folded = _folded(parameter)
            by_folded[folded] = None if folded in by_folded else parameter
        self._parameters[name] = (names, by_folded)
        return self._parameters[name]


class ConflictingArgumentsError(ValueError):
    """Two keys of one call name the same parameter with different values."""


def _renamed(
    arguments: dict[str, Any],
    names: frozenset[str],
    by_folded: dict[str, str | None],
    aliases: dict[str, str],
) -> dict[str, Any] | None:
    """The arguments with misnamed keys renamed, or None when none were.

    Keys naming one parameter (date_from and since, postId and PostID) with
    equal values collapse into it; with different values which one was meant is
    unknowable, so ConflictingArgumentsError names them.
    """
    targets: dict[str, str] = {}
    for key in arguments:
        if key in names:
            continue
        target = aliases.get(key) or by_folded.get(_folded(key))
        if target and target in names:
            targets[key] = target
    if not targets:
        return None
    claims: dict[str, list[str]] = {}
    for key, target in targets.items():
        claims.setdefault(target, [target] if target in arguments else []).append(key)
    for target, keys in claims.items():
        values = [arguments[key] for key in keys]
        if any(value != values[0] for value in values[1:]):
            named = ", ".join(repr(key) for key in keys[:-1]) + f" and {keys[-1]!r}"
            raise ConflictingArgumentsError(
                f"{named} both set {target!r} with different values; send {target!r} once."
            )
    renamed = {key: value for key, value in arguments.items() if key not in targets}
    for key, target in targets.items():
        renamed.setdefault(target, arguments[key])
    return renamed
