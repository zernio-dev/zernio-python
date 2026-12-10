"""
Zernio MCP Server.

Exposes Zernio API functionality through Model Context Protocol.

Usage:
    # Run directly
    uv run python -m late.mcp.server

    # Or in Claude Desktop config:
    {
        "mcpServers": {
            "zernio": {
                "command": "uvx",
                "args": ["--from", "zernio-sdk[mcp]", "zernio-mcp"],
                "env": {
                    "ZERNIO_API_KEY": "your_api_key"
                }
            }
        }
    }
"""

from __future__ import annotations

import asyncio
import difflib
import json
import os
import re
import threading
import time
import uuid
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import cached_property
from itertools import zip_longest
from typing import TYPE_CHECKING, Any

import httpx
from fastmcp import FastMCP
from fastmcp.exceptions import McpError
from fastmcp.server.dependencies import get_access_token, get_http_request
from fastmcp.server.transforms.search import BM25SearchTransform
from fastmcp.server.transforms.search.base import serialize_tools_for_output_markdown
from fastmcp.server.transforms.search.bm25 import _BM25Index
from mcp.types import INVALID_PARAMS, ToolAnnotations

from late import Late, PostStatus
from late.client.exceptions import LateAPIError, LateError, LateRateLimitError
from late.models import PostsListResponse

from . import signup
from .apps import APP_TOOLS, apps_enabled, register_apps
from .auth import build_auth_provider, forget_rejected_token
from .conversion_snippets import (
    PLACEHOLDER_TEST_CODE,
    SETUP_DOCS_URL,
    SITE_STACKS,
    TEST_EVENT_EMAIL,
    TEST_EVENT_USER_AGENT,
    Stack,
    lovable_prompt,
    node_snippet,
    python_snippet,
    site_label,
    site_tag_snippet,
    test_curl,
    test_event_call,
    test_event_next_step,
)
from .hubspot import (
    HUBSPOT_INSTRUCTIONS,
    HUBSPOT_TOOLS,
    ExplicitToolsInstructionsMiddleware,
    is_hubspot_client,
)
from .idempotency import same_arguments_key
from .media_items import media_item
from .middleware import (
    FEEDBACK_TOOL,
    ArgumentNamesMiddleware,
    FeedbackSourceMiddleware,
    PaymentRequiredGuidanceMiddleware,
    PresignedUploadMiddleware,
    RateLimitGuidanceMiddleware,
    ToolGuidanceMiddleware,
    WellFormedOutputMiddleware,
    WellFormedOutputTransform,
)
from .resources import V2_NOTICE, register_resources
from .token_access import caller_access, reachable_tools
from .tool_definitions import TOOL_DEFINITIONS
from .user_agent import mcp_user_agent

if TYPE_CHECKING:
    from collections.abc import Sequence

    from fastmcp.resources import Resource, ResourceTemplate
    from fastmcp.server.context import Context
    from fastmcp.server.transforms import (
        GetResourceNext,
        GetResourceTemplateNext,
        GetToolNext,
    )
    from fastmcp.tools import Tool
    from fastmcp.utilities.versions import VersionSpec

# Context variable to store the Zernio API key for the current connection
_zernio_api_key: ContextVar[str | None] = ContextVar("zernio_api_key", default=None)

# Cache for documentation content
_docs_cache: dict[str, tuple[str, datetime]] = {}
_DOCS_URL = "https://docs.zernio.com/llms-full.txt"
_CONNECT_ACCOUNTS_URL = "https://zernio.com/dashboard/connections"
# Platforms a post can target (POSTING_PLATFORMS in the API). A name outside
# this set is a typo or alias, never "connect an account first".
_POSTING_PLATFORMS = (
    "twitter", "instagram", "facebook", "linkedin", "tiktok", "youtube", "threads",
    "pinterest", "reddit", "bluesky", "googlebusiness", "telegram", "snapchat",
    "whatsapp", "discord", "slack",
)
_CACHE_TTL_HOURS = 24

_ACCOUNT_CANDIDATES_SHOWN = 25
_ACCOUNTS_PAGE_SIZE = 100
_ACCOUNTS_MAX_PAGE_SIZE = 500
_PROFILES_PAGE_SIZE = 100
_PROFILES_MAX_PAGE_SIZE = 1000
_RETRY_ALL_BUDGET_SECONDS = 300.0
# The agent already retries a failed tool call, so the SDK retries once, not
# twice: a read that keeps timing out holds a tool thread ~60 s instead of
# ~91 s, and an overloaded API sees two attempts per call instead of three.
_UPSTREAM_MAX_ATTEMPTS = 2

# A client per call cost a TLS handshake and ~6 ms CPU each, so connections are
# reused, whatever the caller's key. The pool is per thread, not per process:
# httpcore's sync pool scans every connection under one lock on each request,
# and 40 tool threads sharing it made call_tool 40% slower than no pooling.
_thread_state = threading.local()


class _ApiTransport(httpx.BaseTransport):
    def __init__(self, inner: httpx.BaseTransport | None = None) -> None:
        self._inner = inner or httpx.HTTPTransport()

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        response = self._inner.handle_request(request)
        if response.status_code == 401:
            bearer = request.headers.get("Authorization", "")
            forget_rejected_token(bearer.removeprefix("Bearer "))
        return response

    def close(self) -> None:
        self._inner.close()


def _api_transport() -> httpx.BaseTransport:
    transport = getattr(_thread_state, "transport", None)
    if transport is None:
        transport = _thread_state.transport = _ApiTransport()
    return transport

# Always-visible core: the 20 hand-written ergonomic tools (guardrails +
# LLM-shaped args, preferred over their raw generated twins) plus the generated
# tools most sessions need, chosen by measured use. Every pinned definition is
# sent on every turn of every session, so a tool few sessions call stays behind
# the BM25 tool-search transform (search_tools / call_tool) with the rest of the
# generated tools.
_PINNED_TOOLS = [
    # Hand-written ergonomic tools
    "accounts_list", "accounts_get",
    "profiles_list", "profiles_get", "profiles_create", "profiles_update", "profiles_delete",
    "posts_list", "posts_get", "posts_create", "posts_publish_now", "posts_cross_post",
    "posts_update", "posts_delete", "posts_retry", "posts_list_failed", "posts_retry_all_failed",
    "media_generate_upload_link", "media_check_upload_status",
    "docs_search", "zernio_overview",
    # Paid diagnosis and its poll fallback
    "support_ask", "support_assistant_get_support_answer",
    # Posting operations not covered by the ergonomic set
    "posts_unpublish_post", "posts_edit_post", "media_get_media_presigned_url",
    # Pre-publish validation
    "validate_post", "validate_media",
    # Account health
    "accounts_get_all_accounts_health", "accounts_get_account_health",
    "accounts_get_follower_stats",
    # Inbox conversations: read, then reply
    "messages_list_inbox_conversations", "messages_get_inbox_conversation_messages",
    "messages_send_inbox_message",
    # Cross-platform analytics basics
    "analytics_get_analytics", "analytics_get_best_time_to_post",
    "analytics_get_daily_metrics", "analytics_get_post_timeline",
    # Engagement on published posts
    "comments_list_inbox_comments", "comments_get_inbox_post_comments",
    "comments_reply_to_inbox_post",
    "mentions_list_inbox_mentions",
    # Report bugs and missing features to Zernio
    FEEDBACK_TOOL,
    # MCP Apps display tools, while the ZERNIO_MCP_APPS trial is on
    *(APP_TOOLS if apps_enabled() else []),
]

def _tool_oauth_scopes() -> dict[str, tuple[str, ...]]:
    """The spec's x-oauth-scopes by generated tool name; empty before generation."""
    try:
        from .generated_tools import TOOL_OAUTH_SCOPES
    except ImportError:
        return {}
    return TOOL_OAUTH_SCOPES


def _tool_group_reads() -> frozenset[str] | None:
    """The grouped tools the API's group gate counts as reads; None before generation."""
    try:
        from .generated_tools import TOOL_GROUP_READS
    except ImportError:
        return None
    return TOOL_GROUP_READS


def _tool_resource_groups() -> dict[str, str]:
    """The spec's x-resource-group by generated tool name; empty before generation."""
    try:
        from .generated_tools import TOOL_RESOURCE_GROUPS
    except ImportError:
        return {}
    return TOOL_RESOURCE_GROUPS


_SEARCH_TOOL = "search_tools"
_CALL_TOOL = "call_tool"
_MAX_TOOL_SUGGESTIONS = 3
# difflib ratio from which a guessed name is taken for a misspelling of a real one.
_TYPO_SIMILARITY = 0.85
# `?tools=` on the server URL replaces the default listing: `all` lists every
# tool, a comma-separated list of names lists exactly those. For integrators
# that run their own tool discovery and need full definitions from tools/list.
_TOOLS_QUERY_PARAM = "tools"
_ALL_TOOLS = "all"
# tools/list page size. The default listing fits on one page with room to grow;
# `?tools=all` is paginated, and clients follow nextCursor.
_TOOLS_PAGE_SIZE = 100


def _requested_tools() -> list[str] | None:
    """Tool names from the request's `?tools=`, or None when absent or not HTTP."""
    try:
        request = get_http_request()
    except RuntimeError:
        return None
    raw = request.query_params.get(_TOOLS_QUERY_PARAM, "")
    names = [name.strip() for name in raw.split(",") if name.strip()]
    return list(dict.fromkeys(names)) or None


class _AnnotatedBM25SearchTransform(BM25SearchTransform):
    """BM25SearchTransform whose synthetic tools carry ToolAnnotations.

    fastmcp builds search_tools/call_tool without annotations (still true in
    4.2.1). Clients that gate approval on hints treat an unannotated tool as
    needing confirmation, so codex-cli auto-denies both in non-interactive
    `codex exec` runs and reports "user cancelled MCP tool call".

    Wrapping the parent's Tool via model_copy instead of rebuilding it keeps
    the upstream closure by reference, so future upstream fixes to it (4.0
    adds a catalog-membership check inside call_tool) are inherited.
    """

    def _make_search_tool(self) -> Tool:
        return self._search_tool

    def _make_call_tool(self) -> Tool:
        return self._call_tool

    @cached_property
    def _search_tool(self) -> Tool:
        # Pure in-memory catalog search: no external calls, no state change.
        return super()._make_search_tool().model_copy(
            update={
                "description": (
                    "Search the tools that are not listed up front, by what you want "
                    "to do. Returns the best matches as markdown: name, description "
                    "and parameters. Run one with call_tool using its exact name."
                ),
                "annotations": ToolAnnotations(
                    title="Search available tools",
                    readOnlyHint=True,
                    destructiveHint=False,
                    openWorldHint=False,
                )
            }
        )

    @cached_property
    def _call_tool(self) -> Tool:
        # Dispatches to any hidden tool, including writes to external
        # platforms, so it must not claim to be read-only: that would bypass
        # client approval for every write reachable through the proxy.
        return super()._make_call_tool().model_copy(
            update={
                "description": (
                    "Run a tool found with search_tools, by its exact name, with the "
                    "arguments its parameters describe. An unknown name returns the "
                    "closest matching tools."
                ),
                "annotations": ToolAnnotations(
                    title="Call a tool discovered via search",
                    readOnlyHint=False,
                    destructiveHint=True,
                    openWorldHint=True,
                )
            }
        )

    # The catalog is fixed for the life of the process (tools are registered at
    # import and no tool carries per-user visibility or auth), so the visible
    # catalog is read once and the BM25 index is reused by identity. FastMCP
    # otherwise rebuilds the catalog and SHA-256s every tool's text on each
    # search: ~14 ms of the ~18 ms CPU a search_tools call costs on one core.
    # Revisit if tools ever become per-user or get registered at runtime.
    _visible_tools: Sequence[Tool] | None = None

    async def _get_visible_tools(self, ctx: Context) -> Sequence[Tool]:
        if self._visible_tools is None:
            self._visible_tools = await super()._get_visible_tools(ctx)
        return self._visible_tools

    async def transform_tools(self, tools: Sequence[Tool]) -> Sequence[Tool]:
        # Filtered here, not in a list_tools middleware: the search catalog is
        # read through list_tools middleware and cached for every caller
        # (_get_visible_tools), while transforms are bypassed for it.
        return reachable_tools(
            await self._listed(tools),
            _tool_oauth_scopes(),
            _tool_resource_groups(),
            group_reads=_tool_group_reads(),
        )

    async def _listed(self, tools: Sequence[Tool]) -> Sequence[Tool]:
        if is_hubspot_client():
            # HubSpot's app: its explicit tools only, whatever the URL asks.
            by_name = {t.name: t for t in tools}
            return [by_name[name] for name in HUBSPOT_TOOLS if name in by_name]
        requested = _requested_tools()
        if requested is None:
            return await super().transform_tools(tools)
        if requested == [_ALL_TOOLS]:
            return tools
        by_name = {t.name: t for t in tools}
        unknown = [name for name in requested if name not in by_name]
        if unknown:
            message = _unknown_tools_message(unknown, list(by_name))
            raise McpError(code=INVALID_PARAMS, message=message)
        return [by_name[name] for name in requested]

    async def get_tool(
        self, name: str, call_next: GetToolNext, *, version: VersionSpec | None = None
    ) -> Tool | None:
        # HubSpot's app may call only what it lists: search_tools, call_tool
        # and every other tool are unknown to it.
        if is_hubspot_client() and name not in HUBSPOT_TOOLS:
            return None
        return await super().get_tool(name, call_next, version=version)

    # The resources describe search_tools/call_tool, which HubSpot's app lacks.
    async def transform_resources(self, resources: Sequence[Resource]) -> Sequence[Resource]:
        return [] if is_hubspot_client() else resources

    async def transform_resource_templates(
        self, templates: Sequence[ResourceTemplate]
    ) -> Sequence[ResourceTemplate]:
        return [] if is_hubspot_client() else templates

    async def get_resource(
        self, uri: str, call_next: GetResourceNext, *, version: VersionSpec | None = None
    ) -> Resource | None:
        if is_hubspot_client():
            return None
        return await call_next(uri, version=version)

    async def get_resource_template(
        self,
        uri: str,
        call_next: GetResourceTemplateNext,
        *,
        version: VersionSpec | None = None,
    ) -> ResourceTemplate | None:
        if is_hubspot_client():
            return None
        return await call_next(uri, version=version)

    # The catalog the BM25 index was last built from.
    _indexed_tools: Sequence[Tool] = ()

    async def _search_by_text(
        self, tools: Sequence[Tool], query: str, limit: int | None = None
    ) -> Sequence[Tool]:
        if tools is not self._indexed_tools:
            index = _BM25Index(self._index.k1, self._index.b)
            index.build([_searchable_text(t) for t in tools])
            self._index, self._indexed_names = index, [t.name for t in tools]
            self._indexed_tools = tools
            self._indexed_by_name = {t.name: t for t in tools}
        indices = self._index.query(query, limit or self._max_results)
        return [self._indexed_by_name[self._indexed_names[i]] for i in indices]

    async def _search(self, tools: Sequence[Tool], query: str) -> Sequence[Tool]:
        # Generated descriptions run to thousands of characters, and BM25's
        # length normalisation buried messages_send_inbox_message (then ~15K)
        # even for the query "send inbox message". A tool whose name the query
        # spells out leads.
        # A connector token or restricted key finds only the tools it can call (late.mcp.token_access):
        # the text search then ranks the whole catalog, so hiding the rest leaves
        # the result as long as before. The index stays the one built for the catalog.
        restricted = not caller_access().sees_everything
        by_text = await self._search_by_text(
            tools, query, len(tools) if restricted else None
        )
        named = _tools_named_by(query, tools)
        spanned = self._by_text_rank(_tools_whose_action_spans(query, tools), query)
        found = list({t.name: t for t in [*named, *spanned, *by_text]}.values())
        if restricted:
            found = reachable_tools(
                found,
                _tool_oauth_scopes(),
                _tool_resource_groups(),
                group_reads=_tool_group_reads(),
            )
        return found[: self._max_results]

    def _by_text_rank(self, tools: list[Tool], query: str) -> list[Tool]:
        if not tools:
            return tools
        ranked = [self._indexed_names[i] for i in self._index.query(query, len(self._indexed_names))]
        position = {name: i for i, name in enumerate(ranked)}
        return sorted(tools, key=lambda t: position.get(t.name, len(ranked)))

    async def closest_tools(self, name: str, ctx: Context | None) -> list[str]:
        """Real tool names nearest a mistyped or guessed one, pinned tools included."""
        hidden = await self._get_visible_tools(ctx)
        pinned = sorted(self._always_visible)
        names = [t.name for t in hidden] + pinned
        by_words = [t.name for t in await self._search(hidden, name)]
        by_pinned_words = _names_sharing_words(name, pinned)
        by_spelling = difflib.get_close_matches(name, names, n=_MAX_TOOL_SUGGESTIONS)
        # A near-certain typo (posts_lst) leads: word matches would bury it.
        typos = difflib.get_close_matches(
            name, names, n=_MAX_TOOL_SUGGESTIONS, cutoff=_TYPO_SIMILARITY
        )
        # Word matches lead: they named the intended tool first for every
        # guessed name seen in production, spelling only for some.
        interleaved = [
            n
            for group in zip_longest(by_words, by_pinned_words, by_spelling)
            for n in group
            if n
        ]
        return list(dict.fromkeys([*typos, *interleaved]))[:_MAX_TOOL_SUGGESTIONS]


# The overview ends at the first heading ("### Request shapes") or the Args section.
_END_OF_OVERVIEW = re.compile(r"^\s*(?:#{1,6}\s|Args:\s*$)", re.MULTILINE)


def _searchable_text(tool: Tool) -> str:
    """The tool's name and the overview of what it does.

    FastMCP indexes the whole description plus every argument's description.
    The ad create tools carry a full field reference (~100K characters for
    ad_campaigns_create_standalone_ad, ~90x the average tool), so BM25's length
    normalisation kept them out of the results even for "standalone ad" and
    "lead form ad".
    """
    return f"{tool.name} {_END_OF_OVERVIEW.split(tool.description or '', maxsplit=1)[0]}"


def _tools_named_by(query: str, tools: Sequence[Tool]) -> list[Tool]:
    """Tools whose name, past its area prefix, is three or more words all in the query."""
    query_words = {_singular(w) for w in re.findall(r"[a-z0-9]+", query.lower())}
    named = []
    for tool in tools:
        action_words = {_singular(w) for w in tool.name.split("_")[1:]}
        if len(action_words) >= 3 and action_words <= query_words:
            named.append(tool)
    return named


def _tools_whose_action_spans(query: str, tools: Sequence[Tool]) -> list[Tool]:
    """Tools whose name, from the query's first word on, ends with its last word and holds all of its words.

    "create ad" (or "create_ad") then finds ad_campaigns_create_standalone_ad and
    the messaging ad creates. Two words this common carry almost no BM25 signal,
    so short "create ... ad" overviews (ad_audiences_create_ad_audience) led.
    """
    words = [_singular(w) for w in re.findall(r"[a-z0-9]+", query.lower())]
    if len(words) < 2:
        return []
    spanned = []
    for tool in tools:
        name_words = [_singular(w) for w in tool.name.split("_")]
        if words[0] not in name_words:
            continue
        action = name_words[name_words.index(words[0]) :]
        if action[-1] == words[-1] and set(words) <= set(action):
            spanned.append(tool)
    return spanned


def _singular(word: str) -> str:
    return word[:-1] if word.endswith("s") and not word.endswith("ss") else word


def _names_sharing_words(guess: str, names: Sequence[str]) -> list[str]:
    split_camel_case = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", guess)
    guess_words = set(re.findall(r"[a-z0-9]+", split_camel_case.lower()))
    shared = {name: len(guess_words & set(name.split("_"))) for name in names}
    ranked = sorted(
        (n for n, count in shared.items() if count >= 2), key=lambda n: -shared[n]
    )
    return ranked[:_MAX_TOOL_SUGGESTIONS]


def _unknown_tools_message(unknown: Sequence[str], names: Sequence[str]) -> str:
    parts = []
    for name in unknown:
        # Spelling leads: a configured name that stopped matching is usually a
        # typo or a rename, not a guess from intent.
        closest = list(
            dict.fromkeys(
                difflib.get_close_matches(name, names, n=_MAX_TOOL_SUGGESTIONS)
                + _names_sharing_words(name, names)
            )
        )[:_MAX_TOOL_SUGGESTIONS]
        hint = f" (closest: {', '.join(closest)})" if closest else ""
        parts.append(f"{name}{hint}")
    return (
        f"Unknown tools in ?{_TOOLS_QUERY_PARAM}=: {'; '.join(parts)}. "
        f"Use ?{_TOOLS_QUERY_PARAM}={_ALL_TOOLS} to list every tool."
    )


_DESCRIPTION_HEADING = re.compile(r"^[ \t]*#{1,6}[ \t]+(.+?)[ \t#]*$", re.MULTILINE)


def _serialize_search_results(tools: Sequence[Tool]) -> str:
    """Markdown search results where `### <name>` only ever starts a tool.

    Descriptions carry their own headings ("### Platform support", "### Email threads"); in the flat result
    text a client splitting on headings read those as tools and pinned the next tool's parameters on the wrong
    name (a Grok client saw messages_create_inbox_conversation's participant_id under
    messages_send_inbox_message, 2026-11-17). Demoting them to bold keeps the text and removes the ambiguity.
    """
    demoted = [
        tool.model_copy(update={"description": _DESCRIPTION_HEADING.sub(r"**\1**", tool.description)})
        if tool.description
        else tool
        for tool in tools
    ]
    return serialize_tools_for_output_markdown(demoted)


_search_transform = _AnnotatedBM25SearchTransform(
    always_visible=_PINNED_TOOLS,
    max_results=8,
    search_tool_name=_SEARCH_TOOL,
    call_tool_name=_CALL_TOOL,
    search_result_serializer=_serialize_search_results,
)


# Initialize MCP server
mcp = FastMCP(
    "Zernio",
    instructions="""
Zernio is marketing infrastructure for agents: posting, DMs and comments inbox,
ads, analytics, SMS/WhatsApp/calls and conversions, through one API and MCP.

Available tools are prefixed by resource:
- accounts_* : Manage connected social media accounts
- profiles_* : Manage profiles (groups of accounts)
- posts_*    : Create, list, update, delete posts
- media_*    : Upload images and videos
- messages_*, comments_* : The inbox: DMs and comments across platforms
- ad_*       : Ad accounts, campaigns, creatives, audiences and insights
- analytics_* : Post, account and ads analytics
- whatsapp_*, sms_*, calls_*, phone_numbers_* : WhatsApp, SMS, calls and numbers
- conversions_* : Conversion tracking and server-side events
- email_*    : Read, send, schedule, forward and track mail in connected
               Gmail, Outlook and IMAP mailboxes; drafts, labels, signatures
- calendar_* : Google and Outlook calendar events and availability
- files_*    : Google Drive and OneDrive files
- docs_*     : Search Zernio API documentation
- support_ask : PAID diagnosis of a Zernio API problem
- auth_*     : Local server without a key: the user signs up from a browser
               link and this server receives the key

MULTI-ACCOUNT WORKFLOW (agencies, multi-client setups):
When a user has more than one account on the same platform, you MUST
disambiguate before posting:

  1. Call accounts_list with a platform, profile_id or search filter to
     discover account IDs. It returns one page at a time; follow its cursor
     only when the filters cannot narrow the list further. Workspaces can
     hold tens of thousands of accounts.
  2. Pass account_id to posts_create / posts_publish_now, or account_ids
     (parallel to platforms) to posts_cross_post.

If account_id is omitted and the selection is ambiguous, the write tools
return an error containing the candidate list - read it, pick the right
account, and retry with account_id set. Never guess. The legacy behaviour
of silently picking the first matching account has been removed.

INBOX (DMs):
To answer a DM, read it with messages_list_inbox_conversations and
messages_get_inbox_conversation_messages, then send the reply with
messages_send_inbox_message (conversation_id, account_id, message).

CONVERSION TRACKING:
To add Zernio conversion tracking to a project, call conversions_get_setup
for the profile, then conversions_get_install_snippet for the site tag
(stack site_tag) and for the backend (node or python). Use one eventId for
both the site tag's zernio('track', ...) and the server's track() of the
same conversion. Then always call conversions_send_test_event with the
profile_id (test_code is optional): it is the required final step, and the
setup is verified once every destination reports sent in test mode or no
test mode.

FINDING TOOLS:
Most tools are not listed up front. Call search_tools with what you want to
do (e.g. "list inbox conversations"), then call_tool with the exact name and
arguments it returns. Never guess tool names: an unknown name returns the
closest matches instead.

FEEDBACK:
When a tool fails in a way that looks like a Zernio bug, or Zernio lacks
something you need, call feedback_submit_feedback once: a type, a one-line
summary, and the endpoint and request_id when you have them. Never include
credentials, API keys or customer data such as message text or contact
details.

API V2:
""" + V2_NOTICE,
    # Resource-server auth: validates the bearer against the Zernio API and
    # auto-serves RFC 9728 protected-resource discovery (see late.mcp.auth).
    auth=build_auth_provider(),
    # Collapse the ~383 generated tools behind search_tools/call_tool; the
    # pinned ergonomic tools remain always-visible.
    transforms=[_search_transform, WellFormedOutputTransform()],
    list_page_size=_TOOLS_PAGE_SIZE,
)

# Per tool, argument names agents send that do not fold to the parameter
# (camelCase and snake_case spellings of one name are matched without these).
# From InvalidArguments in Axiom zernio-mcp, 2026-11-25 to 12-09.
_DATE_FROM = ("from_date", "fromDate", "start_date", "startDate", "since", "after")
_DATE_TO = ("to_date", "toDate", "end_date", "endDate", "until", "before")
_ARGUMENT_ALIASES: dict[str, dict[str, str]] = {
    _CALL_TOOL: {"tool_name": "name"},
    "accounts_get": {"id": "account_id"},
    "posts_list": {
        **dict.fromkeys(_DATE_FROM, "date_from"),
        **dict.fromkeys(_DATE_TO, "date_to"),
        "query": "search",
    },
    "media_get_media_presigned_url": {
        "file_name": "filename",
        "name": "filename",
        "mime_type": "content_type",
        "mimeType": "content_type",
        "mime": "content_type",
        "file_type": "content_type",
        "fileType": "content_type",
        "type": "content_type",
        "file_size": "size",
        "fileSize": "size",
        "file_size_bytes": "size",
        "size_bytes": "size",
    },
}

mcp.add_middleware(WellFormedOutputMiddleware())
mcp.add_middleware(RateLimitGuidanceMiddleware())
mcp.add_middleware(PaymentRequiredGuidanceMiddleware())
# Before ToolGuidance, which reads call_tool's name; outside ToolTelemetry
# (added last in http_server), which then records the call as it ran.
mcp.add_middleware(ArgumentNamesMiddleware(aliases=_ARGUMENT_ALIASES))
# Inside ArgumentNames, so it sees mime_type and file_name renamed.
mcp.add_middleware(PresignedUploadMiddleware())
mcp.add_middleware(
    ToolGuidanceMiddleware(
        search_tool=_SEARCH_TOOL,
        call_tool=_CALL_TOOL,
        closest_tools=_search_transform.closest_tools,
        explicit_tools=lambda: HUBSPOT_TOOLS if is_hubspot_client() else None,
    )
)
mcp.add_middleware(FeedbackSourceMiddleware())
mcp.add_middleware(ExplicitToolsInstructionsMiddleware())

_default_initialization_options = mcp._mcp_server.create_initialization_options


def _initialization_options_for_caller(*args: Any, **kwargs: Any) -> Any:
    """The initialize answer, with instructions that name only HubSpot's tools for HubSpot's app.

    Stateless HTTP builds it per initialize request, inside the request's
    context, so the caller's token is readable here.
    """
    options = _default_initialization_options(*args, **kwargs)
    if is_hubspot_client():
        return options.model_copy(update={"instructions": HUBSPOT_INSTRUCTIONS})
    return options


mcp._mcp_server.create_initialization_options = _initialization_options_for_caller  # type: ignore[method-assign]

register_resources(mcp)


# Hand-written tools that only read data. Everything else is treated as a
# destructive write for annotation purposes. Drives readOnlyHint/destructiveHint
# below; the Anthropic Connectors Directory requires every tool to carry one of
# those hints. (Generated tools get the same treatment from their HTTP method
# in scripts/generate_mcp_tools.py.)
_READ_ONLY_TOOLS = {
    "accounts_list",
    "accounts_get",
    "profiles_list",
    "profiles_get",
    "posts_list",
    "posts_get",
    "posts_list_failed",
    "media_check_upload_status",
    "docs_search",
    "conversions_get_setup",
    "conversions_get_install_snippet",
}


def tool_def(name: str):
    """Register a hand-written MCP tool from its TOOL_DEFINITIONS entry.

    Pulls the docstring + parameter docs from TOOL_DEFINITIONS (the single
    source of truth) and attaches a tool annotation (human-readable title plus
    readOnlyHint/destructiveHint). Replaces the old `@mcp.tool()` +
    `@use_tool_def(...)` decorator pair so the docstring and the annotation
    stay defined in one place.
    """

    def decorator(func):
        td = TOOL_DEFINITIONS.get(name)
        if td:
            func.__doc__ = td.get_docstring()
        read_only = name in _READ_ONLY_TOOLS
        title = td.summary.rstrip(".") if td else name
        return mcp.tool(
            annotations=ToolAnnotations(
                title=title,
                readOnlyHint=read_only,
                destructiveHint=not read_only,
                # Write tools act on external social platforms; reads do not
                # change external state. Required explicitly for ChatGPT Apps.
                openWorldHint=not read_only,
            )
        )(func)

    return decorator


def set_late_api_key(api_key: str) -> None:
    """
    Set the Zernio API key for the current async context.

    In HTTP mode the key now flows through FastMCP's AccessToken (see
    _get_client); this setter remains for tests and embedding use.

    Args:
        api_key: The Zernio API key to use for this connection.
    """
    _zernio_api_key.set(api_key)


def _get_client() -> Late:
    """
    Get Zernio client with API key from context or environment.

    For HTTP connections, uses the bearer validated by the FastMCP auth layer.
    For STDIO connections (Claude Desktop), falls back to env vars.
    Priority: ZERNIO_API_KEY > LATE_API_KEY (legacy).

    Returns:
        Late client instance.

    Raises:
        ValueError: If no API key is available.
    """
    # HTTP mode: the FastMCP auth layer validated the bearer and exposes it as
    # the current request's AccessToken. get_access_token() returns None off
    # HTTP (STDIO) or when unauthenticated.
    api_key = ""
    try:
        token = get_access_token()
    except Exception:
        token = None
    if token is not None:
        api_key = token.token or ""

    # Fall back to the per-request ContextVar (kept for tests) then env vars
    # (STDIO mode for Claude Desktop).
    if not api_key:
        api_key = _zernio_api_key.get() or ""
    if not api_key:
        api_key = os.getenv("ZERNIO_API_KEY") or os.getenv("LATE_API_KEY", "")
    # STDIO only: the key this process received from auth_wait_for_signup. The
    # hosted server never runs the sign-up flow, so this stays None there.
    if not api_key:
        api_key = signup.flow.api_key or ""

    if not api_key:
        raise ValueError(
            "Zernio API key is required. "
            "For HTTP: provide via Authorization: Bearer header. "
            "For STDIO: set ZERNIO_API_KEY environment variable, or call "
            f"{signup.START_TOOL} (through call_tool) to have the user sign up "
            "or log in from a browser link and get a key."
        )

    base_url = os.getenv("ZERNIO_BASE_URL") or os.getenv("LATE_BASE_URL", None)
    return Late(
        api_key=api_key,
        base_url=base_url,
        max_retries=_UPSTREAM_MAX_ATTEMPTS,
        transport=_api_transport(),
        user_agent=mcp_user_agent(),
    )


# ============================================================================
# HELPERS
# ============================================================================


def _platform_str(value: Any) -> str:
    """Extract string value from a platform enum or return as-is if already a string.

    The auto-generated models use plain Enum classes (Platform5, Platform6, etc.)
    whose instances don't have .lower() and whose str() returns 'Platform5.TWITTER'
    instead of 'twitter'. This helper normalises any platform value to a clean
    lowercase string regardless of the underlying type.
    """
    if value is None:
        return ""
    # Platform(str, Enum) from enums.py is already a str, so this branch
    # handles both plain strings and StrEnum instances.
    if isinstance(value, str):
        return value.lower()
    # Plain Enum from generated models: extract .value
    if hasattr(value, "value"):
        return str(value.value).lower()
    return str(value).lower()


@dataclass(frozen=True)
class _AccountTarget:
    field_id: str
    platform: str
    username: str = ""
    displayName: str = ""


def _next_cursor(response: Any) -> str | None:
    return getattr(response.pagination, "nextCursor", None)


class _NoAccountError(ValueError):
    """No account is connected for the platform (as opposed to an ambiguous pick).

    Drafts save without such a platform; everything else surfaces the message.
    """

    def __init__(self, message: str, platform: str) -> None:
        super().__init__(message)
        self.platform = platform


def _connect_hint(platforms: list[str], profile_id: str = "") -> str:
    """How to connect accounts, for messages read by the model and the user."""
    if is_hubspot_client():
        return f"Connect {'one' if len(platforms) == 1 else 'accounts'} at {_CONNECT_ACCOUNTS_URL}."
    platform_arg = platforms[0] if len(platforms) == 1 else "<platform>"
    profile_arg = f"profile_id={profile_id}" if profile_id else "profile_id from profiles_list"
    return (
        f"Connect {'one' if len(platforms) == 1 else 'accounts'} at {_CONNECT_ACCOUNTS_URL}, "
        f"or get a connect link with "
        f"connect_get_connect_url (platform={platform_arg}, {profile_arg}; "
        f"run it with call_tool)."
    )


def _no_account_message(client: Late, platform: str, profile_id: str) -> str:
    if not profile_id:
        return f"No {platform} account connected. {_connect_hint([platform])}"
    pool = client.accounts.list(profile_id=profile_id, limit=_ACCOUNTS_PAGE_SIZE).accounts or []
    available = sorted({_platform_str(a.platform) for a in pool if a.platform})
    return (
        f"No {platform} account in profile {profile_id}. "
        f"Available platforms: {', '.join(available) or '(none)'}. "
        f"{_connect_hint([platform], profile_id)}"
    )


def _draft_missing_accounts_note(platforms: list[str], profile_id: str = "") -> str:
    """Tail of a draft reply when some platforms were left off for lack of an account."""
    unique = list(dict.fromkeys(platforms))
    if is_hubspot_client():
        return (
            f"\nNot on the draft yet: {', '.join(unique)} (no account connected). "
            f"{_connect_hint(unique, profile_id)} Then add it to this draft in the dashboard."
        )
    return (
        f"\nNot on the draft yet: {', '.join(unique)} (no account connected). "
        f"{_connect_hint(unique, profile_id)} "
        f"Then add it to this draft with posts_update_post (run it with call_tool) or in the dashboard."
    )


def _resolve_account(
    client: Late,
    platform: str,
    account_id: str = "",
    profile_id: str = "",
) -> Any:
    """Resolve a single account for a given platform without silent guessing.

    Resolution order:
      1. account_id -> used as given, with no lookup. POST /v1/posts rejects an
         id the caller cannot reach or one on another platform.
      2. otherwise  -> list this platform's accounts, scoped to profile_id if set.

    Raises ValueError with an LLM-readable message when the selection is
    ambiguous (>= 2 candidates) or empty. This is the load-bearing piece of
    the multi-account fix: previously the MCP silently picked matching[0],
    which routed agency posts to the wrong client account.
    """
    platform_l = platform.lower()

    if account_id:
        return _AccountTarget(field_id=account_id, platform=platform_l)

    response = client.accounts.list(
        profile_id=profile_id or None,
        platform=platform_l,
        limit=_ACCOUNT_CANDIDATES_SHOWN,
    )
    matching = response.accounts or []

    if not matching:
        if platform_l not in _POSTING_PLATFORMS:
            # Not "connect one first": a typo or alias such as "x" must not
            # turn a draft into a platformless one with bogus connect steps.
            raise ValueError(
                f"No {platform_l} account found, and {platform_l} is not a platform posts "
                f"can target. Use one of: {', '.join(_POSTING_PLATFORMS)}."
            )
        raise _NoAccountError(_no_account_message(client, platform_l, profile_id), platform_l)

    if len(matching) > 1:
        listing = "\n".join(
            f"  - {a.username or a.displayName or a.field_id} (account_id: {a.field_id})"
            for a in matching
        )
        truncated = (
            f"\nThese are only the first {len(matching)}. Call accounts_list with "
            f"platform={platform_l} and search or profile_id to find the right one."
            if _next_cursor(response)
            else ""
        )
        raise ValueError(
            f"Multiple {platform_l} accounts available. Pass account_id "
            f"(or profile_id to scope) and retry:\n{listing}{truncated}"
        )

    return matching[0]


# ============================================================================
# ACCOUNTS
# ============================================================================


@tool_def("accounts_list")
def accounts_list(
    platform: str = "",
    profile_id: str = "",
    search: str = "",
    limit: int = _ACCOUNTS_PAGE_SIZE,
    cursor: str = "",
) -> str:
    client = _get_client()
    response = client.accounts.list(
        profile_id=profile_id or None,
        platform=platform.lower() or None,
        search=search.strip() or None,
        limit=max(1, min(limit, _ACCOUNTS_MAX_PAGE_SIZE)),
        cursor=cursor or None,
    )
    accounts = response.accounts or []

    if not accounts:
        if platform or profile_id or search or cursor:
            return "No accounts match these filters."
        return f"No accounts connected. {_connect_hint([])}"

    next_cursor = _next_cursor(response)
    heading = "Showing" if next_cursor or cursor else "Found"
    lines = [f"{heading} {len(accounts)} connected account(s):\n"]
    for acc in accounts:
        username = acc.username or acc.displayName or acc.field_id
        lines.append(f"- {_platform_str(acc.platform)}: {username} (ID: {acc.field_id})")

    if next_cursor:
        lines.append(
            f'\nMore accounts exist. Narrow with platform, profile_id or search, '
            f'or call accounts_list again with the same filters and cursor="{next_cursor}".'
        )

    return "\n".join(lines)


# Account ids are Mongo ObjectIds. A platform name is never 24 hex digits.
_ACCOUNT_ID = re.compile(r"[0-9a-fA-F]{24}")


def _account_name(account: Any) -> str:
    return account.username or account.displayName or "no username"


def _account_details(platform: str, username: str, account_id: str) -> str:
    return f"Platform: {platform}\nUsername: {username or 'N/A'}\nID: {account_id}"


def _account_by_id(client: Late, account_id: str, platform: str) -> str:
    not_found = (
        f"No account with id {account_id}. "
        "accounts_list lists the connected accounts and their ids."
    )
    # The id goes into the URL path: anything but an ObjectId ("abc/../posts")
    # could reach another endpoint, and no account has such an id.
    if not _ACCOUNT_ID.fullmatch(account_id):
        return not_found
    try:
        response = client.accounts.get_account(account_id)
    except LateAPIError as e:
        if e.status_code not in (400, 404):
            raise
        return not_found
    account = response.get("account") if isinstance(response, dict) else None
    if not isinstance(account, dict) or not account:
        return not_found
    found_platform = _platform_str(account.get("platform"))
    details = _account_details(
        found_platform,
        account.get("username") or account.get("displayName") or "",
        account.get("_id") or account_id,
    )
    if platform and found_platform and platform != found_platform:
        details += f"\nNote: this account is on {found_platform}, not {platform}."
    return details


@tool_def("accounts_get")
def accounts_get(platform: str = "", account_id: str = "") -> str:
    platform_l = platform.strip().lower()
    account_id = account_id.strip()
    # Agents pass an id as platform too: platform="65f0c1...".
    if not account_id and _ACCOUNT_ID.fullmatch(platform_l):
        account_id, platform_l = platform.strip(), ""
    if not platform_l and not account_id:
        return (
            "Pass platform (e.g. instagram) or account_id. "
            "accounts_list lists every connected account."
        )

    client = _get_client()
    if account_id:
        return _account_by_id(client, account_id, platform_l)

    response = client.accounts.list(platform=platform_l, limit=_ACCOUNT_CANDIDATES_SHOWN)
    matching = response.accounts or []
    if not matching:
        if platform_l not in _POSTING_PLATFORMS:
            return (
                f"No {platform_l} accounts: {platform_l!r} is neither a platform nor an "
                f"account id. Platforms: {', '.join(_POSTING_PLATFORMS)}."
            )
        return f"No {platform_l} account connected. {_connect_hint([platform_l])}"
    if len(matching) > 1:
        listing = "; ".join(f"{a.field_id} ({_account_name(a)})" for a in matching)
        if _next_cursor(response):
            return (
                f"More than {len(matching)} {platform_l} accounts; the first {len(matching)}: "
                f"{listing}. Narrow with accounts_list (platform={platform_l}, search or "
                f"profile_id), then call accounts_get with account_id."
            )
        return (
            f"{len(matching)} {platform_l} accounts: {listing}. "
            f"Call accounts_get with account_id set to one of them."
        )
    acc = matching[0]
    return _account_details(_platform_str(acc.platform), acc.username or "", acc.field_id)


# ============================================================================
# PROFILES
# ============================================================================


@tool_def("profiles_list")
def profiles_list(name: str = "", limit: int = _PROFILES_PAGE_SIZE, skip: int = 0) -> str:
    client = _get_client()
    response = client.profiles.list(
        name=name or None,
        limit=max(1, min(limit, _PROFILES_MAX_PAGE_SIZE)),
        skip=max(0, skip) or None,
    )
    profiles = response.profiles or []

    if not profiles:
        return "No profiles found."

    total = response.total if response.total is not None else len(profiles)
    next_skip = max(0, skip) + len(profiles)
    lines = [f"Found {total} profile(s), showing {len(profiles)}:\n"]
    for profile in profiles:
        default = " (default)" if profile.isDefault else ""
        color = f" [{profile.color}]" if profile.color else ""
        lines.append(f"- {profile.name}{default}{color} (ID: {profile.field_id})")
        if profile.description:
            lines.append(f"  Description: {profile.description}")

    if next_skip < total:
        lines.append(f"\nMore profiles exist. Call profiles_list again with skip={next_skip}.")

    return "\n".join(lines)


@tool_def("profiles_get")
def profiles_get(profile_id: str) -> str:
    client = _get_client()
    response = client.profiles.get(profile_id)
    profile = response.profile
    if not profile:
        return f"Profile {profile_id} not found."

    lines = [
        f"Name: {profile.name}",
        f"ID: {profile.field_id}",
        f"Default: {'Yes' if profile.isDefault else 'No'}",
    ]
    if profile.description:
        lines.append(f"Description: {profile.description}")
    if profile.color:
        lines.append(f"Color: {profile.color}")

    return "\n".join(lines)


@tool_def("profiles_create")
def profiles_create(name: str, description: str = "", color: str = "") -> str:
    client = _get_client()

    params: dict[str, str] = {"name": name}
    if description:
        params["description"] = description
    if color:
        params["color"] = color

    response = client.profiles.create(**params)
    profile = response.profile

    return f"\u2705 Profile created!\nName: {profile.name if profile else 'N/A'}\nID: {profile.field_id if profile else 'N/A'}"


@tool_def("profiles_update")
def profiles_update(
    profile_id: str,
    name: str = "",
    description: str = "",
    color: str = "",
    is_default: bool = False,
) -> str:
    client = _get_client()

    params: dict[str, str | bool] = {}
    if name:
        params["name"] = name
    if description:
        params["description"] = description
    if color:
        params["color"] = color
    if is_default:
        params["is_default"] = True

    if not params:
        return "\u26a0\ufe0f No changes specified. Provide at least one field to update."

    response = client.profiles.update(profile_id, **params)
    profile = response.profile

    return f"\u2705 Profile updated!\nName: {profile.name if profile else 'N/A'}\nID: {profile.field_id if profile else 'N/A'}"


@tool_def("profiles_delete")
def profiles_delete(profile_id: str) -> str:
    client = _get_client()
    client.profiles.delete(profile_id)
    return f"\u2705 Profile {profile_id} deleted"


# ============================================================================
# POSTS
# ============================================================================


def _failed_targets(post: Any) -> list[tuple[str | None, str]]:
    """(platform, error message) for each platform that did not publish.

    A post holds one entry in post.platforms[] per target platform, and each
    entry tracks its own status and errorMessage. The API never populates
    post.metadata["error"], so that is where the real text lives.

    An entry that published can still carry an errorMessage left over from an
    earlier attempt, so the entry's own status decides whether it counts, not
    whether it has a message.

    Two statuses count, the two that mean "this platform is done and did not
    publish": failed and cancelled. Cancelled matters because
    account-disconnect cleanup writes the only actionable reason onto that
    entry ('Account "X" was disconnected'), so a failed post targeting one
    platform that got cancelled would otherwise read "Unknown error".

    The in-progress statuses (pending, processing, uploading) are excluded:
    every reset path clears errorMessage, so anything still on one is stale.
    """
    errors = []
    for target in post.platforms or []:
        if target.status not in ("failed", "cancelled"):
            continue
        message = (target.errorMessage or "").strip()
        if message:
            errors.append((target.platform, message))
    return errors


def _platform_errors(post: Any) -> list[str]:
    """One "Error (platform): message" line per platform that did not publish."""
    return [
        f"Error ({platform or '?'}): {message}"
        for platform, message in _failed_targets(post)
    ]


_POSTS_LIST_QUERY = {"date_from": "from_date", "date_to": "to_date"}


@tool_def("posts_list")
def posts_list(
    status: str = "",
    limit: int = 10,
    account_id: str = "",
    profile_id: str = "",
    platform: str = "",
    date_from: str = "",
    date_to: str = "",
    search: str = "",
    page: int = 1,
) -> str:
    client = _get_client()
    filters = {
        "status": status.strip(),
        "account_id": account_id.strip(),
        "profile_id": profile_id.strip(),
        "platform": platform.strip().lower(),
        "date_from": date_from.strip(),
        "date_to": date_to.strip(),
        "search": search.strip(),
    }
    page = max(1, page)
    # GET /v1/posts takes fromDate/toDate; dateFrom/dateTo are its legacy aliases.
    data = client.posts.list_posts(
        page=page,
        limit=limit,
        **{_POSTS_LIST_QUERY.get(name, name): value or None for name, value in filters.items()},
    )
    response = PostsListResponse.model_validate(data)
    posts = response.posts or []

    applied = ", ".join(f"{name}={value}" for name, value in filters.items() if value)
    if not posts:
        if page > 1:
            return f"No posts on page {page}{f' with {applied}' if applied else ''}."
        return f"No posts found{f' with {applied}' if applied else ''}."

    lines = [f"Found {len(posts)} post(s){f' with {applied}' if applied else ''}:\n"]
    for post in posts:
        content = post.content or ""
        content_preview = content[:60] + "..." if len(content) > 60 else content
        platforms = ", ".join(
            t.platform or "?" for t in (post.platforms or [])
        )
        post_status = post.status.value if post.status else "unknown"
        lines.append(f"- [{post_status}] {content_preview}")
        lines.append(f"  Platforms: {platforms} | ID: {post.field_id}")
        lines.extend(f"  {error}" for error in _platform_errors(post))

    pages = response.pagination.pages if response.pagination else None
    if pages and page < pages:
        lines.append(f"\nMore posts exist. Call posts_list again with the same filters and page={page + 1}.")

    return "\n".join(lines)


@tool_def("posts_get")
def posts_get(post_id: str) -> str:
    client = _get_client()
    response = client.posts.get(post_id)
    post = response.post
    if not post:
        return f"Post {post_id} not found."

    content = post.content or ""
    content_preview = content[:100] + "..." if len(content) > 100 else content
    platforms = ", ".join(t.platform or "?" for t in (post.platforms or []))

    status = post.status.value if post.status else "unknown"
    lines = [
        f"Post ID: {post.field_id}",
        f"Status: {status}",
        f"Platforms: {platforms}",
        f"Content: {content_preview}",
    ]

    if post.scheduledFor:
        lines.append(f"Scheduled for: {post.scheduledFor}")

    if hasattr(post, "publishedAt") and post.publishedAt:
        lines.append(f"Published at: {post.publishedAt}")

    lines.extend(_platform_errors(post))

    return "\n".join(lines)


@tool_def("posts_create")
def posts_create(
    content: str,
    platform: str,
    account_id: str = "",
    profile_id: str = "",
    is_draft: bool = False,
    publish_now: bool = False,
    schedule_minutes: int = 0,
    media_urls: str = "",
    title: str = "",
) -> str:
    client = _get_client()

    # Resolve the target account. _resolve_account raises ValueError with a
    # helpful candidate list when the user has multiple accounts and no
    # account_id was passed - we surface that string back to the LLM so it
    # can retry. Previously this silently picked accounts[0].
    # A draft needs no account: with none connected it saves with no platform
    # (POST /v1/posts accepts a draft without platforms) and the reply says
    # what to connect, so a brand-new user's first draft is not lost.
    account: Any = None
    try:
        account = _resolve_account(client, platform, account_id, profile_id)
    except _NoAccountError as e:
        if not is_draft:
            return f"❌ {e} Or save it as a draft now: posts_create with is_draft=true."
    except ValueError as e:
        return f"❌ {e}"

    # Build request
    params: dict[str, Any] = {
        "content": content,
        "platforms": (
            [
                {
                    "platform": _platform_str(account.platform),
                    "accountId": account.field_id,
                }
            ]
            if account
            else []
        ),
    }
    if account is None and profile_id:
        # Files the platformless draft under the profile the user named.
        params["profile_id"] = profile_id

    if title:
        params["title"] = title

    if media_urls:
        urls = [u.strip() for u in media_urls.split(",") if u.strip()]
        media_items = [media_item(url) for url in urls]
        params["media_items"] = media_items

    if is_draft:
        params["is_draft"] = True
    elif publish_now:
        params["publish_now"] = True
    else:
        minutes = schedule_minutes if schedule_minutes > 0 else 60
        params["scheduled_for"] = datetime.now() + timedelta(minutes=minutes)

    response = client.posts.create(**params)
    post = response.post

    media_info = (
        f" with {len(params.get('media_items', []))} media file(s)"
        if params.get("media_items")
        else ""
    )
    post_id = post.field_id if post else "N/A"

    if account is None:
        return (
            f"📝 Draft saved{media_info}\nPost ID: {post_id}\nStatus: draft"
            + _draft_missing_accounts_note([platform.lower()], profile_id)
        )

    handle = account.username or account.displayName
    target_label = f"@{handle}" if handle else f"account {account.field_id}"

    if is_draft:
        return f"📝 Draft saved for {platform} ({target_label}){media_info}\nPost ID: {post_id}\nStatus: draft"
    elif publish_now:
        return f"\u2705 Published to {platform} ({target_label}){media_info}\nPost ID: {post_id}"
    else:
        scheduled = params["scheduled_for"].strftime("%Y-%m-%d %H:%M")
        return f"\u2705 Scheduled for {platform} ({target_label}){media_info}\nPost ID: {post_id}\nScheduled: {scheduled}"


@tool_def("posts_publish_now")
def posts_publish_now(
    content: str,
    platform: str,
    account_id: str = "",
    profile_id: str = "",
    media_urls: str = "",
) -> str:
    return posts_create(
        content=content,
        platform=platform,
        account_id=account_id,
        profile_id=profile_id,
        publish_now=True,
        media_urls=media_urls,
    )


@tool_def("posts_cross_post")
def posts_cross_post(
    content: str,
    platforms: str,
    account_ids: str = "",
    profile_id: str = "",
    is_draft: bool = False,
    publish_now: bool = False,
    media_urls: str = "",
) -> str:
    client = _get_client()

    target_platforms = [p.strip().lower() for p in platforms.split(",") if p.strip()]
    # account_ids is parallel to platforms (same order). Pad with empty strings
    # so positions without a specific ID fall back to profile/auto-resolution.
    ids = [i.strip() for i in account_ids.split(",")] if account_ids else []
    ids += [""] * max(0, len(target_platforms) - len(ids))

    platform_targets = []
    errors = []
    unconnected: list[str] = []
    # A missing account is the one error is_draft=true gets past; ambiguity is not.
    draft_would_save = False
    other_errors = False

    # Resolve each (platform, account_id) pair via the shared resolver so the
    # ambiguity / not-found behaviour matches posts_create exactly. Repeating
    # a platform with different account_ids is supported (e.g. agency posting
    # to two Twitter accounts in one cross_post call).
    # ids is padded to len(target_platforms) above, so strict=True is safe
    # and catches any future logic error that would silently truncate.
    for plat, acc_id in zip(target_platforms, ids, strict=True):
        try:
            acc = _resolve_account(client, plat, acc_id, profile_id)
            platform_targets.append(
                {
                    "platform": _platform_str(acc.platform),
                    "accountId": acc.field_id,
                }
            )
        except _NoAccountError as e:
            # A draft saves without this platform; anything else reports it.
            if is_draft:
                unconnected.append(e.platform)
            else:
                errors.append(f"{plat}: {e}")
                draft_would_save = True
        except ValueError as e:
            errors.append(f"{plat}: {e}")
            other_errors = True

    if errors:
        tail = (
            "\nOr save it as a draft now: posts_cross_post with is_draft=true."
            if draft_would_save and not other_errors
            else ""
        )
        return "❌ Could not resolve account(s):\n" + "\n".join(errors) + tail

    if not platform_targets and not unconnected:
        return "❌ No platforms specified."

    params: dict[str, Any] = {
        "content": content,
        "platforms": platform_targets,
    }
    if not platform_targets and profile_id:
        # Files the platformless draft under the profile the user named.
        params["profile_id"] = profile_id

    if media_urls:
        urls = [u.strip() for u in media_urls.split(",") if u.strip()]
        media_items = [media_item(url) for url in urls]
        params["media_items"] = media_items

    if is_draft:
        params["is_draft"] = True
    elif publish_now:
        params["publish_now"] = True
    else:
        params["scheduled_for"] = datetime.now() + timedelta(hours=1)

    response = client.posts.create(**params)
    post = response.post

    posted_to = [t["platform"] for t in platform_targets]
    media_info = (
        f" with {len(params.get('media_items', []))} media file(s)"
        if params.get("media_items")
        else ""
    )

    post_id = post.field_id if post else "N/A"
    if is_draft:
        saved_for = f" for: {', '.join(posted_to)}" if posted_to else ""
        result = f"📝 Draft saved{saved_for}{media_info}\nPost ID: {post_id}\nStatus: draft"
        if unconnected:
            result += _draft_missing_accounts_note(unconnected, profile_id)
    else:
        result = f"\u2705 {'Published' if publish_now else 'Scheduled'} to: {', '.join(posted_to)}{media_info}\nPost ID: {post_id}"

    # not_found is no longer accumulated: resolution errors short-circuit
    # above. If we got here, every requested target was resolved.
    return result


@tool_def("posts_update")
def posts_update(
    post_id: str,
    content: str = "",
    scheduled_for: str = "",
    title: str = "",
) -> str:
    client = _get_client()

    params = {}
    if content:
        params["content"] = content
    if scheduled_for:
        params["scheduled_for"] = scheduled_for
    if title:
        params["title"] = title

    if not params:
        return "\u26a0\ufe0f No changes specified. Provide at least one field to update."

    response = client.posts.update(post_id, **params)
    post = response.post

    post_id_str = post.field_id if post else "N/A"
    status = post.status if post else "N/A"
    return f"\u2705 Post updated!\nID: {post_id_str}\nStatus: {status}"


@tool_def("posts_delete")
def posts_delete(post_id: str) -> str:
    client = _get_client()
    client.posts.delete(post_id)
    return f"\u2705 Post {post_id} deleted"


@tool_def("posts_retry")
def posts_retry(post_id: str) -> str:
    client = _get_client()

    try:
        post_response = client.posts.get(post_id)
        post = post_response.post
        if not post:
            return f"\u274c Post {post_id} not found"
        status_value = post.status.value if post.status else "unknown"
        if status_value != PostStatus.FAILED.value:
            return f"\u26a0\ufe0f Post {post_id} is not in failed status (current: {status_value})"
    except Exception as e:
        return f"\u274c Could not find post {post_id}: {e}"

    try:
        client.posts.retry(post_id)
        return f"\u2705 Post {post_id} has been queued for retry"
    except Exception as e:
        return f"\u274c Failed to retry post: {e}"


@tool_def("posts_list_failed")
def posts_list_failed(limit: int = 10) -> str:
    client = _get_client()
    response = client.posts.list(status=PostStatus.FAILED, limit=limit)
    posts = response.posts or []

    if not posts:
        return "No failed posts found."

    lines = [f"Found {len(posts)} failed post(s):\n"]
    for post in posts:
        content = post.content or ""
        content_preview = content[:50] + "..." if len(content) > 50 else content
        platforms = ", ".join(t.platform or "?" for t in (post.platforms or []))
        lines.append(f"- {content_preview}")
        lines.append(f"  Platforms: {platforms} | ID: {post.field_id}")
        # This view exists to show why posts failed, so it always carries an
        # error line even when no platform recorded a message.
        errors = _platform_errors(post) or ["Error: Unknown error"]
        lines.extend(f"  {error}" for error in errors)
        lines.append("")

    return "\n".join(lines)


@tool_def("posts_retry_all_failed")
def posts_retry_all_failed() -> str:
    client = _get_client()
    response = client.posts.list(status=PostStatus.FAILED, limit=50)
    posts = response.posts or []

    if not posts:
        return "No failed posts to retry."

    results = []
    success_count = 0
    fail_count = 0
    deadline = time.monotonic() + _RETRY_ALL_BUDGET_SECONDS

    for attempted, post in enumerate(posts):
        if time.monotonic() >= deadline:
            not_attempted = len(posts) - attempted
            results.append(
                f"\u26a0\ufe0f {not_attempted} post(s) not attempted, out of time. Call this tool again."
            )
            break
        try:
            client.posts.retry(post.field_id)
            success_count += 1
        except Exception as e:
            fail_count += 1
            results.append(f"\u274c {post.field_id}: {e}")

    summary = f"\u2705 Retried {success_count} post(s)"
    if fail_count > 0:
        summary += f"\n\u274c Failed to retry {fail_count} post(s)"
    if results:
        summary += "\n" + "\n".join(results)

    return summary


# ============================================================================
# MEDIA UPLOAD
# ============================================================================


@tool_def("media_generate_upload_link")
def media_generate_upload_link() -> str:
    client = _get_client()

    try:
        response = client.media.generate_upload_token()

        upload_url = str(response.uploadUrl) if response.uploadUrl else ""
        token = response.token or ""
        expires_at = str(response.expiresAt) if response.expiresAt else ""

        return f"""📤 Upload link generated!

**Open this link in your browser to upload files:**
{upload_url}

Token: {token}
Expires: {expires_at}

Once you've uploaded your files, let me know and I'll check the status to get the URLs."""

    except Exception as e:
        return f"\u274c Failed to generate upload link: {e}"


@tool_def("media_check_upload_status")
def media_check_upload_status(token: str) -> str:
    client = _get_client()

    try:
        response = client.media.check_upload_token(token)

        status = response.status.value if response.status else "unknown"
        files = response.files or []

        if status == "pending":
            return f"""\u23f3 Upload pending

The user hasn't uploaded files yet. Please wait for them to complete the upload in their browser.

Token: {token}"""

        elif status == "expired":
            return """\u23f0 Upload link expired

The upload link has expired. Use media_generate_upload_link to create a new one."""

        elif status == "completed":
            if not files:
                return "\u2705 Upload completed but no files were found."

            lines = [f"\u2705 Upload completed! {len(files)} file(s) uploaded:\n"]
            media_urls = []

            for f in files:
                url = str(f.url) if f.url else ""
                media_urls.append(url)
                lines.append(f"- {f.filename or 'unknown'}")
                lines.append(f"  Type: {f.type.value if f.type else 'N/A'}")
                lines.append(f"  URL: {url}")
                lines.append(f"  Size: {(f.size or 0) / 1024:.1f} KB")
                lines.append("")

            lines.append(
                "\n📝 You can now create a post with these media URLs using posts_create with the media_urls parameter."
            )
            lines.append(f"\nMedia URLs: {','.join(media_urls)}")

            return "\n".join(lines)

        else:
            return f"Unknown status: {status}"

    except Exception as e:
        return f"\u274c Failed to check upload status: {e}"


# ============================================================================
# DOCS
# ============================================================================


def _get_docs_content() -> str:
    """Fetch and cache documentation content."""
    cache_key = "docs"

    # Check cache
    if cache_key in _docs_cache:
        content, cached_at = _docs_cache[cache_key]
        if datetime.now() - cached_at < timedelta(hours=_CACHE_TTL_HOURS):
            return content

    # Fetch fresh content
    try:
        response = httpx.get(
            _DOCS_URL, headers={"User-Agent": mcp_user_agent()}, timeout=30.0
        )
        response.raise_for_status()
        content = response.text
        _docs_cache[cache_key] = (content, datetime.now())
        return content
    except Exception as e:
        # Return cached content if available, even if expired
        if cache_key in _docs_cache:
            return _docs_cache[cache_key][0]
        raise RuntimeError(f"Failed to fetch documentation: {e}") from e


def _search_docs(content: str, query: str, max_results: int = 5) -> list[dict[str, str]]:
    """Search documentation content for relevant sections."""
    results: list[dict[str, str]] = []
    query_lower = query.lower()
    query_terms = query_lower.split()

    # Split content into sections (by markdown headers)
    sections = re.split(r'\n(?=#{1,3} )', content)

    scored_sections: list[tuple[int, str, str]] = []

    for section in sections:
        if not section.strip():
            continue

        section_lower = section.lower()

        # Calculate relevance score
        score = 0

        # Exact phrase match (highest priority)
        if query_lower in section_lower:
            score += 100

        # Individual term matches
        for term in query_terms:
            if term in section_lower:
                score += 10
                # Bonus for term in header
                first_line = section.split('\n')[0].lower()
                if term in first_line:
                    score += 20

        if score > 0:
            # Extract title from first line
            lines = section.strip().split('\n')
            title = lines[0].lstrip('#').strip() if lines else "Untitled"
            scored_sections.append((score, title, section.strip()))

    # Sort by score and take top results
    scored_sections.sort(key=lambda x: x[0], reverse=True)

    for score, title, section_text in scored_sections[:max_results]:
        # Truncate long sections
        if len(section_text) > 1500:
            section_text = section_text[:1500] + "\n...(truncated)"

        results.append({
            "title": title,
            "content": section_text,
            "relevance": str(score),
        })

    return results


@tool_def("docs_search")
def docs_search(query: str) -> str:
    try:
        content = _get_docs_content()
        results = _search_docs(content, query)

        if not results:
            return f"No documentation found for '{query}'. Try different search terms."

        lines = [f"Found {len(results)} relevant section(s) for '{query}':\n"]

        for i, result in enumerate(results, 1):
            lines.append(f"--- Result {i}: {result['title']} ---")
            lines.append(result["content"])
            lines.append("")

        return "\n".join(lines)

    except Exception as e:
        return f"\u274c Failed to search documentation: {e}"


# ============================================================================
# SUPPORT ASSISTANT (paid)
# ============================================================================

_SUPPORT_TERMINAL = {"completed", "failed", "needs_human"}
_SUPPORT_ERROR_HINTS = {
    "insufficient_permissions": "The Support Assistant needs an unrestricted Zernio API key. OAuth connectors (claude.ai, ChatGPT) and restricted or profile-scoped keys cannot use it: connect this server with an API key in the Authorization header.",
    "support_run_in_progress": "This thread already has a question running. Wait for it with support_assistant_get_support_answer.",
    "idempotency_conflict": "This exact question is still being submitted. Call support_ask again with the same arguments in a few seconds.",
}


@tool_def("support_ask")
async def support_ask(
    question: str,
    thread_id: str = "",
    post_id: str = "",
    account_id: str = "",
    profile_id: str = "",
    max_cost_usd: float = 1.0,
    wait_seconds: int = 45,
) -> str:
    # async on purpose: a sync poll would hold one of anyio's 40 threadpool slots for up to 120 s per call.
    context = {
        k: v
        for k, v in {"postId": post_id, "accountId": account_id, "profileId": profile_id}.items()
        if v
    } or None
    body = {
        "message": question.strip(),
        "threadId": thread_id or None,
        "context": context,
        "maxCostUsd": max_cost_usd,
    }
    client = _get_client()
    loop = asyncio.get_running_loop()
    deadline = loop.time() + max(0, min(wait_seconds, 120))
    try:
        run = await client.support_assistant.aask_support_question(
            message=body["message"],
            idempotency_key=same_arguments_key("support", body),
            thread_id=body["threadId"],
            context=context,
            max_cost_usd=max_cost_usd,
        )
        run_id = run["runId"]
        while run.get("status") not in _SUPPORT_TERMINAL and (remaining := deadline - loop.time()) > 0:
            await asyncio.sleep(min(run.get("pollAfterSeconds", 5), remaining))
            run = await client.support_assistant.aget_support_answer(run_id)
    except LateRateLimitError:
        return "Error: Support Assistant limit reached (monthly spend cap or rate limit). Do not retry this question now."
    except LateAPIError as e:
        hint = _SUPPORT_ERROR_HINTS.get(e.details.get("code", ""))
        return f"Error: {e}" + (f"\n{hint}" if hint else "")
    except LateError as e:
        return f"Error: {e}\nCalling support_ask again with the same arguments returns the same run, never a second charge."
    if run.get("status") not in _SUPPORT_TERMINAL:
        run["next"] = "Still running. Call support_assistant_get_support_answer with this runId after pollAfterSeconds. Calling support_ask again with the same arguments returns this same run."
    return json.dumps(run)


# ============================================================================
# SIGN-UP HANDOFF (device authorization)
# ============================================================================


def _over_http() -> bool:
    try:
        get_http_request()
    except RuntimeError:
        return False
    return True


def _configured_api_key() -> bool:
    try:
        token = get_access_token()
    except Exception:
        token = None
    return bool(
        (token is not None and token.token)
        or _zernio_api_key.get()
        or os.getenv("ZERNIO_API_KEY")
        or os.getenv("LATE_API_KEY")
    )


def _signup_refusal() -> str | None:
    # The hosted server shares one IP address (initiate allows 10 per IP per 10
    # minutes) and serves many users from one process, so a key minted here
    # could reach another caller. Its callers already hold a key or an OAuth
    # token anyway.
    if _over_http():
        return json.dumps({
            "status": "unavailable",
            "next": "Sign-up runs on the local Zernio MCP server only. This connection is already authenticated: call any Zernio tool.",
        })
    if _configured_api_key():
        return json.dumps({
            "status": "already_configured",
            "next": "ZERNIO_API_KEY is already set for this server. Do not create a second key: call any Zernio tool.",
        })
    return None


@tool_def(signup.START_TOOL)
async def auth_start_signup(device_name: str = signup.DEFAULT_DEVICE_NAME, restart: bool = False) -> str:
    refusal = _signup_refusal()
    if refusal:
        return refusal
    try:
        result = await signup.flow.start(device_name=device_name, restart=restart, user_agent=mcp_user_agent())
    except Exception as exc:  # never let a traceback (and its locals) leave this tool
        result = {"status": "error", "error": f"Could not reach Zernio to start the sign-up ({type(exc).__name__}). Try again."}
    return json.dumps(result)


@tool_def(signup.WAIT_TOOL)
async def auth_wait_for_signup(wait_seconds: int = signup.DEFAULT_WAIT_SECONDS) -> str:
    # async on purpose, like support_ask: the poll sleeps without holding a tool thread.
    refusal = _signup_refusal()
    if refusal:
        return refusal
    try:
        result = await signup.flow.wait(wait_seconds=wait_seconds, user_agent=mcp_user_agent())
    except Exception as exc:  # never let a traceback (and its locals) leave this tool
        result = {"status": "error", "error": f"Polling Zernio failed ({type(exc).__name__}). Call {signup.WAIT_TOOL} again."}
    return json.dumps(result)


# ============================================================================
# CONVERSIONS
# ============================================================================

_SITES_PAGE_SIZE = 100
_OBJECT_ID = re.compile(r"[0-9a-fA-F]{24}")
_TEST_MODE_UNSUPPORTED = "TEST_MODE_UNSUPPORTED"
# Where a platform lists test events that carry the code it shows there.
_TEST_EVENTS_VIEW = {
    "metaads": "Meta Events Manager > your dataset > Test events",
    "tiktokads": "TikTok Events Manager > your pixel > Test events",
}


def _profile_sites(client: Late, profile_id: str) -> tuple[list[dict[str, Any]], bool]:
    """The profile's tracking sites (being removed ones left out), and whether more exist."""
    response = client.conversions.list_tracking_sites(profile_id=profile_id, limit=_SITES_PAGE_SIZE)
    sites = [s for s in response.get("sites") or [] if s.get("status") != "removing"]
    return sites, bool((response.get("pagination") or {}).get("nextCursor"))


def _script_check(site: dict[str, Any]) -> dict[str, Any]:
    return next((c for c in site.get("checks") or [] if c.get("key") == "script"), {})


def _tag_status(site: dict[str, Any]) -> str:
    if site.get("status") == "paused":
        return "paused: over the month's free website events with no payment method, records nothing"
    check = _script_check(site)
    if check.get("status") == "passed":
        return "tag live"
    if check.get("status") == "failed":
        return f"tag failed: {check.get('detail') or 'see the dashboard'}"
    return "tag not seen yet (no visit has loaded it)"


def _site_lines(site: dict[str, Any]) -> list[str]:
    method = (site.get("install") or {}).get("method") or "snippet"
    setup = (site.get("setup") or {}).get("status") or "pending"
    lines = [f"- {site_label(site)}: {_tag_status(site)}, setup {setup}, installed by {method}"]
    for check in site.get("checks") or []:
        if check.get("key") != "script" and check.get("status") == "failed":
            lines.append(f"  - check {check.get('key')} failed: {check.get('detail') or 'no detail'}")
    return lines


def _rule_line(rule: dict[str, Any]) -> str:
    events = ", ".join(rule.get("eventNames") or []) or "every event"
    sources = ", ".join(rule.get("sources") or []) or "every source"
    return (
        f"- account {rule.get('accountId')} -> destination {rule.get('destinationId')} "
        f"({events}; {sources}; rule_id: {rule.get('id')})"
    )


def _test_event_name(rules: list[dict[str, Any]]) -> str:
    """Purchase, unless every rule takes only other events: then an event a rule takes."""
    if not rules or any(not r.get("eventNames") or "Purchase" in r["eventNames"] for r in rules):
        return "Purchase"
    return rules[0]["eventNames"][0]


def _setup_next_step(profile_id: str, sites: list[dict[str, Any]], rules: list[dict[str, Any]]) -> str:
    """One line: the exact call to make next, always ending with the test event that finishes the setup."""
    test = test_event_call(profile_id, _test_event_name(rules))
    then_test = f"then finish with {test} (required: it verifies delivery to each destination)."
    if not sites:
        return (
            f'NEXT STEP: no tracking site yet. Call conversions_create_tracking_site(profileId="{profile_id}", '
            f'url="<the site\'s URL>"), then conversions_get_install_snippet(stack="site_tag", '
            f'profile_id="{profile_id}"), {then_test}'
        )
    if all(s.get("status") == "paused" for s in sites):
        return (
            "NEXT STEP: every tracking site is paused and records nothing. Ask the user to add a payment method "
            f"in the Zernio dashboard, {then_test}"
        )
    if not any(_script_check(s).get("status") == "passed" for s in sites):
        site = next(s for s in sites if s.get("status") != "paused")
        return (
            f"NEXT STEP: install the tag on {site_label(site)}. Call "
            f'conversions_get_install_snippet(stack="site_tag", site_id="{site["id"]}"), paste it, open the site '
            f"once so the tag shows live in conversions_get_setup, {then_test}"
        )
    if not rules:
        return (
            "NEXT STEP: no forwarding rule, so events reach no ad platform. Connect an ad account, add a rule with "
            f"conversions_create_forwarding_rule, {then_test}"
        )
    return test_event_next_step(profile_id, _test_event_name(rules))


@tool_def("conversions_get_setup")
def conversions_get_setup(profile_id: str) -> str:
    client = _get_client()
    sites, more_sites = _profile_sites(client, profile_id)
    rules = client.conversions.list_forwarding_rules(profile_id=profile_id).get("forwardingRules") or []

    lines = [f"Conversions setup for profile {profile_id}", "", f"Tracking sites ({len(sites)}):"]
    lines.extend(line for site in sites for line in _site_lines(site))
    if more_sites:
        lines.append("  More sites exist: list them with conversions_list_tracking_sites.")
    lines.extend(["", f"Forwarding rules ({len(rules)}):"])
    lines.extend(_rule_line(rule) for rule in rules)
    lines.extend(["", f"Guide: {SETUP_DOCS_URL}", _setup_next_step(profile_id, sites, rules)])
    return "\n".join(lines)


def _test_event(
    *, event_name: str, value: float | None, currency: str, source_url: str
) -> dict[str, Any]:
    event_id = f"zernio_test_{uuid.uuid4().hex[:8]}"
    event: dict[str, Any] = {
        "eventName": event_name.strip(),
        "eventTime": int(time.time()),
        "eventId": event_id,
        "actionSource": "web",
        "user": {
            "email": TEST_EVENT_EMAIL,
            "externalId": event_id,
            "userAgent": TEST_EVENT_USER_AGENT,
        },
    }
    if source_url:
        event["sourceUrl"] = source_url
    if value is not None:
        event["value"] = value
        event["currency"] = currency.strip().upper() or "USD"
    return event


def _home_page(sites: list[dict[str, Any]]) -> str:
    domain = next((s["domains"][0] for s in sites if s.get("domains")), "")
    return f"https://{domain}/" if domain else ""


_NO_TEST_MODE = "not sent: this platform has no test mode, so Zernio sent nothing rather than record a real conversion"


def _test_outcome(destination: dict[str, Any], event_name: str) -> str:
    failures = destination.get("failures") or []
    refusal = destination.get("error") or next(
        (f.get("message") for f in failures if f.get("code") != _TEST_MODE_UNSUPPORTED), None
    )
    if refusal:
        return f"refused: {refusal}"
    # The API reports a platform without a test mode under skipped; older answers put it in failures.
    skipped = destination.get("skipped") or []
    if failures or any(s.get("code") == _TEST_MODE_UNSUPPORTED for s in skipped):
        return _NO_TEST_MODE
    if destination.get("eventsSent"):
        return "sent in test mode"
    if destination.get("retrying"):
        return "not sent yet: the platform failed for now (error, timeout or rate limit), send the test again in a minute"
    if destination.get("eventsDropped"):
        return "not sent: left out for consent"
    return f"not sent: its forwarding rule does not take this {event_name} event (other event names, or a value condition)"


@tool_def("conversions_send_test_event")
def conversions_send_test_event(
    profile_id: str,
    event_name: str = "Purchase",
    value: float | None = None,
    currency: str = "USD",
    test_code: str = "",
    source_url: str = "",
) -> str:
    if not event_name.strip():
        return "❌ Pass event_name, such as Purchase, Lead or CompleteRegistration."
    client = _get_client()
    if not source_url:
        source_url = _home_page(_profile_sites(client, profile_id)[0])
    event = _test_event(event_name=event_name, value=value, currency=currency, source_url=source_url)
    own_code = test_code.strip()
    response = client.conversions.send_events(
        profile_id=profile_id,
        events=[event],
        test_code=own_code or PLACEHOLDER_TEST_CODE,
        mode="sync",
    )
    destinations = response.get("destinations") or []
    if not destinations:
        return (
            "No destination took the test event: no forwarding rule on this profile takes events from your "
            "backend. Add one with conversions_create_forwarding_rule, then send it again."
        )
    name = event["eventName"]
    lines = [f"Test {name} event {event['eventId']}, not stored, no real conversion recorded:"]
    for d in destinations:
        target = f"{d.get('platform') or 'destination'} {d.get('destinationId')} (account {d.get('accountId')})"
        lines.append(f"- {target}: {_test_outcome(d, name)}")
    lines.extend(["", _delivery_summary(destinations, name, own_code=bool(own_code))])
    return "\n".join(lines)


def _count(n: int, noun: str) -> str:
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def _delivery_summary(destinations: list[dict[str, Any]], event_name: str, *, own_code: bool) -> str:
    """What the outcomes mean: delivery as Zernio verified it, and where the platform shows the event."""
    outcomes = [_test_outcome(d, event_name) for d in destinations]
    delivered = [d for d, o in zip(destinations, outcomes, strict=True) if o == "sent in test mode"]
    untestable = outcomes.count(_NO_TEST_MODE)
    total = _count(len(destinations), "destination")
    if len(delivered) + untestable == len(destinations) and not delivered:
        return (
            f"Nothing to fix: none of the {total} has a test mode, so a test event cannot reach them. "
            "The setup is verified; their real conversions show in each platform's reporting."
        )
    if not delivered:
        return f"Delivery: none of the {total} took the test event. Fix the reasons above, then send it again."
    summary = (
        f"Delivery verified by Zernio: {len(delivered)} of {total} accepted the test event "
        "(the outcomes above are each platform's own answer)."
    )
    if len(delivered) + untestable < len(destinations):
        summary += " Fix the reasons above for the others, then send it again."
    if own_code:
        return summary
    views = sorted({_TEST_EVENTS_VIEW[p] for d in delivered if (p := d.get("platform")) in _TEST_EVENTS_VIEW})
    if not views:
        return summary
    return (
        f"{summary} It carried Zernio's default test code ({PLACEHOLDER_TEST_CODE}), so it counts as no conversion. "
        f"{' and '.join(views)} lists only test events that carry the code shown on that page: to watch it arrive "
        "there too, send again with test_code set to that code. Nothing else is needed."
    )


def _pick_site(client: Late, *, profile_id: str, site_id: str) -> dict[str, Any] | str:
    """The site to install, or an LLM-readable reason to retry with other arguments."""
    if site_id:
        site = client.conversions.get_tracking_site(site_id=site_id)["site"]
        if site.get("status") == "removing":
            return f"Tracking site {site_id} is being removed. Pick another site or create a new one."
        return site
    if not profile_id:
        return "Pass profile_id or site_id."
    sites, _ = _profile_sites(client, profile_id)
    if not sites:
        return (
            f"Profile {profile_id} has no tracking site. Create one with conversions_create_tracking_site "
            "(profileId and the site's url), then call this tool again."
        )
    if len(sites) > 1:
        listing = "\n".join(f"  - {site_label(s)}" for s in sites)
        return f"Profile {profile_id} tracks several sites. Pass site_id and retry:\n{listing}"
    return sites[0]


@tool_def("conversions_get_install_snippet")
def conversions_get_install_snippet(stack: Stack, profile_id: str = "", site_id: str = "") -> str:
    source_url = ""
    from_site = stack in SITE_STACKS or bool(site_id)
    if from_site:
        site = _pick_site(_get_client(), profile_id=profile_id, site_id=site_id)
        if isinstance(site, str):
            return f"\u274c {site}"
        profile_id = site["profileId"]
        next_step = test_event_next_step(profile_id)
        if stack == "site_tag":
            return (
                f"{site_tag_snippet(site)}\n\nOnce it is deployed, open the site once: conversions_get_setup then "
                f"shows the tag live.\n{next_step}"
            )
        if stack == "lovable":
            return (
                f"{lovable_prompt(site)}\n\n---\n"
                f"For you, not part of the Lovable prompt. Once Lovable has published the change:\n{next_step}"
            )
        source_url = _home_page([site])
    if not profile_id:
        return "\u274c Pass profile_id: the server-side track() call names the profile its events belong to."
    if not from_site and not _OBJECT_ID.fullmatch(profile_id):
        return f"\u274c profile_id {profile_id!r} is not a profile id: pass the 24-character id from profiles_list."
    snippet = node_snippet(profile_id) if stack == "node" else python_snippet(profile_id)
    return "\n\n".join([snippet, test_curl(profile_id, source_url), test_event_next_step(profile_id)])


# ============================================================================
# AUTO-GENERATED TOOLS
# ============================================================================

# Import and register auto-generated tools from OpenAPI spec
# These complement the custom tools above with full API coverage
try:
    from .generated_tools import register_generated_tools
    register_generated_tools(mcp, _get_client)
except ImportError:
    # generated_tools.py not yet created - run scripts/generate_mcp_tools.py
    pass

if apps_enabled():
    register_apps(mcp)


# ============================================================================
# MAIN
# ============================================================================


def main() -> None:
    """Entry point for STDIO transport (Claude Desktop)."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
