"""tools/list shows only the tools the calling token can use, on every surface.

A connector token reaches only the resource groups its scope grants; the API
answers every other tool with 403 insufficient_permissions. ChatGPT links made
with a publishing-only scope kept picking inbox and ads tools that could never
work (550 ChatGPT users got 403s in 14 days, 2026-12-09). API keys carry no
scope and keep every tool.
"""

from __future__ import annotations

import copy
import json
import re

import httpx
import pytest
import respx
from fastmcp import Client
from fastmcp.server.auth import AccessToken

from late.mcp import token_access
from late.mcp.auth import OAUTH_SCOPES
from late.mcp.chatgpt_server import chatgpt_mcp
from late.mcp.generated_tools import TOOL_OAUTH_SCOPES
from late.mcp.server import mcp
from late.mcp.v2 import chatgpt as v2_chatgpt
from late.mcp.v2 import execute
from late.mcp.v2 import server as v2_server
from late.mcp.v2.spec import index_spec, read_snapshot

pytestmark = pytest.mark.anyio

# The scope of the 1,714 publishing-only ChatGPT links (replica, 2026-12-09).
PUBLISHING_ONLY = "posts:read posts:write accounts:read analytics:read"
FULL = " ".join(OAUTH_SCOPES)
ORIGINAL_8 = " ".join(OAUTH_SCOPES[:8])
INBOX_READS = {"messages_list_inbox_conversations", "comments_list_inbox_comments"}
# The consent page's Recommended default: every scope but the ads, shop, payout
# and money writes, and the older contacts:read (automations:read covers it).
RECOMMENDED = " ".join(
    s
    for s in OAUTH_SCOPES
    if s not in {"ads:write", "commerce:write", "campaigns:write", "money:write", "contacts:read"}
)
CONTACTS_TOOLS = {
    "contacts_list_contacts",
    "contacts_get_contact",
    "lead_gen_list_leads",
    "lead_gen_count_leads",
    "lead_gen_list_form_leads",
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def caller(monkeypatch):
    """Sign the in-memory client in as an OAuth token with `scope`, or as an API key (None)."""

    def sign_in(scope: str | None) -> None:
        claims = {"user_id": "u1"} if scope is None else {"user_id": "u1", "scope": scope}
        token = AccessToken(token="t", client_id="zernio", scopes=[], claims=claims)
        monkeypatch.setattr(token_access, "get_access_token", lambda: token)

    return sign_in


async def _names(server) -> set[str]:
    async with Client(server) as client:
        return {tool.name for tool in await client.list_tools()}


async def _tools(server) -> dict:
    async with Client(server) as client:
        return {tool.name: tool for tool in await client.list_tools()}


# ---------------------------------------------------------------------------
# The rule
# ---------------------------------------------------------------------------


def test_a_read_needs_any_scope_that_reaches_it_and_a_write_needs_a_write_scope():
    granted = frozenset({"messaging:read"})
    assert token_access.reaches(granted, ("messaging:read", "messaging:write"), write=False)
    assert not token_access.reaches(granted, ("messaging:write", "messaging:read"), write=True)
    assert token_access.reaches(frozenset({"messaging:write"}), ("messaging:read",), write=False)
    assert token_access.reaches(frozenset({"automations:read"}), ("contacts:read", "automations:read"), write=False)
    assert not token_access.reaches(frozenset({"posts:read"}), ("ads:read",), write=False)


def test_a_tool_that_names_no_scope_is_never_hidden():
    assert token_access.reaches(frozenset(), (), write=True)


def test_an_earlier_full_scope_list_reaches_everything():
    assert token_access.granted_scopes(ORIGINAL_8) == frozenset(OAUTH_SCOPES)


# ---------------------------------------------------------------------------
# /chatgpt
# ---------------------------------------------------------------------------


async def test_chatgpt_hides_the_inbox_and_ads_tools_from_a_publishing_only_link(caller):
    caller(None)
    every_tool = await _tools(chatgpt_mcp)
    caller(PUBLISHING_ONLY)
    listed = await _names(chatgpt_mcp)

    assert listed < set(every_tool)
    assert not listed & INBOX_READS
    assert not any(name.startswith(("ad_", "ads_")) for name in listed)
    granted = set(PUBLISHING_ONLY.split())
    for name, tool in every_tool.items():
        declared = TOOL_OAUTH_SCOPES.get(
            name, tuple(tool.meta["securitySchemes"][0]["scopes"])
        )
        write = not (tool.annotations and tool.annotations.readOnlyHint)
        usable = token_access.reaches(frozenset(granted), declared, write=write)
        assert (name in listed) is usable, name


async def test_chatgpt_lists_reads_but_not_sends_to_a_link_that_only_reads_the_inbox(caller):
    caller(f"{PUBLISHING_ONLY} messaging:read")
    listed = await _names(chatgpt_mcp)

    assert listed >= INBOX_READS
    assert "messages_send_inbox_message" not in listed
    assert "comments_reply_to_inbox_post" not in listed


@pytest.mark.parametrize("scope", [None, FULL, ORIGINAL_8], ids=["api-key", "full", "earlier-full"])
async def test_chatgpt_lists_every_tool_to_a_full_link_and_an_api_key(caller, scope):
    caller(None)
    every_tool = await _names(chatgpt_mcp)
    caller(scope)
    assert await _names(chatgpt_mcp) == every_tool


# ---------------------------------------------------------------------------
# /mcp
# ---------------------------------------------------------------------------


async def _search_names(query: str) -> list[str]:
    async with Client(mcp) as client:
        result = await client.call_tool("search_tools", {"query": query})
    return re.findall(r"^### ([a-z0-9]+(?:_[a-z0-9]+)+)$", result.content[0].text, re.MULTILINE)


async def test_mcp_hides_the_pinned_inbox_tools_from_a_publishing_only_link(caller):
    caller(PUBLISHING_ONLY)
    listed = await _names(mcp)

    assert not listed & (INBOX_READS | {"messages_send_inbox_message"})
    assert {"search_tools", "call_tool", "posts_create", "accounts_list"} <= listed


@pytest.mark.parametrize("scope", [None, FULL], ids=["api-key", "full"])
async def test_mcp_lists_every_pinned_tool_to_a_full_link_and_an_api_key(caller, scope):
    caller(None)
    every_tool = await _names(mcp)
    caller(scope)
    assert await _names(mcp) == every_tool
    assert every_tool >= INBOX_READS


async def test_mcp_search_finds_only_tools_the_link_can_call(caller):
    caller(PUBLISHING_ONLY)
    found = await _search_names("ad campaigns create ad")
    assert found
    granted = frozenset(PUBLISHING_ONLY.split())
    for name in found:
        scopes = TOOL_OAUTH_SCOPES.get(name, ())
        assert not scopes or any(token_access.holds(granted, s) for s in scopes), name


async def test_mcp_search_still_finds_inbox_tools_for_an_api_key(caller):
    caller(None)
    assert (await _search_names("edit inbox message"))[0] == "messages_edit_inbox_message"
    caller(PUBLISHING_ONLY)
    assert "messages_edit_inbox_message" not in await _search_names("edit inbox message")


# ---------------------------------------------------------------------------
# /v2/mcp
# ---------------------------------------------------------------------------

# The live v2 spec carries x-oauth-scopes (1,055 of 1,088 operations on
# 2026-12-09); the bundled snapshot predates them, so these tests add them.
V2_SCOPES = {
    "listPosts": ["posts:write", "posts:read"],
    "createPost": ["posts:write"],
    "listConversations": ["messaging:write", "messaging:read"],
    "sendMessage": ["messaging:write"],
    "listPostComments": ["messaging:write", "messaging:read"],
    "listContacts": ["automations:write", "contacts:read", "automations:read"],
}


def _v2_spec_with_scopes():
    raw = copy.deepcopy(read_snapshot())
    for item in raw["paths"].values():
        for operation in item.values():
            if isinstance(operation, dict) and operation.get("operationId") in V2_SCOPES:
                operation["x-oauth-scopes"] = V2_SCOPES[operation["operationId"]]
    return index_spec(raw, source="snapshot+scopes")


def _v2_with_scopes():
    spec = _v2_spec_with_scopes()
    return spec, v2_server.build_v2_server(spec)


async def test_v2_hides_the_operations_a_publishing_only_link_cannot_call(caller):
    _, server = _v2_with_scopes()
    caller(PUBLISHING_ONLY)
    listed = await _names(server)

    assert not listed & {"list_conversations", "send_message", "list_post_comments"}
    assert {"list_posts", "create_post", "search_operations", "call_operation"} <= listed


async def test_v2_lists_reads_but_not_sends_to_a_link_that_only_reads_the_inbox(caller):
    _, server = _v2_with_scopes()
    caller(f"{PUBLISHING_ONLY} messaging:read")
    listed = await _names(server)

    assert {"list_conversations", "list_post_comments"} <= listed
    assert "send_message" not in listed


@pytest.mark.parametrize("scope", [None, FULL], ids=["api-key", "full"])
async def test_v2_lists_every_tool_to_a_full_link_and_an_api_key(caller, scope):
    _, server = _v2_with_scopes()
    caller(None)
    every_tool = await _names(server)
    caller(scope)
    assert await _names(server) == every_tool
    assert "send_message" in every_tool


@respx.mock
async def test_v2_search_drops_rows_the_link_cannot_call(caller, monkeypatch):
    _, server = _v2_with_scopes()
    monkeypatch.setattr(v2_server, "caller_bearer", lambda: "late_at_t")
    rows = [
        {"operationId": "listPosts", "method": "GET", "path": "/posts"},
        {"operationId": "listConversations", "method": "GET", "path": "/conversations"},
        {"operationId": "createFoo", "method": "POST", "path": "/foo"},
    ]
    respx.get(f"{execute.DEFAULT_API_URL}/operations").mock(
        return_value=httpx.Response(200, json={"data": rows})
    )

    caller(PUBLISHING_ONLY)
    async with Client(server) as client:
        result = await client.call_tool("search_operations", {"query": "o"})
    found = [row["operationId"] for row in json.loads(result.content[0].text)["data"]]
    # An operation newer than this server's spec copy stays, marked callable: false.
    assert found == ["listPosts", "createFoo"]

    caller(None)
    async with Client(server) as client:
        result = await client.call_tool("search_operations", {"query": "o"})
    assert len(json.loads(result.content[0].text)["data"]) == 3


# ---------------------------------------------------------------------------
# The Recommended grant (review 2026-12-09: contacts tools were hidden from it)
# ---------------------------------------------------------------------------


async def test_chatgpt_lists_the_contacts_and_leads_tools_to_a_recommended_grant(caller):
    caller(RECOMMENDED)
    listed = await _names(chatgpt_mcp)

    assert listed >= CONTACTS_TOOLS
    assert listed >= INBOX_READS | {"messages_send_inbox_message"}
    assert "ad_campaigns_create_standalone_ad" not in listed


async def test_mcp_finds_the_contacts_tools_for_a_recommended_grant(caller):
    caller(RECOMMENDED)
    assert "contacts_list_contacts" in await _search_names("list contacts")
    assert await _names(mcp) >= INBOX_READS


async def test_v2_lists_contacts_to_a_recommended_grant(caller):
    spec, server = _v2_with_scopes()
    caller(RECOMMENDED)
    listed = await _names(server)
    assert v2_server.caller_reaches_operation(spec)("listContacts")
    assert {"list_conversations", "send_message", "list_post_comments"} <= listed


async def test_a_restricted_search_first_leaves_the_catalog_whole_for_an_api_key(caller):
    caller(PUBLISHING_ONLY)
    assert "messages_edit_inbox_message" not in await _search_names("edit inbox message")
    caller(None)
    assert (await _search_names("edit inbox message"))[0] == "messages_edit_inbox_message"


# ---------------------------------------------------------------------------
# The ChatGPT reconnect line
# ---------------------------------------------------------------------------


def test_the_reconnect_line_uses_the_consent_area_names_once():
    from late.mcp.middleware.missing_scope import relink_instructions

    line = relink_instructions(
        "contacts:read",
        frozenset(PUBLISHING_ONLY.split()),
        ["messaging:read", "automations:read", "contacts:read", "ads:read", "commerce:read", "money:read"],
    )
    assert line == (
        "This connection can't use contacts and webhooks. Reconnect Zernio in ChatGPT to enable "
        "contacts and webhooks, inbox and messages, ads, shop and balance and payouts."
    )


def test_an_automations_write_refused_to_a_link_that_reads_contacts_asks_for_full_access():
    from late.mcp.middleware.missing_scope import relink_instructions

    assert relink_instructions("automations:write", frozenset({"contacts:read"})) == (
        "This connection can only read contacts and webhooks. Reconnect Zernio in ChatGPT "
        "and choose Full access to enable contacts and webhooks changes."
    )


def test_the_refusal_reads_an_earlier_full_list_as_every_scope(monkeypatch):
    from late.mcp.middleware import missing_scope

    token = AccessToken(token="t", client_id="zernio", scopes=[], claims={"scope": ORIGINAL_8})
    monkeypatch.setattr(missing_scope, "get_access_token", lambda: token)
    assert missing_scope._granted_scopes() == frozenset(OAUTH_SCOPES)


# ---------------------------------------------------------------------------
# Read or write comes from the refused tool's readOnlyHint
# ---------------------------------------------------------------------------


def _refusing_server(*, read_only: bool, scopes: list[str]):
    from fastmcp import FastMCP
    from fastmcp.exceptions import ToolError
    from mcp.types import ToolAnnotations

    from late.client.exceptions import LateAPIError
    from late.mcp.middleware.missing_scope import MissingScopeMiddleware

    server = FastMCP("refusing")

    @server.tool(annotations=ToolAnnotations(readOnlyHint=read_only))
    def contacts_tool() -> str:
        refusal = LateAPIError(
            "refused",
            status_code=403,
            details={"code": "insufficient_permissions", "required_group": "contacts"},
        )
        raise ToolError("refused") from refusal

    server.add_middleware(MissingScopeMiddleware(scopes_by_tool={"contacts_tool": scopes}))
    return server


async def _refusal_text(server, granted, monkeypatch) -> str:
    monkeypatch.setattr(
        "late.mcp.middleware.missing_scope._granted_scopes", lambda: frozenset(granted)
    )
    async with Client(server) as client:
        result = await client.call_tool("contacts_tool", {}, raise_on_error=False)
    assert result.is_error
    return result.content[0].text


async def test_a_write_listing_its_read_scope_first_still_asks_a_reader_for_full_access(monkeypatch):
    # The read scope comes first, but the tool writes: holding the read does not reach it.
    server = _refusing_server(read_only=False, scopes=["contacts:read", "automations:write"])

    assert await _refusal_text(server, {"contacts:read"}, monkeypatch) == (
        "This connection can only read contacts and webhooks. Reconnect Zernio in ChatGPT "
        "and choose Full access to enable contacts and webhooks changes."
    )


async def test_a_read_listing_its_write_scope_first_is_reached_by_the_read(monkeypatch):
    # The write scope comes first, but the tool only reads: the read reaches it, so
    # re-linking cannot help and the API's own error stays.
    server = _refusing_server(read_only=True, scopes=["automations:write", "contacts:read"])

    assert "Reconnect Zernio" not in await _refusal_text(server, {"contacts:read"}, monkeypatch)


async def test_a_read_the_link_lacks_names_the_read(monkeypatch):
    server = _refusing_server(read_only=True, scopes=["automations:write", "contacts:read"])

    assert (await _refusal_text(server, {"posts:read"}, monkeypatch)).startswith(
        "This connection can't use contacts and webhooks."
    )


async def test_v2_chatgpt_hides_the_inbox_tools_from_a_publishing_only_link(caller):
    server = v2_chatgpt.build_v2_chatgpt_server(_v2_spec_with_scopes())
    caller(PUBLISHING_ONLY)
    listed = await _names(server)

    assert not listed & {"list_conversations", "send_message", "list_post_comments"}
    assert "list_posts" in listed


@pytest.mark.parametrize("scope", [None, FULL], ids=["api-key", "full"])
async def test_v2_chatgpt_lists_every_tool_to_a_full_link_and_an_api_key(caller, scope):
    server = v2_chatgpt.build_v2_chatgpt_server(_v2_spec_with_scopes())
    caller(None)
    every_tool = await _names(server)
    caller(scope)

    assert await _names(server) == every_tool
    assert "send_message" in every_tool
