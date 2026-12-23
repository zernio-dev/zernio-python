"""
Centralized tool definitions for MCP and documentation.

This file is the SINGLE SOURCE OF TRUTH for tool parameters and descriptions.
Used by:
- MCP server (server.py) for tool definitions via @use_tool_def decorator
- Documentation generation (generate_docs.py for MDX output)

To update tool documentation, edit ONLY this file.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable


@dataclass
class ParamDef:
    """Definition of a tool parameter."""

    name: str
    type: str
    description: str
    required: bool = False
    default: Any = None

    def to_mdx_row(self) -> str:
        """Generate MDX table row."""
        req = "Yes" if self.required else "No"
        default_str = f"`{self.default}`" if self.default is not None else "-"
        return f"| `{self.name}` | `{self.type}` | {self.description} | {req} | {default_str} |"


@dataclass
class ToolDef:
    """Definition of a tool."""

    name: str
    summary: str  # Short one-line description
    description: str  # Detailed description with usage guidelines
    params: list[ParamDef] = field(default_factory=list)

    def get_docstring(self) -> str:
        """Generate docstring for MCP function."""
        lines = [self.description, ""]

        if self.params:
            lines.append("Args:")
            for param in self.params:
                req = " (required)" if param.required else ""
                default = (
                    f" Default: {param.default}."
                    if param.default is not None and not param.required
                    else ""
                )
                lines.append(f"    {param.name}: {param.description}{req}{default}")

        return "\n".join(lines)

    def to_mdx_section(self) -> str:
        """Generate MDX documentation section."""
        lines = [
            f"### `{self.name}`",
            "",
            self.summary,
            "",
            self.description,
            "",
        ]

        if self.params:
            lines.extend([
                "| Parameter | Type | Description | Required | Default |",
                "|-----------|------|-------------|----------|---------|",
            ])
            lines.extend(p.to_mdx_row() for p in self.params)
            lines.append("")

        return "\n".join(lines)


# =============================================================================
# DECORATOR FOR APPLYING TOOL DEFINITIONS
# =============================================================================


def use_tool_def(tool_name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """
    Decorator to apply tool definition docstring to a function.

    Usage:
        @mcp.tool()
        @use_tool_def("posts_create")
        def posts_create(...):
            ...  # Implementation only, no docstring needed
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        tool = TOOL_DEFINITIONS.get(tool_name)
        if tool:
            # Set docstring on the original function
            func.__doc__ = tool.get_docstring()
        # Return the function directly - no wrapper needed
        # The @mcp.tool() decorator will read __doc__ from this function
        return func

    return decorator


# =============================================================================
# ACCOUNTS TOOLS
# =============================================================================

ACCOUNTS_LIST = ToolDef(
    name="accounts_list",
    summary="List connected social media accounts, one page at a time.",
    description="""List connected social media accounts, one page at a time.

Returns the platform, username, and account ID for each account on the page.
Use this to find account IDs needed for creating posts. In a large workspace
filter by platform, profile_id or search instead of paging through everything.""",
    params=[
        ParamDef(
            name="platform",
            type="str",
            description="Only accounts on this platform (e.g., 'twitter')",
            required=False,
            default="",
        ),
        ParamDef(
            name="profile_id",
            type="str",
            description="Only accounts in this profile",
            required=False,
            default="",
        ),
        ParamDef(
            name="search",
            type="str",
            description="Text matched against account ID, username, display name and platform user ID",
            required=False,
            default="",
        ),
        ParamDef(
            name="limit",
            type="int",
            description="Page size, up to 500",
            required=False,
            default=100,
        ),
        ParamDef(
            name="cursor",
            type="str",
            description="Cursor returned by the previous page. Keep the same filters",
            required=False,
            default="",
        ),
    ],
)

ACCOUNTS_GET = ToolDef(
    name="accounts_get",
    summary="Get one connected account, by account ID or by platform.",
    description="""Get one connected account, by account ID or by platform.

Pass account_id to look the account up by ID, or platform for the account on
that platform. When the platform has no account, or more than one, the answer
lists the matches (ID and name) instead; pick one and call again with
account_id.""",
    params=[
        ParamDef(
            name="platform",
            type="str",
            description="Platform name: twitter, instagram, linkedin, tiktok, bluesky, facebook, youtube, pinterest, threads",
            required=False,
            default="",
        ),
        ParamDef(
            name="account_id",
            type="str",
            description="Account ID from accounts_list. Takes precedence over platform",
            required=False,
            default="",
        ),
    ],
)

# =============================================================================
# PROFILES TOOLS
# =============================================================================

PROFILES_LIST = ToolDef(
    name="profiles_list",
    summary="List profiles, one page at a time.",
    description="""List profiles, one page at a time.

Profiles group multiple social accounts together for easier management.""",
    params=[
        ParamDef(
            name="name",
            type="str",
            description="Only the profile with exactly this name",
            required=False,
            default="",
        ),
        ParamDef(
            name="limit",
            type="int",
            description="Page size, up to 1000",
            required=False,
            default=100,
        ),
        ParamDef(
            name="skip",
            type="int",
            description="How many profiles to skip, for the next page",
            required=False,
            default=0,
        ),
    ],
)

PROFILES_GET = ToolDef(
    name="profiles_get",
    summary="Get details of a specific profile.",
    description="Get details of a specific profile including name, description, and color.",
    params=[
        ParamDef(
            name="profile_id",
            type="str",
            description="The profile ID",
            required=True,
        ),
    ],
)

PROFILES_CREATE = ToolDef(
    name="profiles_create",
    summary="Create a new profile.",
    description="Create a new profile for grouping social accounts.",
    params=[
        ParamDef(
            name="name",
            type="str",
            description="Profile name",
            required=True,
        ),
        ParamDef(
            name="description",
            type="str",
            description="Optional description",
            required=False,
            default="",
        ),
        ParamDef(
            name="color",
            type="str",
            description="Optional hex color (e.g., '#4CAF50')",
            required=False,
            default="",
        ),
    ],
)

PROFILES_UPDATE = ToolDef(
    name="profiles_update",
    summary="Update an existing profile.",
    description="Update an existing profile. Only provided fields will be changed.",
    params=[
        ParamDef(
            name="profile_id",
            type="str",
            description="The profile ID to update",
            required=True,
        ),
        ParamDef(
            name="name",
            type="str",
            description="New name (leave empty to keep current)",
            required=False,
            default="",
        ),
        ParamDef(
            name="description",
            type="str",
            description="New description (leave empty to keep current)",
            required=False,
            default="",
        ),
        ParamDef(
            name="color",
            type="str",
            description="New hex color (leave empty to keep current)",
            required=False,
            default="",
        ),
        ParamDef(
            name="is_default",
            type="bool",
            description="Set as default profile",
            required=False,
            default=False,
        ),
    ],
)

PROFILES_DELETE = ToolDef(
    name="profiles_delete",
    summary="Delete a profile.",
    description="Delete a profile. The profile must have no connected accounts.",
    params=[
        ParamDef(
            name="profile_id",
            type="str",
            description="The profile ID to delete",
            required=True,
        ),
    ],
)

# =============================================================================
# POSTS TOOLS
# =============================================================================

POSTS_LIST = ToolDef(
    name="posts_list",
    summary="List posts with optional filtering.",
    description="""List posts, newest scheduled first, with optional filters.

Filter by status, account, profile, platform, date range or text. Status
options: draft, scheduled, published, failed""",
    params=[
        ParamDef(
            name="status",
            type="str",
            description="Filter by status: draft, scheduled, published, failed. Leave empty for all posts",
            required=False,
            default="",
        ),
        ParamDef(
            name="limit",
            type="int",
            description="Maximum number of posts to return",
            required=False,
            default=10,
        ),
        ParamDef(
            name="account_id",
            type="str",
            description="Only posts published via this account (ID from accounts_list)",
            required=False,
            default="",
        ),
        ParamDef(
            name="profile_id",
            type="str",
            description="Only posts in this profile (ID from profiles_list)",
            required=False,
            default="",
        ),
        ParamDef(
            name="platform",
            type="str",
            description="Only posts with a destination on this platform, e.g. instagram. Comma-separate several",
            required=False,
            default="",
        ),
        ParamDef(
            name="date_from",
            type="str",
            description="Only posts scheduled on or after this date (YYYY-MM-DD) or ISO 8601 datetime",
            required=False,
            default="",
        ),
        ParamDef(
            name="date_to",
            type="str",
            description="Only posts scheduled on or before this calendar day, YYYY-MM-DD (a time part is ignored)",
            required=False,
            default="",
        ),
        ParamDef(
            name="search",
            type="str",
            description="Only posts whose text contains this",
            required=False,
            default="",
        ),
        ParamDef(
            name="page",
            type="int",
            description="Page number, from 1",
            required=False,
            default=1,
        ),
    ],
)

POSTS_GET = ToolDef(
    name="posts_get",
    summary="Get details of a specific post.",
    description="Get full details of a specific post including content, status, and scheduling info.",
    params=[
        ParamDef(
            name="post_id",
            type="str",
            description="The post ID to retrieve",
            required=True,
        ),
    ],
)

POSTS_CREATE = ToolDef(
    name="posts_create",
    summary="Create a social media post (draft, scheduled, or immediate).",
    description="""Create a social media post. Can be saved as DRAFT, SCHEDULED, or PUBLISHED immediately.

⚠️ IMPORTANT - Choose the correct mode based on user intent:

**DRAFT MODE (is_draft=True)**
Use when user says: "draft", "borrador", "save for later", "don't publish", "save it", "guardar"
→ Post is saved but NOT published and NOT scheduled. User can edit it later.
→ Works before any account is connected: the draft saves without that
  platform and the reply says how to connect it.

**IMMEDIATE MODE (publish_now=True)**
Use when user says: "publish now", "post now", "publica ya", "immediately", "right now", "ahora"
→ Post goes live IMMEDIATELY.

**SCHEDULED MODE (default)**
Use when user says: "schedule", "programar", "in X minutes/hours", "at 3pm", "tomorrow"
→ Post is scheduled for future publication. Use schedule_minutes to set the delay.

⚠️ MULTI-ACCOUNT USERS (agencies, multi-client setups):
If the user has more than one account on the target platform, you MUST pass
`account_id`. Call `accounts_list` (or `profiles_list` then `accounts_list`)
first to discover the right ID. If you omit account_id when multiple accounts
exist, the tool returns an error listing the candidates - use it to retry.

Examples:
- "Create a draft tweet" → is_draft=True
- "Post this to Twitter now" → publish_now=True
- "Schedule a LinkedIn post for 2 hours from now" → schedule_minutes=120
- "Post this to Acme's Twitter" → call accounts_list, find Acme's twitter ID, pass account_id""",
    params=[
        ParamDef(
            name="content",
            type="str",
            description="The post text/content",
            required=True,
        ),
        ParamDef(
            name="platform",
            type="str",
            description="Target platform: twitter, instagram, linkedin, tiktok, bluesky, facebook, youtube, pinterest, threads",
            required=True,
        ),
        ParamDef(
            name="account_id",
            type="str",
            description="Specific account ID to post from. REQUIRED when the user has multiple accounts on this platform. Call accounts_list first to find IDs. Leave empty only if there is exactly one account for this platform.",
            required=False,
            default="",
        ),
        ParamDef(
            name="profile_id",
            type="str",
            description="Scope account resolution to one profile (e.g. one client in an agency setup). Use when account_id is unknown but the target profile is. Call profiles_list to find IDs.",
            required=False,
            default="",
        ),
        ParamDef(
            name="is_draft",
            type="bool",
            description="Set to True to save as DRAFT (not published, not scheduled). Use when user wants to save without publishing",
            required=False,
            default=False,
        ),
        ParamDef(
            name="publish_now",
            type="bool",
            description="Set to True to publish IMMEDIATELY. Post goes live right now",
            required=False,
            default=False,
        ),
        ParamDef(
            name="schedule_minutes",
            type="int",
            description="Minutes from now to schedule. Only used when is_draft=False AND publish_now=False",
            required=False,
            default=60,
        ),
        ParamDef(
            name="media_urls",
            type="str",
            description="Comma-separated public URLs of images or videos, used as is (no upload). Each must be a direct link to the file, not a web page; Google Drive links shared with anyone work. A file you hold: media_get_media_presigned_url; a file on the user's device: media_generate_upload_link",
            required=False,
            default="",
        ),
        ParamDef(
            name="title",
            type="str",
            description="Post title (required for YouTube, recommended for Pinterest)",
            required=False,
            default="",
        ),
    ],
)

POSTS_PUBLISH_NOW = ToolDef(
    name="posts_publish_now",
    summary="Publish a post immediately.",
    description="""Publish a post immediately to a platform. The post goes live right away.

Use this when user explicitly wants to publish NOW, not schedule for later.
This is a convenience wrapper around posts_create with publish_now=True.

⚠️ MULTI-ACCOUNT USERS: pass `account_id` when the user has more than one
account on this platform. Call `accounts_list` first to find the right ID.""",
    params=[
        ParamDef(
            name="content",
            type="str",
            description="The post text/content",
            required=True,
        ),
        ParamDef(
            name="platform",
            type="str",
            description="Target platform: twitter, instagram, linkedin, tiktok, bluesky, etc.",
            required=True,
        ),
        ParamDef(
            name="account_id",
            type="str",
            description="Specific account ID. REQUIRED when the user has multiple accounts on this platform. Leave empty only if there is exactly one.",
            required=False,
            default="",
        ),
        ParamDef(
            name="profile_id",
            type="str",
            description="Scope auto-resolution to a single profile when account_id is unknown.",
            required=False,
            default="",
        ),
        ParamDef(
            name="media_urls",
            type="str",
            description="Comma-separated public URLs of images or videos, used as is (no upload). Each must be a direct link to the file, not a web page; Google Drive links shared with anyone work. A file you hold: media_get_media_presigned_url; a file on the user's device: media_generate_upload_link",
            required=False,
            default="",
        ),
    ],
)

POSTS_CROSS_POST = ToolDef(
    name="posts_cross_post",
    summary="Post the same content to multiple platforms.",
    description="""Post the same content to multiple platforms at once.

⚠️ IMPORTANT - Choose the correct mode based on user intent:

**DRAFT MODE (is_draft=True)**
Use when user says: "draft", "borrador", "save for later", "don't publish"
→ Posts are saved but NOT published. User can edit them later.
→ Platforms with no connected account are left off the draft and the reply
  says how to connect them.

**IMMEDIATE MODE (publish_now=True)**
Use when user says: "publish now", "post now", "immediately"
→ Posts go live IMMEDIATELY on all platforms.

**SCHEDULED MODE (default)**
Use when user says: "schedule", "programar", "in X hours"
→ Posts are scheduled for 1 hour from now.

⚠️ MULTI-ACCOUNT USERS:
- To pick a specific account per platform, pass `account_ids` parallel to
  `platforms` (same order, comma-separated). Use empty string for a position
  to fall back to profile/auto-resolution.
- To target multiple accounts of the SAME platform in one call, repeat the
  platform: platforms='twitter,twitter', account_ids='acc_a,acc_b'.
- If you omit account_ids and the user has multiple accounts for any of the
  requested platforms, the tool errors with the candidate list - use it to retry.""",
    params=[
        ParamDef(
            name="content",
            type="str",
            description="The post text/content",
            required=True,
        ),
        ParamDef(
            name="platforms",
            type="str",
            description="Comma-separated list of platforms (e.g., 'twitter,linkedin,bluesky'). Repeat a platform to target multiple accounts of it: 'twitter,twitter'.",
            required=True,
        ),
        ParamDef(
            name="account_ids",
            type="str",
            description="Comma-separated account IDs, parallel to `platforms`. Empty positions fall back to profile/auto-resolution. Required for multi-account users to disambiguate.",
            required=False,
            default="",
        ),
        ParamDef(
            name="profile_id",
            type="str",
            description="Scope auto-resolution to one profile when account_ids is empty.",
            required=False,
            default="",
        ),
        ParamDef(
            name="is_draft",
            type="bool",
            description="Set to True to save as DRAFT (not published). Use when user wants to save without publishing",
            required=False,
            default=False,
        ),
        ParamDef(
            name="publish_now",
            type="bool",
            description="Set to True to publish IMMEDIATELY to all platforms",
            required=False,
            default=False,
        ),
        ParamDef(
            name="media_urls",
            type="str",
            description="Comma-separated public URLs of images or videos, used as is (no upload). Each must be a direct link to the file, not a web page; Google Drive links shared with anyone work. A file you hold: media_get_media_presigned_url; a file on the user's device: media_generate_upload_link",
            required=False,
            default="",
        ),
    ],
)

POSTS_UPDATE = ToolDef(
    name="posts_update",
    summary="Update an existing post.",
    description="""Update an existing post.

Only draft, scheduled, and failed posts can be updated.
Published posts cannot be modified.""",
    params=[
        ParamDef(
            name="post_id",
            type="str",
            description="The post ID to update",
            required=True,
        ),
        ParamDef(
            name="content",
            type="str",
            description="New content (leave empty to keep current)",
            required=False,
            default="",
        ),
        ParamDef(
            name="scheduled_for",
            type="str",
            description="New schedule time as ISO string (leave empty to keep current)",
            required=False,
            default="",
        ),
        ParamDef(
            name="title",
            type="str",
            description="New title (leave empty to keep current)",
            required=False,
            default="",
        ),
    ],
)

POSTS_DELETE = ToolDef(
    name="posts_delete",
    summary="Delete a post.",
    description="""Delete a post by ID.

Published posts cannot be deleted.""",
    params=[
        ParamDef(
            name="post_id",
            type="str",
            description="The post ID to delete",
            required=True,
        ),
    ],
)

POSTS_RETRY = ToolDef(
    name="posts_retry",
    summary="Retry a failed post.",
    description="Retry publishing a failed post. Only works on posts with 'failed' status.",
    params=[
        ParamDef(
            name="post_id",
            type="str",
            description="The ID of the failed post to retry",
            required=True,
        ),
    ],
)

POSTS_LIST_FAILED = ToolDef(
    name="posts_list_failed",
    summary="List all failed posts.",
    description="List all failed posts that can be retried.",
    params=[
        ParamDef(
            name="limit",
            type="int",
            description="Maximum number of posts to return",
            required=False,
            default=10,
        ),
    ],
)

POSTS_RETRY_ALL_FAILED = ToolDef(
    name="posts_retry_all_failed",
    summary="Retry all failed posts.",
    description="""Retry all failed posts at once, up to 50 per call.

This also resends posts whose error says they may already be live, which can publish them twice. Call posts_list_failed with limit=50 first. If any error says that, tell the user which posts, and retry the others one by one with posts_retry.""",
    params=[],
)

# =============================================================================
# DOCS TOOLS
# =============================================================================

DOCS_SEARCH = ToolDef(
    name="docs_search",
    summary="Search the Late API documentation.",
    description="""Search across the Late API documentation to find relevant information, code examples, API references, and guides.

Use this tool when you need to answer questions about Late, find specific documentation, understand how features work, or locate implementation details.

The search returns contextual content with section titles and relevant snippets.""",
    params=[
        ParamDef(
            name="query",
            type="str",
            description="Search query (e.g., 'webhooks', 'create post', 'authentication')",
            required=True,
        ),
    ],
)

SUPPORT_ASK = ToolDef(
    name="support_ask",
    summary="Ask Zernio's Support Assistant to diagnose a problem (paid).",
    description="""Ask Zernio's Support Assistant to diagnose a problem with the user's Zernio workspace.

PAID: typically $0.10 to $0.50 per question, never more than max_cost_usd. Failed questions are free.

Use this once per unexplained Zernio API error, after docs_search did not explain it. Never loop or retry: identical arguments return the same run, not a new one. For a follow-up, pass thread_id from the previous answer.

Requires an unrestricted Zernio API key. OAuth connectors (claude.ai, ChatGPT) and restricted or profile-scoped keys cannot use it.

If the answer is not ready within wait_seconds, the result carries the runId; fetch it later with support_assistant_get_support_answer.""",
    params=[
        ParamDef(
            name="question",
            type="str",
            description="The problem to diagnose, with the error message and what was attempted",
            required=True,
        ),
        ParamDef(
            name="thread_id",
            type="str",
            description="Continue an earlier conversation (threadId from a previous answer)",
        ),
        ParamDef(
            name="post_id",
            type="str",
            description="Post the assistant should look at",
        ),
        ParamDef(
            name="account_id",
            type="str",
            description="Account the assistant should look at",
        ),
        ParamDef(
            name="profile_id",
            type="str",
            description="Profile the assistant should look at",
        ),
        ParamDef(
            name="max_cost_usd",
            type="float",
            description="Cost cap in USD for this question (0.5 to 3)",
            default=1.0,
        ),
        ParamDef(
            name="wait_seconds",
            type="int",
            description="How long to wait for the answer before returning the run id (0 to 120)",
            default=45,
        ),
    ],
)

# =============================================================================
# SIGN-UP HANDOFF TOOLS
# =============================================================================

AUTH_START_SIGNUP = ToolDef(
    name="auth_start_signup",
    summary="Start a Zernio sign-up: get a browser link for the user to approve.",
    description="""Get the user a Zernio account and API key when this local server has no ZERNIO_API_KEY.

Returns browserUrl: show it to the user and ask them to open it, sign up (or log in) and click Authorize. Then call auth_wait_for_signup, which returns the key once the user approves.

The link expires 60 minutes after this call (expiresAt). Each time the user opens it, the 60 minutes start again, up to 24 hours (2 hours until they open it signed in), so there is time to sign up and verify an email. The first account to open it signed in is the only one that can approve it. Calling this again while a link is waiting returns the same link; pass restart=true for a new one. Zernio allows 10 links per IP address every 10 minutes.

Only for the local (STDIO) server. With a key already configured, or on the hosted server, it creates nothing and says so.""",
    params=[
        ParamDef(
            name="device_name",
            type="str",
            description="Names the key in the Zernio dashboard as 'CLI (<device_name>)', up to 100 characters",
            default="Zernio MCP",
        ),
        ParamDef(
            name="restart",
            type="bool",
            description="Discard a link still waiting for the user and create a new one",
            default=False,
        ),
    ],
)

AUTH_WAIT_FOR_SIGNUP = ToolDef(
    name="auth_wait_for_signup",
    summary="Wait for the user to approve the sign-up and receive the API key.",
    description="""Poll Zernio until the user approves the link from auth_start_signup, declines it, or it expires.

Polls at Zernio's interval (5 seconds), backing off while the user has not approved yet and on errors, for up to wait_seconds, until the link expires. The expiry moves later each time the user opens the link, and this follows it. status pending means call this again.

On approval it returns apiKey exactly once: store it right away as ZERNIO_API_KEY where the user keeps secrets (the project's .env kept out of git, or this server's env config), and never print it in chat. This server uses the key for the rest of the session.""",
    params=[
        ParamDef(
            name="wait_seconds",
            type="int",
            description="How long to keep polling in this call before returning status pending (0 to 900)",
            default=60,
        ),
    ],
)

# =============================================================================
# MEDIA TOOLS
# =============================================================================

MEDIA_GENERATE_UPLOAD_LINK = ToolDef(
    name="media_generate_upload_link",
    summary="Generate a browser upload link for files on the user's device.",
    description="""Generate a browser upload page for files the user has on their own device.

Only for that case: media already at a public URL goes straight into media_urls, and a file
you hold yourself goes through media_get_media_presigned_url.
The flow is:
1. Call this tool to get an upload URL
2. Ask the user to open the URL in their browser and upload
3. Call media_check_upload_status with the token to get the file URLs
4. Pass those URLs in media_urls of posts_create""",
    params=[],
)

MEDIA_CHECK_UPLOAD_STATUS = ToolDef(
    name="media_check_upload_status",
    summary="Check upload status and get file URLs.",
    description="""Check the status of an upload token and get uploaded file URLs.

Use this after the user has uploaded files through the browser upload page.
Returns: pending (waiting for upload), completed (files ready), or expired (token expired).""",
    params=[
        ParamDef(
            name="token",
            type="str",
            description="The upload token from media_generate_upload_link",
            required=True,
        ),
    ],
)


# =============================================================================
# CONVERSIONS TOOLS
# =============================================================================

CONVERSIONS_GET_SETUP = ToolDef(
    name="conversions_get_setup",
    summary="See a profile's conversion tracking setup.",
    description="""See where a profile's conversion tracking stands: its tracking sites (is the
site tag live, which setup checks failed) and its forwarding rules (which ad
platform destination receives which events).

Call it first when asked to add, check or fix Zernio conversion tracking. It
ends with a NEXT STEP line holding the exact call to make next. The setup is
finished only after conversions_send_test_event reports a delivery: always end
with that call.""",
    params=[
        ParamDef(
            name="profile_id",
            type="str",
            description="Profile whose setup to read (from profiles_list)",
            required=True,
        ),
    ],
)

CONVERSIONS_SEND_TEST_EVENT = ToolDef(
    name="conversions_send_test_event",
    summary="Send a test conversion through the profile's forwarding rules.",
    description="""Send one test conversion through the profile's forwarding rules, like the
dashboard's Send test event button, and report each destination's outcome:
sent in test mode, refused (with the platform's reason), no test mode, or not
taken by its rule. The event is not stored and records no real conversion.

This is the required final step of every conversions setup: call it after
installing tracking, and do not report the setup done until every destination
reports sent in test mode or no test mode. Only profile_id is needed:
test_code is optional.""",
    params=[
        ParamDef(
            name="profile_id",
            type="str",
            description="Profile whose forwarding rules receive the test event",
            required=True,
        ),
        ParamDef(
            name="event_name",
            type="str",
            description="Event to test, such as Purchase, Lead or CompleteRegistration",
            default="Purchase",
        ),
        ParamDef(
            name="value",
            type="float",
            description="Conversion value in currency units, not cents",
        ),
        ParamDef(
            name="currency",
            type="str",
            description="ISO 4217 code, sent only with value",
            default="USD",
        ),
        ParamDef(
            name="test_code",
            type="str",
            description="Optional. Leave it out: Zernio sends its own test code (ZERNIO_TEST), which keeps the event out of real results, and reports each platform's answer. Pass the code from Meta Events Manager > Test events only to also watch the event arrive there",
        ),
        ParamDef(
            name="source_url",
            type="str",
            description="Page the conversion happened on. Defaults to the home page of the profile's tracking site",
        ),
    ],
)

CONVERSIONS_GET_INSTALL_SNIPPET = ToolDef(
    name="conversions_get_install_snippet",
    summary="Get the code that installs Zernio conversions in a stack.",
    description="""Get the exact code to add Zernio conversion tracking for one stack:

- site_tag: the site's tag lines for <head> plus the browser zernio('track', ...) call.
- node: track() with @zernio/node, for the backend.
- python: track() with zernio-sdk, for the backend.
- lovable: the prompt to paste in a Lovable app.

A site with a backend needs both site_tag and its backend stack: send each
conversion from both with the same eventId, so ad platforms count it once.
Use the values returned as they are; never invent a tag, site key or profile id.
The API key goes in the ZERNIO_API_KEY environment variable, never in code.

node and python also return a curl that sends a test event without running the
app. Every answer ends with a NEXT STEP line: the conversions_send_test_event
call that is the required final step of the setup.""",
    params=[
        ParamDef(
            name="stack",
            type="str",
            description="site_tag, node, python or lovable",
            required=True,
        ),
        ParamDef(
            name="profile_id",
            type="str",
            description="Profile to install; enough when it has one tracking site",
        ),
        ParamDef(
            name="site_id",
            type="str",
            description="Tracking site to install, when the profile has several",
        ),
    ],
)


# =============================================================================
# ALL TOOL DEFINITIONS REGISTRY
# =============================================================================

TOOL_DEFINITIONS: dict[str, ToolDef] = {
    # Accounts
    "accounts_list": ACCOUNTS_LIST,
    "accounts_get": ACCOUNTS_GET,
    # Profiles
    "profiles_list": PROFILES_LIST,
    "profiles_get": PROFILES_GET,
    "profiles_create": PROFILES_CREATE,
    "profiles_update": PROFILES_UPDATE,
    "profiles_delete": PROFILES_DELETE,
    # Posts
    "posts_list": POSTS_LIST,
    "posts_get": POSTS_GET,
    "posts_create": POSTS_CREATE,
    "posts_publish_now": POSTS_PUBLISH_NOW,
    "posts_cross_post": POSTS_CROSS_POST,
    "posts_update": POSTS_UPDATE,
    "posts_delete": POSTS_DELETE,
    "posts_retry": POSTS_RETRY,
    "posts_list_failed": POSTS_LIST_FAILED,
    "posts_retry_all_failed": POSTS_RETRY_ALL_FAILED,
    # Media
    "media_generate_upload_link": MEDIA_GENERATE_UPLOAD_LINK,
    "media_check_upload_status": MEDIA_CHECK_UPLOAD_STATUS,
    # Docs
    "docs_search": DOCS_SEARCH,
    # Support
    "support_ask": SUPPORT_ASK,
    # Sign-up handoff
    "auth_start_signup": AUTH_START_SIGNUP,
    "auth_wait_for_signup": AUTH_WAIT_FOR_SIGNUP,
    # Conversions
    "conversions_get_setup": CONVERSIONS_GET_SETUP,
    "conversions_send_test_event": CONVERSIONS_SEND_TEST_EVENT,
    "conversions_get_install_snippet": CONVERSIONS_GET_INSTALL_SNIPPET,
}


# =============================================================================
# DOCUMENTATION GENERATION
# =============================================================================


def generate_mdx_tools_reference() -> str:
    """Generate MDX documentation for all tools."""
    sections = [
        "## Tool Reference",
        "",
        "Detailed parameters for each MCP tool.",
        "",
    ]

    # Group by category
    categories = {
        "Accounts": ["accounts_list", "accounts_get"],
        "Profiles": [
            "profiles_list",
            "profiles_get",
            "profiles_create",
            "profiles_update",
            "profiles_delete",
        ],
        "Posts": [
            "posts_create",
            "posts_publish_now",
            "posts_cross_post",
            "posts_list",
            "posts_get",
            "posts_update",
            "posts_delete",
            "posts_retry",
            "posts_list_failed",
            "posts_retry_all_failed",
        ],
        "Media": ["media_generate_upload_link", "media_check_upload_status"],
        "Docs": ["docs_search"],
        "Support": ["support_ask"],
        "Sign-up": ["auth_start_signup", "auth_wait_for_signup"],
        "Conversions": [
            "conversions_get_setup",
            "conversions_send_test_event",
            "conversions_get_install_snippet",
        ],
    }

    for category, tool_names in categories.items():
        sections.append(f"### {category}")
        sections.append("")
        for name in tool_names:
            tool = TOOL_DEFINITIONS.get(name)
            if tool:
                sections.append(tool.to_mdx_section())
        sections.append("")

    return "\n".join(sections)


def get_tool_docstring(tool_name: str) -> str:
    """Get the docstring for a tool, formatted for MCP."""
    tool = TOOL_DEFINITIONS.get(tool_name)
    if not tool:
        return ""
    return tool.get_docstring()
