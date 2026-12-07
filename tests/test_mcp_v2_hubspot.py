from __future__ import annotations

import json
import logging
import re
from collections import OrderedDict
from contextlib import asynccontextmanager
from dataclasses import replace

import httpx
import pytest
import respx

from late.mcp import auth
from late.mcp.http_server import build_app
from late.mcp.hubspot import hubspot_client_ids
from late.mcp.v2 import execute, server
from late.mcp.v2.help_tools import HELP_TOOLS
from late.mcp.v2.hubspot import (
    HUBSPOT_INSTRUCTIONS,
    HUBSPOT_OPERATIONS,
    hubspot_tools,
)
from late.mcp.v2.input_schema import tool_name
from late.mcp.v2.spec import LoadedSpec, index_spec, read_snapshot

pytestmark = pytest.mark.anyio

API = execute.DEFAULT_API_URL
SPEC = index_spec(read_snapshot(), source="snapshot")
HUBSPOT_TOKEN = "late_at_hubspot"
OTHER_OAUTH_TOKEN = "late_at_claude"
CLIENT_BY_TOKEN = {
    HUBSPOT_TOKEN: next(iter(sorted(hubspot_client_ids()))),
    OTHER_OAUTH_TOKEN: "late_cid_someone_else",
}
INITIALIZE = {
    "protocolVersion": "2025-06-18",
    "capabilities": {},
    "clientInfo": {"name": "probe", "version": "1.0.0"},
}
EXPECTED_TOOLS = [
    "list_accounts",
    "list_profiles",
    "list_posts",
    "get_post",
    "create_post",
    "update_post",
    "delete_post",
    "get_job",
    "create_media_upload",
    "complete_media_upload",
    "get_post_metrics",
    "get_account_metrics",
    "list_conversations",
    "list_conversation_messages",
    "send_message",
    "list_commented_posts",
    "list_post_comments",
    "create_comment",
    "create_comment_reply",
]


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def _verify_names_the_client(monkeypatch):
    async def verify(candidate, **_kwargs):
        identity = {"user_id": "u" * 24}
        if candidate in CLIENT_BY_TOKEN:
            identity["oauth_client_id"] = CLIENT_BY_TOKEN[candidate]
        auth._remember_identity(auth.token_cache_key(candidate), identity)
        return auth.Verification.VALID

    monkeypatch.setattr(auth, "verify_late_api_key", verify)
    monkeypatch.setattr(auth, "_VERIFIED_AT", OrderedDict())
    monkeypatch.setattr(auth, "_IDENTITY_BY_TOKEN", OrderedDict())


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


async def rpc(client, token, method, params, path="/v2/mcp"):
    response = await client.post(
        path,
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        headers={
            "Accept": "application/json, text/event-stream",
            "Authorization": f"Bearer {token}",
        },
    )
    assert response.status_code == 200, response.text
    data = [line for line in response.text.splitlines() if line.startswith("data: ")]
    return json.loads(data[-1].removeprefix("data: ")) if data else response.json()


async def listed(client, token, path="/v2/mcp"):
    return (await rpc(client, token, "tools/list", {}, path))["result"]["tools"]


async def call(client, token, name, arguments):
    params = {"name": name, "arguments": arguments}
    return (await rpc(client, token, "tools/call", params))["result"]


def text_of(result):
    return result["content"][0]["text"]


def test_the_snapshot_has_every_hubspot_operation_but_the_upload_link_pair():
    assert list(hubspot_tools(SPEC)) == EXPECTED_TOOLS


def test_the_upload_link_pair_is_listed_once_the_spec_has_it():
    link_operations = {
        op: replace(SPEC.operations["getJob"], operation_id=op)
        for op in ("createMediaUploadLink", "getMediaUploadLink")
    }
    spec = LoadedSpec(
        source="test",
        operations={**SPEC.operations, **link_operations},
        schemas=SPEC.schemas,
    )

    names = hubspot_tools(spec)

    assert names == tuple(tool_name(op) for op in HUBSPOT_OPERATIONS)
    assert {"create_media_upload_link", "get_media_upload_link"} <= set(names)


def test_a_missing_hubspot_operation_is_logged_and_skipped(caplog):
    caplog.set_level(logging.WARNING, logger="late.mcp.v2.hubspot")

    hubspot_tools(SPEC)

    assert (
        "HubSpot v2 operation createMediaUploadLink is not in the spec" in caplog.text
    )


async def test_hubspot_lists_exactly_its_explicit_tools():
    async with mcp_client() as client:
        tools = await listed(client, HUBSPOT_TOKEN)

    names = [tool["name"] for tool in tools]
    assert names == EXPECTED_TOOLS
    assert server.SEARCH_OPERATIONS_TOOL not in names
    assert server.CALL_OPERATION_TOOL not in names


async def test_every_hubspot_tool_has_a_description_typed_parameters_and_hints():
    async with mcp_client() as client:
        tools = await listed(client, HUBSPOT_TOKEN)

    for tool in tools:
        assert tool["description"].strip(), tool["name"]
        assert tool["inputSchema"]["type"] == "object", tool["name"]
        assert tool["annotations"]["readOnlyHint"] is not None, tool["name"]


async def test_hubspot_url_selection_cannot_widen_the_list():
    async with mcp_client() as client:
        everything = await listed(client, HUBSPOT_TOKEN, "/v2/mcp?tools=all")
        named = await listed(
            client, HUBSPOT_TOKEN, "/v2/mcp?tools=call_operation,list_ad_accounts"
        )

    assert [tool["name"] for tool in everything] == EXPECTED_TOOLS
    assert [tool["name"] for tool in named] == EXPECTED_TOOLS


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        (
            "call_operation",
            {"operation_id": "deletePost", "arguments": {"postId": "p1"}},
        ),
        ("search_operations", {"query": "delete a post"}),
        ("docs_search", {"query": "webhooks"}),
        ("list_ad_accounts", {}),
    ],
)
@respx.mock
async def test_hubspot_cannot_call_anything_it_does_not_list(name, arguments):
    async with mcp_client() as client:
        result = await call(client, HUBSPOT_TOKEN, name, arguments)

    assert result["isError"] is True
    message = text_of(result)
    assert message.startswith(
        f"Unknown tool {name!r}. This connection offers only these tools:"
    )
    assert "create_post" in message
    assert not respx.calls


@respx.mock
async def test_hubspot_runs_a_listed_tool_that_other_clients_reach_through_call_operation():
    route = respx.patch(f"{API}/posts/p1").mock(
        return_value=httpx.Response(200, json={"id": "p1", "status": "draft"})
    )
    async with mcp_client() as client:
        result = await call(
            client,
            HUBSPOT_TOKEN,
            "update_post",
            {"postId": "p1", "body": {"content": "Hi"}},
        )

    assert result["isError"] is False, text_of(result)
    assert json.loads(route.calls.last.request.content) == {"content": "Hi"}


async def test_hubspot_instructions_name_no_dispatcher():
    async with mcp_client() as client:
        hubspot = (await rpc(client, HUBSPOT_TOKEN, "initialize", INITIALIZE))["result"]
        other = (await rpc(client, OTHER_OAUTH_TOKEN, "initialize", INITIALIZE))[
            "result"
        ]

    assert hubspot["instructions"] == HUBSPOT_INSTRUCTIONS
    assert server.CALL_OPERATION_TOOL not in hubspot["instructions"]
    assert server.SEARCH_OPERATIONS_TOOL not in hubspot["instructions"]
    assert server.SEARCH_OPERATIONS_TOOL in other["instructions"]


async def test_hubspot_text_names_no_tool_it_cannot_call():
    every_name = {
        *(tool_name(op) for op in SPEC.operations),
        *(tool_name(op) for op in HUBSPOT_OPERATIONS),
        server.SEARCH_OPERATIONS_TOOL,
        server.CALL_OPERATION_TOOL,
        *HELP_TOOLS,
    }
    async with mcp_client() as client:
        tools = await listed(client, HUBSPOT_TOKEN)

    texts = [HUBSPOT_INSTRUCTIONS]
    for tool in tools:
        texts.append(tool["description"])
        texts.append(json.dumps(tool["inputSchema"]))
    mentioned = {w for text in texts for w in re.findall(r"[a-z]+(?:_[a-z]+)+", text)}
    callable_names = set(EXPECTED_TOOLS) | {
        tool_name(op) for op in ("createMediaUploadLink", "getMediaUploadLink")
    }
    assert (mentioned & every_name) - callable_names == set()


async def test_hubspot_sees_no_resources_describing_the_dispatcher():
    async with mcp_client() as client:
        hubspot = (await rpc(client, HUBSPOT_TOKEN, "resources/list", {}))["result"]
        other = (await rpc(client, OTHER_OAUTH_TOKEN, "resources/list", {}))["result"]
        read = await rpc(
            client, HUBSPOT_TOKEN, "resources/read", {"uri": "zernio://docs/overview"}
        )

    assert hubspot["resources"] == []
    assert other["resources"]
    assert "error" in read


async def test_other_clients_keep_the_pinned_tools_and_the_dispatcher():
    async with mcp_client() as client:
        tools = await listed(client, OTHER_OAUTH_TOKEN)

    names = {tool["name"] for tool in tools}
    assert {server.SEARCH_OPERATIONS_TOOL, server.CALL_OPERATION_TOOL} <= names
    assert "update_post" not in names
