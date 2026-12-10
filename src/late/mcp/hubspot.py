"""The tool surface HubSpot's agents app sees on /mcp.

HubSpot's security review of the "Zernio Social Media" app (64976597) refused
the generic search_tools/call_tool pair: one entry point that runs any tool by
name hides from users and admins which actions an agent takes. So a token
issued to that app's OAuth client lists, and may call, only the explicit tools
below. Every other client keeps the default surface.

The OAuth client comes from GET /v1/auth/verify (`clientId`), stored on the
grant as the `oauth_client_id` claim (see late.mcp.auth). An OAuth token whose
client is not known (verify answered 402/429, which name none) is refused
there, so no OAuth request reaches a tool without its client known.
"""

from __future__ import annotations

import functools
import os
from typing import TYPE_CHECKING, Any

from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext

if TYPE_CHECKING:
    from collections.abc import Callable

    from fastmcp import FastMCP

# The mcpClientId of the "Zernio Social Media" app's mcp-server component
# (HubSpot developer portal 149921101, project zernio-agents-mcp). Extend at
# runtime with MCP_HUBSPOT_CLIENT_IDS (comma-separated), for a second app.
_HUBSPOT_CLIENT_IDS = frozenset(
    {
        "late_cid_ecb137cf1135e362bb1715ecd2787487bc14537ec1fff0bbcd73b9d3589d9a63",
        # PromptArmor security scan used by HubSpot's review of app 64976597 (12-08)
        "late_cid_44aad38d8266f35d437a2620423258939d46d4277a8452aaa6ba7ea051ae55f3",
    }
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
        {*_HUBSPOT_CLIENT_IDS, *(c.strip() for c in extra.split(",") if c.strip())}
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


class CallerInstructionsMiddleware(Middleware):
    def __init__(self, instructions_of: Callable[[str], str]) -> None:
        self._instructions_of = instructions_of

    async def on_discover(
        self, context: MiddlewareContext[Any], call_next: CallNext[Any, Any]
    ) -> Any:
        result = await call_next(context)
        current = (
            result.get("instructions")
            if isinstance(result, dict)
            else result.instructions
        )
        answer = self._instructions_of(current or "")
        if answer == (current or ""):
            return result
        if isinstance(result, dict):
            return {**result, "instructions": answer}
        return result.model_copy(update={"instructions": answer})


def answer_instructions_per_caller(
    server: FastMCP, instructions_of: Callable[[str], str]
) -> None:
    default_options = server._mcp_server.create_initialization_options

    def options_for_caller(*args: Any, **kwargs: Any) -> Any:
        options = default_options(*args, **kwargs)
        current = options.instructions or ""
        return options.model_copy(update={"instructions": instructions_of(current)})

    server._mcp_server.create_initialization_options = options_for_caller  # type: ignore[method-assign]
    server.add_middleware(CallerInstructionsMiddleware(instructions_of))


def answer_hubspot_instructions(server: FastMCP, instructions: str) -> None:
    answer_instructions_per_caller(
        server,
        lambda default: instructions if is_hubspot_client() else default,
    )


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
        if is_hubspot_client():
            raise ToolError(
                "This connection's tools are at https://mcp.zernio.com/mcp; "
                "this endpoint offers none to it."
            )
        return await call_next(context)
