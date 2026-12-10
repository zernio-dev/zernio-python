from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from late.mcp import hubspot
from late.mcp.v2.input_schema import tool_name

if TYPE_CHECKING:
    from collections.abc import Sequence

    from late.mcp.v2.spec import LoadedSpec

HUBSPOT_OPERATIONS = (
    "listAccounts",
    "listProfiles",
    "listPosts",
    "getPost",
    "createPost",
    "updatePost",
    "deletePost",
    "getJob",
    "createMediaUploadLink",
    "getMediaUploadLink",
    "createMediaUpload",
    "completeMediaUpload",
    "getPostMetrics",
    "getAccountMetrics",
    "listConversations",
    "listConversationMessages",
    "sendMessage",
    "listCommentedPosts",
    "listPostComments",
    "createComment",
    "createCommentReply",
)

HUBSPOT_INSTRUCTIONS = """
Zernio API v2: schedule and publish social media posts, read post and account
metrics, and read and reply to social inbox conversations and comments.

Every action is its own tool; there is no other tool to find or call.

POSTING:
Call list_accounts (filter by platform or profileId) to find the account, then
create_post with body.platforms [{platform, accountId}]: send scheduledFor to
schedule it, publishNow true to post at once, or neither for a draft. Change a
post that is not published yet with update_post and remove it with delete_post.
For images or video, send public URLs in body.mediaItems, or upload a file you
hold with create_media_upload, then complete_media_upload. When the user holds
the file, create_media_upload_link gives them a page to drop it on, and
get_media_upload_link answers its URL once they did.

Lists answer { data, pagination: { nextCursor, hasMore } }: pass nextCursor as
cursor, with the same filters, for the next page. Long work answers a job at
once; follow it with get_job.

METRICS:
get_post_metrics reads published posts (groupBy dayOfWeek,hour gives the best
times to post); get_account_metrics reads followers and totals per account.

INBOX (DMs):
Read with list_conversations and list_conversation_messages, then reply with
send_message (conversationId in the body); send_message also starts a new
conversation with a recipient.

COMMENTS:
list_commented_posts lists posts with comments and list_post_comments reads
them. create_comment comments on a post; create_comment_reply replies to one
comment in its thread.
"""

logger = logging.getLogger(__name__)


def hubspot_tools(spec: LoadedSpec) -> tuple[str, ...]:
    missing = [op for op in HUBSPOT_OPERATIONS if op not in spec.operations]
    for operation_id in missing:
        logger.warning(
            "HubSpot v2 operation %s is not in the spec from %s, not listed",
            operation_id,
            spec.source,
        )
    return tuple(tool_name(op) for op in HUBSPOT_OPERATIONS if op in spec.operations)


def hubspot_surface(tools: Sequence[str]) -> Sequence[str] | None:
    return tools if hubspot.is_hubspot_client() else None
