"""The tool surface HubSpot's agents app sees on /mcp.

HubSpot's security review of the "Zernio Social Media" app (64976597) refused
the generic search_tools/call_tool pair: one entry point that runs any tool by
name hides from users and admins which actions an agent takes. So a token
issued to that app's OAuth client lists, and may call, only the explicit tools
below. Every other client keeps the default surface.

The OAuth client comes from GET /v1/auth/verify (`clientId`), stored on the
grant as the `oauth_client_id` claim (see late.mcp.auth).
"""

from __future__ import annotations

import os

from fastmcp.server.dependencies import get_access_token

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
    # Media for posts
    "media_generate_upload_link",
    "media_check_upload_status",
    # Analytics
    "analytics_get_analytics",
    "analytics_get_daily_metrics",
    "analytics_get_best_time_to_post",
    # Inbox conversations: read, then reply
    "messages_list_inbox_conversations",
    "messages_get_inbox_conversation_messages",
    "messages_send_inbox_message",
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
or video, get an upload link with media_generate_upload_link, and check it
with media_check_upload_status.

INBOX (DMs):
Read with messages_list_inbox_conversations and
messages_get_inbox_conversation_messages, then reply with
messages_send_inbox_message (conversation_id, account_id, message).

COMMENTS:
comments_list_inbox_comments lists posts with comments,
comments_get_inbox_post_comments reads them, and comments_reply_to_inbox_post
replies.
"""


def hubspot_client_ids() -> frozenset[str]:
    extra = os.getenv("MCP_HUBSPOT_CLIENT_IDS", "")
    return frozenset(
        {_HUBSPOT_CLIENT_ID, *(c.strip() for c in extra.split(",") if c.strip())}
    )


def is_hubspot_client() -> bool:
    """True when the calling token was issued to HubSpot's agents app."""
    try:
        token = get_access_token()
    except Exception:
        return False
    if token is None:
        return False
    return token.claims.get("oauth_client_id") in hubspot_client_ids()
