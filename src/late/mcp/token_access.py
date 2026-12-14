"""Which tools the calling credential can use, so tools/list shows only those.

A connector token (OAuth) reaches only the resource groups its scope grants:
the Zernio API refuses the rest with 403 insufficient_permissions. Listing
those tools anyway is how ChatGPT users with a publishing-only link kept
picking inbox and ads tools that could never work. A tool is reachable when the
token holds one of the scopes that reach it (the spec's x-oauth-scopes, or the
scopes the tool declares in its securitySchemes); a write needs a write scope.

The same goes for what the credential's resource groups allow, for API keys
too: the verify answer names the groups refused to the credential (the key's
own, a connector's, and those turned off for the member who owns it), the
groups it may only read, whether it writes nothing at all, and whether it is
itself restricted (then admin-plane and session operations always 403). A tool
whose group is refused is hidden, as is a write to a group it may only read.
An operation the API refuses to every OAuth token (x-api-key-only: the billing
plan and card operations) is hidden from OAuth callers.

Everything fails open: a verify answer without these fields, or a tool with no
known group, lists as before. The access is read from the claims the auth
layer already caches per token (late.mcp.auth), so deciding costs no request;
it is memoized per claim tuple.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import TYPE_CHECKING, Any

from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext

from late.mcp.auth import (
    DISABLED_GROUPS_CLAIM,
    READ_ONLY_CLAIM,
    READ_ONLY_GROUPS_CLAIM,
    RESTRICTED_CLAIM,
    expand_legacy_full_scope,
)

if TYPE_CHECKING:
    from collections.abc import Container, Iterable, Mapping, Sequence

    from fastmcp.tools import Tool

_READ = ":read"
_WRITE = ":write"
# Classes no restricted credential (a limited API key or connector) ever reaches.
_RESTRICTED_REFUSED_CLASSES = frozenset({"admin-plane", "session"})
# Not a grantable group: never on a denylist, and its writes are not gated by group.
_PUBLIC = "public"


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


@dataclass(frozen=True)
class CallerAccess:
    """What the calling credential may reach, as its verify answer said."""

    granted: frozenset[str] | None = None
    """An OAuth token's granted scopes; None for an API key (or no caller)."""
    disabled_groups: frozenset[str] = frozenset()
    read_only_groups: frozenset[str] = frozenset()
    read_only: bool = False
    restricted: bool = False

    @property
    def is_oauth(self) -> bool:
        return self.granted is not None

    @property
    def sees_everything(self) -> bool:
        return self == _EVERYTHING


_EVERYTHING = CallerAccess()


def _claims() -> Mapping[str, Any]:
    try:
        token = get_access_token()
    except Exception:
        return {}
    claims = token.claims if token else None
    return claims if isinstance(claims, dict) else {}


def caller_scope() -> str | None:
    """The calling OAuth token's scope string, or None for an API key or no caller."""
    scope = _claims().get("scope")
    return scope if isinstance(scope, str) else None


def _text(value: object) -> str:
    return value if isinstance(value, str) else ""


def caller_access() -> CallerAccess:
    """The calling credential's access; everything for no caller or a bare verify answer."""
    claims = _claims()
    scope = claims.get("scope")
    return access_of(
        scope if isinstance(scope, str) else None,
        _text(claims.get(DISABLED_GROUPS_CLAIM)),
        _text(claims.get(READ_ONLY_GROUPS_CLAIM)),
        claims.get(READ_ONLY_CLAIM) == "1",
        claims.get(RESTRICTED_CLAIM) == "1",
    )


@lru_cache(maxsize=4096)
def access_of(
    scope: str | None, disabled: str, read_only_groups: str, read_only: bool, restricted: bool
) -> CallerAccess:
    return CallerAccess(
        granted=granted_scopes(scope) if scope is not None else None,
        disabled_groups=frozenset(disabled.split()),
        read_only_groups=frozenset(read_only_groups.split()),
        read_only=read_only,
        restricted=restricted,
    )


def allows(
    access: CallerAccess,
    *,
    scopes: Sequence[str],
    write: bool,
    group: str | None,
    api_key_only: bool = False,
    group_write: bool | None = None,
) -> bool:
    """Whether `access` can call an operation: its OAuth scopes, its resource group, key-only.

    `write` is the tool's own reading (readOnlyHint), used for the scope check;
    `group_write`, when known, is whether the API's group gate counts the call
    as a write (late.mcp.api_reads), which differs for side-effect-free POSTs.
    An operation with no known group passes the group checks: the API decides.
    """
    if access.granted is not None and (
        api_key_only or not reaches(access.granted, scopes, write=write)
    ):
        return False
    if not group:
        return True
    if access.restricted and group in _RESTRICTED_REFUSED_CLASSES:
        return False
    writes = write if group_write is None else group_write
    # Read-only first, as the API checks it: a connector's read-only group is on its stored denylist too.
    if group in access.read_only_groups:
        return not writes
    if group in access.disabled_groups:
        return False
    return not (writes and group != _PUBLIC and access.read_only)


def allows_any_group(
    access: CallerAccess,
    *,
    scopes: Sequence[str],
    write: bool,
    groups: Sequence[str],
    api_key_only: bool = False,
    group_write: bool | None = None,
) -> bool:
    """`allows` for an operation that takes any one of `groups`, as the API checks it."""
    return any(
        allows(
            access,
            scopes=scopes,
            write=write,
            group=group,
            api_key_only=api_key_only,
            group_write=group_write,
        )
        for group in groups or (None,)
    )


def tool_reachable(
    tool: Tool,
    access: CallerAccess,
    scopes_by_tool: Mapping[str, Sequence[str]],
    groups_by_tool: Mapping[str, Sequence[str]] | None = None,
    key_only_tools: Container[str] = (),
    group_reads: Container[str] | None = None,
) -> bool:
    if access.sees_everything:
        return True
    return allows_any_group(
        access,
        scopes=declared_scopes(tool, scopes_by_tool),
        write=is_write(tool),
        groups=(groups_by_tool or {}).get(tool.name, ()),
        api_key_only=tool.name in key_only_tools,
        group_write=None if group_reads is None else tool.name not in group_reads,
    )


def caller_reaches_tool(
    tool: Tool,
    scopes_by_tool: Mapping[str, Sequence[str]],
    groups_by_tool: Mapping[str, Sequence[str]] | None = None,
    key_only_tools: Container[str] = (),
    group_reads: Container[str] | None = None,
) -> bool:
    return tool_reachable(
        tool, caller_access(), scopes_by_tool, groups_by_tool, key_only_tools, group_reads
    )


def reachable_tools(
    tools: Iterable[Tool],
    scopes_by_tool: Mapping[str, Sequence[str]],
    groups_by_tool: Mapping[str, Sequence[str]] | None = None,
    key_only_tools: Container[str] = (),
    group_reads: Container[str] | None = None,
) -> list[Tool]:
    """The tools the caller can use, in order; every tool for an unrestricted API key."""
    access = caller_access()
    tools = list(tools)
    if access.sees_everything:
        return tools
    return [
        t
        for t in tools
        if tool_reachable(t, access, scopes_by_tool, groups_by_tool, key_only_tools, group_reads)
    ]


class HideUnreachableToolsMiddleware(Middleware):
    """tools/list without the tools the calling credential cannot use. Calling one
    anyway still reaches the API, whose 403 says why."""

    def __init__(
        self,
        *,
        scopes_by_tool: Mapping[str, Sequence[str]] | None = None,
        groups_by_tool: Mapping[str, Sequence[str]] | None = None,
        key_only_tools: Container[str] = (),
        group_reads: Container[str] | None = None,
    ) -> None:
        self._scopes_by_tool = scopes_by_tool or {}
        self._groups_by_tool = groups_by_tool or {}
        self._key_only_tools = key_only_tools
        self._group_reads = group_reads

    async def on_list_tools(
        self, context: MiddlewareContext[Any], call_next: CallNext[Any, Any]
    ) -> Any:
        return reachable_tools(
            await call_next(context),
            self._scopes_by_tool,
            self._groups_by_tool,
            self._key_only_tools,
            self._group_reads,
        )
