"""The tool surface HubSpot's agents app sees on /mcp.

HubSpot's security review of the "Zernio Social Media" app (64976597) refused
the generic search_tools/call_tool pair: one entry point that runs any tool by
name hides from users and admins which actions an agent takes. So a token
issued to that app's OAuth client lists, and may call, only the explicit tools
below. Every other client keeps the default surface.

The OAuth client comes from GET /v1/auth/verify (`clientId`), stored on the
grant as the `oauth_client_id` claim (see late.mcp.auth). An OAuth token whose
client is unknown for this request (verify answered 402/429, which name no
client) gets the explicit surface too, so the restriction fails closed.
"""

from __future__ import annotations

import functools
import os
from typing import Any

from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext

# The mcpClientId of the "Zernio Social Media" app's mcp-server component
# (HubSpot developer portal 149921101, project zernio-agents-mcp). Extend at
# runtime with MCP_HUBSPOT_CLIENT_IDS (comma-separated), for a second app.
_HUBSPOT_CLIENT_ID = (
    "late_cid_ecb137cf1135e362bb1715ecd2787487bc14537ec1fff0bbcd73b9d3589d9a63"
)

# Each one is a named tool with its own description and typed parameters, run
# by the same implementation every other client reaches.
HUBSPOT_TOOLS: tuple[str, ...] = (
    # Accounts and profiles, to pick where a post goes
    "accounts_list",
    "profiles_list",
    # Posts
    "posts_list",
    "posts_get",
    "posts_create",
    "posts_update",
    "posts_delete",
    "posts_publish_now",
    # Media for posts: a file the user holds, a file the agent holds
    "media_generate_upload_link",
    "media_check_upload_status",
    "media_get_media_presigned_url",
    # Analytics
    "analytics_get_analytics",
    "analytics_get_daily_metrics",
    "analytics_get_best_time_to_post",
    # Inbox conversations: read, then reply
    "messages_list_inbox_conversations",
    "messages_get_inbox_conversation_messages",
    "messages_send_inbox_message",
    "messages_create_inbox_conversation",
    # Comments on published posts
    "comments_list_inbox_comments",
    "comments_get_inbox_post_comments",
    "comments_reply_to_inbox_post",
)

HUBSPOT_INSTRUCTIONS = """
Zernio: schedule and publish social media posts, read post analytics, and
read and reply to social inbox conversations and comments.

Every action is its own tool; there is no other tool to find or call.

POSTING:
Call accounts_list (filter by platform or profile_id) to find the account,
then posts_create with account_id, or posts_publish_now to post at once.
When a user has more than one account on a platform, pass account_id; if it
is ambiguous the tool returns the candidates instead of guessing. For images
or video on the user's device, get an upload link with
media_generate_upload_link and check it with media_check_upload_status; for a
file you hold, use media_get_media_presigned_url.

INBOX (DMs):
Read with messages_list_inbox_conversations and
messages_get_inbox_conversation_messages, then reply with
messages_send_inbox_message (conversation_id, account_id, message). Start a
new conversation with messages_create_inbox_conversation.

COMMENTS:
comments_list_inbox_comments lists posts with comments,
comments_get_inbox_post_comments reads them, and comments_reply_to_inbox_post
replies.
"""


@functools.cache
def hubspot_client_ids() -> frozenset[str]:
    extra = os.getenv("MCP_HUBSPOT_CLIENT_IDS", "")
    return frozenset(
        {_HUBSPOT_CLIENT_ID, *(c.strip() for c in extra.split(",") if c.strip())}
    )


def _claims() -> dict[str, Any]:
    try:
        token = get_access_token()
    except Exception:
        return {}
    return token.claims if token else {}


def is_hubspot_client() -> bool:
    """True when the calling token was issued to HubSpot's agents app."""
    return _claims().get("oauth_client_id") in hubspot_client_ids()


def explicit_tools_only() -> bool:
    """True when the caller gets HUBSPOT_TOOLS only: HubSpot's app, or an OAuth client not known this request."""
    claims = _claims()
    return (
        claims.get("oauth_client_id") in hubspot_client_ids()
        or claims.get("oauth_client_unknown") is True
    )


class ExplicitToolsInstructionsMiddleware(Middleware):
    """`server/discover` (newer protocol versions) carries the instructions too."""

    async def on_discover(
        self, context: MiddlewareContext[Any], call_next: CallNext[Any, Any]
    ) -> Any:
        result = await call_next(context)
        if not explicit_tools_only():
            return result
        if isinstance(result, dict):
            return {**result, "instructions": HUBSPOT_INSTRUCTIONS}
        return result.model_copy(update={"instructions": HUBSPOT_INSTRUCTIONS})


class RefuseHubSpotMiddleware(Middleware):
    """For servers other than /mcp (the ChatGPT app): no tools for HubSpot's app."""

    async def on_list_tools(
        self, context: MiddlewareContext[Any], call_next: CallNext[Any, Any]
    ) -> Any:
        if is_hubspot_client():
            return []
        return await call_next(context)

    async def on_call_tool(
        self, context: MiddlewareContext[Any], call_next: CallNext[Any, Any]
    ) -> Any:
        if explicit_tools_only():
            raise ToolError(
                "This connection's tools are at https://mcp.zernio.com/mcp; "
                "this endpoint offers none to it."
            )
        return await call_next(context)
