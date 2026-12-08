"""HubSpot's agents app gets explicit tools only; every other client keeps search_tools/call_tool.

HubSpot's security review refused call_tool: one generic entry point runs any
tool by name, so users and admins cannot see which actions an agent takes. A
token issued to HubSpot's OAuth client (verify answers `clientId`) lists and
calls only late.mcp.hubspot.HUBSPOT_TOOLS.
"""

import json
import re
from collections import OrderedDict
from contextlib import asynccontextmanager
from types import SimpleNamespace

import httpx
import pytest

from late.mcp import auth, server
from late.mcp.http_server import build_app
from late.mcp.hubspot import HUBSPOT_INSTRUCTIONS, HUBSPOT_TOOLS, hubspot_client_ids

pytestmark = pytest.mark.anyio

HUBSPOT_TOKEN = "late_at_hubspot"
OTHER_OAUTH_TOKEN = "late_at_claude"
# Verify answered 402/429 for these: valid, but no identity and so no client.
RATE_LIMITED_OAUTH_TOKEN = "late_at_rate_limited"
RATE_LIMITED_API_KEY = "sk_rate_limited"
API_KEY = "sk_test_key"
HUBSPOT_CLIENT_ID = (
    "late_cid_ecb137cf1135e362bb1715ecd2787487bc14537ec1fff0bbcd73b9d3589d9a63"
)
# The PromptArmor scan HubSpot's review runs connects as its own OAuth client.
PROMPTARMOR_TOKEN = "late_at_promptarmor"
PROMPTARMOR_CLIENT_ID = (
    "late_cid_44aad38d8266f35d437a2620423258939d46d4277a8452aaa6ba7ea051ae55f3"
)
UNKNOWN_OAUTH_TOKEN = "late_at_unknown"
_REAL_VERIFY = auth.verify_late_api_key
CLIENT_BY_TOKEN = {
    HUBSPOT_TOKEN: HUBSPOT_CLIENT_ID,
    PROMPTARMOR_TOKEN: PROMPTARMOR_CLIENT_ID,
    OTHER_OAUTH_TOKEN: "late_cid_someone_else",
    UNKNOWN_OAUTH_TOKEN: "late_cid_unknown_0000",
}
INITIALIZE = {
    "protocolVersion": "2025-06-18",
    "capabilities": {},
    "clientInfo": {"name": "probe", "version": "1.0.0"},
}


MODERN = {"MCP-Protocol-Version": "2026-07-28", "Mcp-Method": "server/discover"}
DISCOVER = {
    "_meta": {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientCapabilities": {},
    }
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def _verify_names_the_client(monkeypatch):
    async def verify(candidate, **_kwargs):
        if candidate in (RATE_LIMITED_OAUTH_TOKEN, RATE_LIMITED_API_KEY):
            return auth.Verification.VALID
        identity = {"user_id": "u" * 24}
        if candidate in CLIENT_BY_TOKEN:
            identity["oauth_client_id"] = CLIENT_BY_TOKEN[candidate]
        auth._remember_identity(auth.token_cache_key(candidate), identity)
        return auth.Verification.VALID

    monkeypatch.setattr(auth, "verify_late_api_key", verify)
    monkeypatch.setattr(auth, "_VERIFIED_AT", OrderedDict())
    monkeypatch.setattr(auth, "_IDENTITY_BY_TOKEN", OrderedDict())


@pytest.fixture
def deleted_posts(monkeypatch):
    deleted: list[str] = []
    fake = SimpleNamespace(posts=SimpleNamespace(delete=deleted.append))
    monkeypatch.setattr(server, "_get_client", lambda: fake)
    return deleted


@asynccontextmanager
async def mcp_client():
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as http,
    ):
        yield http


def rpc_body(response):
    data = [line for line in response.text.splitlines() if line.startswith("data: ")]
    if not data:  # A plain JSON answer (newer protocol versions)
        return response.json()
    return json.loads(data[-1].removeprefix("data: "))


async def rpc(client, token, method, params, path="/mcp", headers=None):
    response = await client.post(
        path,
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        headers={
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {token}",
            **(headers or {}),
        },
    )
    assert response.status_code == 200, response.text
    return rpc_body(response)


async def listed(client, token, path="/mcp"):
    return (await rpc(client, token, "tools/list", {}, path))["result"]["tools"]


async def call(client, token, name, arguments, path="/mcp"):
    params = {"name": name, "arguments": arguments}
    return (await rpc(client, token, "tools/call", params, path))["result"]


async def every_tool_name(client):
    names, cursor = [], None
    while True:
        params = {"cursor": cursor} if cursor else {}
        result = (await rpc(client, API_KEY, "tools/list", params, "/mcp?tools=all"))["result"]
        names += [t["name"] for t in result["tools"]]
        cursor = result.get("nextCursor")
        if not cursor:
            return names


def text_of(result):
    return result["content"][0]["text"]


# --- HubSpot's app ---------------------------------------------------------


async def test_hubspot_lists_exactly_its_explicit_tools():
    async with mcp_client() as client:
        tools = await listed(client, HUBSPOT_TOKEN)

    assert [t["name"] for t in tools] == list(HUBSPOT_TOOLS)
    assert server._SEARCH_TOOL not in {t["name"] for t in tools}
    assert server._CALL_TOOL not in {t["name"] for t in tools}


def test_hubspot_client_ids_include_the_review_scan():
    assert {HUBSPOT_CLIENT_ID, PROMPTARMOR_CLIENT_ID} <= hubspot_client_ids()


async def test_promptarmor_review_scan_gets_exactly_the_hubspot_tools():
    async with mcp_client() as client:
        tools = await listed(client, PROMPTARMOR_TOKEN)

    names = [t["name"] for t in tools]
    assert names == list(HUBSPOT_TOOLS)
    assert len(names) == 21
    assert server._CALL_TOOL not in names
    assert server._SEARCH_TOOL not in names


async def test_unknown_oauth_client_keeps_the_default_surface():
    async with mcp_client() as client:
        tools = await listed(client, UNKNOWN_OAUTH_TOKEN)

    names = {t["name"] for t in tools}
    assert names == {*server._PINNED_TOOLS, server._SEARCH_TOOL, server._CALL_TOOL}


async def test_every_hubspot_tool_has_a_description_typed_parameters_and_hints():
    async with mcp_client() as client:
        tools = await listed(client, HUBSPOT_TOKEN)

    for tool in tools:
        assert tool["description"].strip(), tool["name"]
        schema = tool["inputSchema"]
        assert schema["type"] == "object", tool["name"]
        for name, parameter in schema.get("properties", {}).items():
            assert any(k in parameter for k in ("type", "anyOf", "$ref", "enum")), (tool["name"], name)
        hints = tool["annotations"]
        assert hints["readOnlyHint"] is not None, tool["name"]
        assert server._CALL_TOOL not in tool["description"], tool["name"]
        assert server._SEARCH_TOOL not in tool["description"], tool["name"]


async def test_hubspot_url_selection_cannot_widen_the_list():
    async with mcp_client() as client:
        everything = await listed(client, HUBSPOT_TOKEN, "/mcp?tools=all")
        named = await listed(client, HUBSPOT_TOKEN, "/mcp?tools=call_tool,ad_campaigns_get_ad_tree")

    assert [t["name"] for t in everything] == list(HUBSPOT_TOOLS)
    assert [t["name"] for t in named] == list(HUBSPOT_TOOLS)


@pytest.mark.parametrize(
    "name, arguments",
    [
        ("call_tool", {"name": "posts_delete", "arguments": {"post_id": "p1"}}),
        ("search_tools", {"query": "delete a post"}),
        # Hidden tools are callable by name for other clients, not for HubSpot.
        ("zernio_overview", {}),
        ("ad_campaigns_get_ad_tree", {}),
    ],
)
async def test_hubspot_cannot_call_anything_it_does_not_list(name, arguments, deleted_posts):
    async with mcp_client() as client:
        result = await call(client, HUBSPOT_TOKEN, name, arguments)

    assert result["isError"] is True
    message = text_of(result)
    assert message.startswith(f"Unknown tool {name!r}. This connection offers only these tools:")
    assert "posts_create" in message
    # The refusal never points the agent back at the dispatcher.
    assert "call_tool with" not in message
    assert "search_tools with" not in message
    assert deleted_posts == []


async def test_hubspot_calls_a_listed_tool_through_the_shared_implementation(deleted_posts):
    async with mcp_client() as client:
        result = await call(client, HUBSPOT_TOKEN, "posts_delete", {"post_id": "p1"})

    assert result["isError"] is False
    assert "Post p1 deleted" in text_of(result)
    assert deleted_posts == ["p1"]


async def test_hubspot_instructions_name_no_dispatcher():
    async with mcp_client() as client:
        hubspot = (await rpc(client, HUBSPOT_TOKEN, "initialize", INITIALIZE))["result"]
        other = (await rpc(client, OTHER_OAUTH_TOKEN, "initialize", INITIALIZE))["result"]

    assert hubspot["instructions"] == HUBSPOT_INSTRUCTIONS
    assert server._CALL_TOOL not in hubspot["instructions"]
    assert server._SEARCH_TOOL not in hubspot["instructions"]
    assert server._SEARCH_TOOL in other["instructions"]


async def test_hubspot_text_names_no_tool_it_cannot_call():
    # Instructions, tool descriptions and parameter descriptions: any real tool
    # name they mention must be one HubSpot's app can call.
    async with mcp_client() as client:
        registered = set(await every_tool_name(client)) | {server._SEARCH_TOOL, server._CALL_TOOL}
        tools = await listed(client, HUBSPOT_TOKEN)

    texts = [HUBSPOT_INSTRUCTIONS]
    for tool in tools:
        texts.append(tool["description"])
        texts.append(json.dumps(tool["inputSchema"]))
    mentioned = {w for text in texts for w in re.findall(r"[a-z]+(?:_[a-z]+)+", text)}
    assert (mentioned & registered) - set(HUBSPOT_TOOLS) == set()


async def test_hubspot_discover_carries_its_instructions():
    async with mcp_client() as client:
        body = await rpc(client, HUBSPOT_TOKEN, "server/discover", DISCOVER, headers=MODERN)
        other = await rpc(client, OTHER_OAUTH_TOKEN, "server/discover", DISCOVER, headers=MODERN)

    assert body["result"]["instructions"] == HUBSPOT_INSTRUCTIONS
    assert server._SEARCH_TOOL in other["result"]["instructions"]


async def test_hubspot_sees_no_resources_describing_the_dispatcher():
    async with mcp_client() as client:
        hubspot = (await rpc(client, HUBSPOT_TOKEN, "resources/list", {}))["result"]
        other = (await rpc(client, OTHER_OAUTH_TOKEN, "resources/list", {}))["result"]
        read = await rpc(client, HUBSPOT_TOKEN, "resources/read", {"uri": "zernio://docs/overview"})

    assert hubspot["resources"] == []
    assert other["resources"]
    assert "error" in read


async def test_hubspot_gets_the_same_surface_on_the_legacy_sse_url():
    async with mcp_client() as client:
        tools = await listed(client, HUBSPOT_TOKEN, "/sse")

    assert [t["name"] for t in tools] == list(HUBSPOT_TOOLS)


async def test_hubspot_gets_no_tools_on_the_chatgpt_endpoint():
    async with mcp_client() as client:
        hubspot = await listed(client, HUBSPOT_TOKEN, "/chatgpt")
        other = await listed(client, OTHER_OAUTH_TOKEN, "/chatgpt")
        called = await call(client, HUBSPOT_TOKEN, other[0]["name"], {}, "/chatgpt")

    assert hubspot == []
    assert other
    assert called["isError"] is True
    assert "mcp.zernio.com/mcp" in text_of(called)


# --- An OAuth token whose client is unknown is refused, retryably --------


async def test_oauth_token_verified_by_402_or_429_is_refused_until_its_client_is_known():
    async with mcp_client() as client:
        response = await client.post(
            "/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            headers={
                "Accept": "application/json, text/event-stream",
                "Authorization": f"Bearer {RATE_LIMITED_OAUTH_TOKEN}",
            },
        )

    assert response.status_code == 400
    assert "could not confirm which app it belongs to" in response.text
    assert auth.token_cache_key(RATE_LIMITED_OAUTH_TOKEN) not in auth._VERIFIED_AT


async def test_api_key_verified_by_402_or_429_keeps_the_default_surface():
    async with mcp_client() as client:
        tools = await listed(client, RATE_LIMITED_API_KEY)

    assert server._CALL_TOOL in {t["name"] for t in tools}


# --- Everyone else: unchanged -------------------------------------------------


@pytest.mark.parametrize("token", [OTHER_OAUTH_TOKEN, API_KEY])
async def test_other_clients_keep_pinned_tools_and_search(token):
    async with mcp_client() as client:
        tools = await listed(client, token)

    names = {t["name"] for t in tools}
    assert names == {*server._PINNED_TOOLS, server._SEARCH_TOOL, server._CALL_TOOL}


@pytest.mark.parametrize("token", [OTHER_OAUTH_TOKEN, API_KEY])
async def test_other_clients_still_run_tools_through_call_tool(token, deleted_posts):
    async with mcp_client() as client:
        result = await call(
            client, token, "call_tool", {"name": "posts_delete", "arguments": {"post_id": "p2"}}
        )
        hidden = await call(client, token, "zernio_overview", {})

    assert result["isError"] is False
    assert deleted_posts == ["p2"]
    assert hidden["isError"] is False


async def test_other_clients_still_get_search_guidance_for_unknown_tools():
    async with mcp_client() as client:
        result = await call(client, OTHER_OAUTH_TOKEN, "posts_delete_everything", {})

    assert result["isError"] is True
    assert "call search_tools with what you want to do" in text_of(result)


# --- The client id comes from the verify answer ------------------------------


async def test_verify_answer_client_id_becomes_the_grant_claim(monkeypatch):
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"userId": "u" * 24, "scope": "posts:read", "clientId": HUBSPOT_CLIENT_ID}
        )

    # The autouse fixture stubs verification; this test wants the real one.
    monkeypatch.setattr(auth, "verify_late_api_key", _REAL_VERIFY)
    verifier = auth.ZernioTokenVerifier(
        client=httpx.AsyncClient(transport=httpx.MockTransport(handler))
    )
    grant = await verifier.verify_token("late_at_from_verify")

    assert grant is not None
    assert grant.claims["oauth_client_id"] == HUBSPOT_CLIENT_ID
