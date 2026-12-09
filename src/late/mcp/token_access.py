"""Which tools the calling credential can use, so tools/list shows only those.

A connector token (OAuth) reaches only the resource groups its scope grants:
the Zernio API refuses the rest with 403 insufficient_permissions. Listing
those tools anyway is how ChatGPT users with a publishing-only link kept
picking inbox and ads tools that could never work. A tool is reachable when the
token holds one of the scopes that reach it (the spec's x-oauth-scopes, or the
scopes the tool declares in its securitySchemes); a write needs a write scope.

API keys carry no scope and see every tool. The scope comes from the verify
answer the auth layer already caches per token (late.mcp.auth), so deciding
costs no request; the scope sets are memoized per scope string.
"""

from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING, Any

from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext

from late.mcp.auth import expand_legacy_full_scope

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

    from fastmcp.tools import Tool

_READ = ":read"
_WRITE = ":write"


def caller_scope() -> str | None:
    """The calling OAuth token's scope string, or None for an API key or no caller."""
    try:
        token = get_access_token()
    except Exception:
        return None
    scope = token.claims.get("scope") if token else None
    return scope if isinstance(scope, str) else None


@lru_cache(maxsize=4096)
def granted_scopes(scope: str) -> frozenset[str]:
    """What a token's `scope` grants, an earlier full list read as every scope (as the API reads it)."""
    return frozenset(expand_legacy_full_scope(scope))


def holds(granted: frozenset[str] | set[str], needed: str) -> bool:
    """A :write scope includes its :read."""
    return needed in granted or (
        needed.endswith(_READ) and f"{needed[: -len(_READ)]}{_WRITE}" in granted
    )


def reaches(granted: frozenset[str] | set[str], scopes: Sequence[str], *, write: bool) -> bool:
    """Whether a token granted `granted` can call an operation any of `scopes` reaches.

    An operation that names no scope is never hidden: the API decides. A write
    needs one of its :write scopes (the spec lists the :read ones on writes too,
    and the API refuses a write to a token holding only the read).
    """
    if not scopes:
        return True
    candidates = [s for s in scopes if s.endswith(_WRITE)] if write else list(scopes)
    return any(holds(granted, s) for s in candidates or scopes)


def declared_scopes(tool: Tool, scopes_by_tool: Mapping[str, Sequence[str]]) -> Sequence[str]:
    """Every scope that reaches `tool`: the spec's table by name, else its securitySchemes.

    The table comes first: a /chatgpt tool declares only its first scope in
    securitySchemes (what ChatGPT asks for), so a contacts tool would read as
    needing contacts:read while automations:read and :write reach it too.
    """
    if tool.name in scopes_by_tool:
        return scopes_by_tool[tool.name]
    for scheme in (tool.meta or {}).get("securitySchemes") or ():
        if isinstance(scheme, dict) and scheme.get("scopes"):
            return tuple(scheme["scopes"])
    return ()


def is_write(tool: Tool) -> bool:
    return not (tool.annotations is not None and tool.annotations.readOnlyHint is True)


def tool_reachable(
    tool: Tool, granted: frozenset[str] | None, scopes_by_tool: Mapping[str, Sequence[str]]
) -> bool:
    if granted is None:
        return True
    return reaches(granted, declared_scopes(tool, scopes_by_tool), write=is_write(tool))


def caller_reaches_tool(tool: Tool, scopes_by_tool: Mapping[str, Sequence[str]]) -> bool:
    scope = caller_scope()
    return tool_reachable(tool, granted_scopes(scope) if scope is not None else None, scopes_by_tool)


def reachable_tools(
    tools: Iterable[Tool], scopes_by_tool: Mapping[str, Sequence[str]]
) -> list[Tool]:
    """The tools the caller can use, in order; every tool for an API key."""
    scope = caller_scope()
    tools = list(tools)
    if scope is None:
        return tools
    granted = granted_scopes(scope)
    return [t for t in tools if tool_reachable(t, granted, scopes_by_tool)]


class HideUnreachableToolsMiddleware(Middleware):
    """tools/list without the tools the calling token cannot use. Calling one
    anyway still reaches the API, whose 403 says how to reconnect."""

    def __init__(self, *, scopes_by_tool: Mapping[str, Sequence[str]] | None = None) -> None:
        self._scopes_by_tool = scopes_by_tool or {}

    async def on_list_tools(
        self, context: MiddlewareContext[Any], call_next: CallNext[Any, Any]
    ) -> Any:
        return reachable_tools(await call_next(context), self._scopes_by_tool)
