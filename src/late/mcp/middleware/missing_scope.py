"""A ChatGPT link refused for a scope it lacks answers one line: what this
connection cannot do, and that reconnecting Zernio in ChatGPT enables it. The
answer carries no _meta["mcp/www_authenticate"]: for an account that
is already linked, ChatGPT shows no re-link prompt for that challenge and hides
the result's text from the model, so the user only heard "it failed" (tested in
a live account on 2026-11-24). A 403 the token's scope already covers (a team
member with the group turned off, or a write scope that includes the read)
stays the API's own error: re-linking cannot fix it.

Whether the refused tool reads or writes comes from its readOnlyHint, not from
the order of its scopes: the spec lists the :read scope on writes too, and the
API refuses a write to a token holding only the read, so a link with
accounts:read but not accounts:write must still get the steps.
"""

import json
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from typing import Any

from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools import ToolResult
from mcp.types import CallToolRequestParams, TextContent

from late.client.exceptions import LateAPIError
from late.mcp.telemetry import tool_call_logger
from late.mcp.token_access import granted_scopes, is_write, reaches

_INSUFFICIENT_PERMISSIONS = "insufficient_permissions"

# What the consent page calls each scope's area (Schedule-Posts-API
# libs/oauth/consent-areas.ts), by the scope's prefix: contacts:read is the
# older read of the contacts and webhooks area.
_AREA = {
    "posts": "posts",
    "accounts": "accounts and profiles",
    "analytics": "analytics",
    "messaging": "inbox and messages",
    "ads": "ads",
    "contacts": "contacts and webhooks",
    "automations": "contacts and webhooks",
    "commerce": "shop",
    "calendar": "calendars",
    "files": "files",
    "campaigns": "creator campaigns",
    "money": "balance and payouts",
}


def area_of(scope: str) -> str:
    prefix = scope.split(":", 1)[0]
    return _AREA.get(prefix, prefix)


def _holds_area(granted: set[str] | frozenset[str], scope: str) -> bool:
    """Whether the link holds any scope of `scope`'s area, read or write."""
    area = area_of(scope)
    return any(area_of(held) == area for held in granted)


def _joined(areas: list[str]) -> str:
    return areas[0] if len(areas) == 1 else f"{', '.join(areas[:-1])} and {areas[-1]}"


def relink_instructions(
    needed: str,
    granted: set[str] | frozenset[str] | None = None,
    offered: Sequence[str] = (),
) -> str:
    """One line: what this ChatGPT connection cannot do, and the fix.

    Reconnecting is offered every scope (Schedule-Posts-API widens ChatGPT at
    consent), so the line names every area of `offered` the link lacks
    altogether, the refused one first. A write refused to a link that reads
    its area was held back at consent (Recommended keeps the ads, shop,
    payout and money writes off): Full access turns it on.
    """
    held = granted or set()
    area = area_of(needed)
    if needed.endswith(":write") and _holds_area(held, needed):
        return (
            f"This connection can only read {area}. Reconnect Zernio in ChatGPT "
            f"and choose Full access to enable {area} changes."
        )
    missing = [area] + [
        area_of(scope) for scope in offered if not _holds_area(held, scope)
    ]
    return (
        f"This connection can't use {area}. "
        f"Reconnect Zernio in ChatGPT to enable {_joined(list(dict.fromkeys(missing)))}."
    )


def _token_claims() -> dict[str, Any]:
    try:
        token = get_access_token()
    except Exception:
        return {}
    return token.claims if token else {}


def _granted_scopes() -> frozenset[str] | None:
    """The OAuth scope of the calling token, an earlier full list read as every scope; None for an API key."""
    scope = _token_claims().get("scope")
    return granted_scopes(scope) if isinstance(scope, str) else None


def _refused_for_a_group(cause: BaseException | None) -> bool:
    return (
        isinstance(cause, LateAPIError)
        and cause.status_code == 403
        and cause.details.get("code") == _INSUFFICIENT_PERMISSIONS
        and bool(cause.details.get("required_group"))
    )


async def _writes(
    name: str,
    reaching: Sequence[str],
    context: MiddlewareContext[CallToolRequestParams],
) -> bool:
    """Whether the tool writes, from its readOnlyHint (a tool without the hint
    writes). Falls back to its first declared scope only when the tool cannot
    be looked up."""
    ctx = context.fastmcp_context
    if ctx is not None:
        try:
            tool = await ctx.fastmcp.get_tool(name)
        except Exception:
            tool = None
        if tool is not None:
            return is_write(tool)
    return reaching[0].endswith(":write")


def _needed_scope(reaching: Sequence[str], *, write: bool) -> str:
    """The scope the refusal names: the tool's write scope for a write, its read scope for a read."""
    suffix = ":write" if write else ":read"
    return next((scope for scope in reaching if scope.endswith(suffix)), reaching[0])


class MissingScopeMiddleware(Middleware):
    def __init__(
        self,
        *,
        scopes_by_tool: Mapping[str, Sequence[str]],
        offered_scopes: Sequence[str] = (),
    ) -> None:
        self._scopes_by_tool = scopes_by_tool
        self._offered_scopes = offered_scopes

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        try:
            return await call_next(context)
        except ToolError as exc:
            reaching = self._scopes_by_tool.get(context.message.name)
            if not reaching or not _refused_for_a_group(exc.__cause__):
                raise
            granted = _granted_scopes()
            write = await _writes(context.message.name, reaching, context)
            needed = _needed_scope(reaching, write=write)
            # Any scope that reaches the tool will do; a write needs a write one.
            relink_helps = granted is not None and not reaches(
                granted, reaching, write=write
            )
            _log_group_refusal(
                tool=context.message.name,
                needed=needed,
                granted=granted,
                challenged=relink_helps,
            )
            if not relink_helps:
                raise
            return ToolResult(
                content=[
                    TextContent(
                        type="text",
                        text=relink_instructions(needed, granted, self._offered_scopes),
                    )
                ],
                is_error=True,
            )


def _log_group_refusal(
    *, tool: str, needed: str, granted: frozenset[str] | None, challenged: bool
) -> None:
    """`mcp_scope_challenge` and `challenged` keep their names from before the
    challenge was dropped, so Axiom re-link tracking spans the change;
    `challenged` now means the user got the re-link steps."""
    tool_call_logger.info(
        json.dumps(
            {
                "event": "mcp_scope_challenge",
                "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                "surface": "chatgpt",
                "tool": tool,
                "needed_scope": needed,
                "token_scope": " ".join(sorted(granted))
                if granted is not None
                else None,
                "challenged": challenged,
                "user_id": _token_claims().get("user_id"),
            }
        )
    )
