from __future__ import annotations

import json
import logging
from collections import OrderedDict
from contextlib import asynccontextmanager
from datetime import datetime

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp import auth, docs_search
from late.mcp.http_server import build_app
from late.mcp.support_hints import SUPPORT_NEEDS_API_KEY
from late.mcp.v2 import execute, server
from late.mcp.v2.input_schema import tool_name
from late.mcp.v2.operation_tools import MAX_NAMED_TOOLS
from late.mcp.v2.server import TOOLS_PAGE_SIZE, v2_mcp
from late.mcp.v2.spec import index_spec, read_snapshot

API = execute.DEFAULT_API_URL
SPEC = index_spec(read_snapshot(), source="snapshot")
RUN_ID = "64f0a1b2c3d4e5f6a7b8c9d1"
THREAD_ID = "64f0a1b2c3d4e5f6a7b8c9d2"
HEADERS = {
    "Accept": "application/json, text/event-stream",
    "Authorization": "Bearer valid-test-key",
}


@pytest.fixture(autouse=True)
def _signed_in(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "sk_test")


async def _call(name: str, arguments: dict):
    async with Client(v2_mcp) as client:
        return await client.call_tool(name, arguments, raise_on_error=False)


def _text(result) -> str:
    return result.content[0].text


def _started_job() -> dict:
    return {
        "id": "job_1",
        "type": "support_run",
        "status": "queued",
        "progress": {"done": 0, "total": 1},
        "result": None,
        "errors": [],
        "run": {"id": RUN_ID, "threadId": THREAD_ID},
    }


def _run(status: str, answer: str | None = None) -> dict:
    return {
        "id": RUN_ID,
        "threadId": THREAD_ID,
        "status": status,
        "answer": answer,
        "pollAfterSeconds": 0,
    }


async def test_instructions_name_the_help_tools_and_feedback():
    async with Client(v2_mcp) as client:
        instructions = client.instructions
    assert "docs_search" in instructions
    assert "create_feedback" in instructions
    assert "Never include credentials" in instructions


async def test_the_three_docs_resources_describe_v2():
    async with Client(v2_mcp) as client:
        uris = {str(resource.uri) for resource in await client.list_resources()}
        overview = (await client.read_resource("zernio://docs/overview"))[0].text
        authentication = (await client.read_resource("zernio://docs/authentication"))[0].text
        limits = (await client.read_resource("zernio://docs/rate-limits"))[0].text
    assert uris == {
        "zernio://docs/overview",
        "zernio://docs/authentication",
        "zernio://docs/rate-limits",
    }
    assert "https://api.zernio.com/v2" in overview
    assert "search_operations" in overview
    assert "https://mcp.zernio.com/v2/mcp" in authentication
    assert "details.scope" in limits
    assert "https://docs.zernio.com/guides/v2-limits" in limits


async def test_a_resource_read_is_logged_with_its_surface(caplog):
    caplog.set_level(logging.INFO, logger="late.mcp.tools")
    async with Client(v2_mcp) as client:
        await client.read_resource("zernio://docs/rate-limits")
    [line] = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "late.mcp.tools" and "mcp_resource_read" in record.getMessage()
    ]
    assert line["surface"] == "v2"
    assert line["uri"] == "zernio://docs/rate-limits"
    assert line["outcome"] == "ok"


async def test_zernio_overview_answers_the_v2_overview():
    result = await _call("zernio_overview", {})
    assert "list_posts" in _text(result)
    assert "nextCursor" in _text(result)


async def test_docs_search_answers_matching_sections(monkeypatch):
    docs = "# Webhooks\nSubscribe to post.published.\n# Billing\nInvoices."
    monkeypatch.setattr(
        docs_search, "docs_cache", {"docs": (docs, datetime.now())}
    )
    result = await _call("docs_search", {"query": "webhooks"})
    assert not result.is_error
    assert "--- Result 1: Webhooks ---" in _text(result)
    assert "Invoices" not in _text(result)


@respx.mock
async def test_support_ask_starts_a_run_and_waits_for_its_answer():
    started = respx.post(f"{API}/support/runs").mock(
        return_value=httpx.Response(202, json=_started_job())
    )
    respx.get(f"{API}/support/runs/{RUN_ID}").mock(
        side_effect=[
            httpx.Response(200, json=_run("running")),
            httpx.Response(200, json=_run("completed", "Reconnect the account.")),
        ]
    )
    result = await _call(
        "support_ask", {"question": " Why did it fail? ", "post_id": "p1"}
    )
    assert not result.is_error
    answer = json.loads(_text(result))
    assert answer["status"] == "completed"
    assert answer["answer"] == "Reconnect the account."
    sent = json.loads(started.calls.last.request.content)
    assert sent == {
        "message": "Why did it fail?",
        "maxCostUsd": 1.0,
        "context": {"postId": "p1"},
    }


@respx.mock
async def test_support_ask_sends_the_same_key_for_the_same_question():
    started = respx.post(f"{API}/support/runs").mock(
        return_value=httpx.Response(202, json=_started_job())
    )
    respx.get(f"{API}/support/runs/{RUN_ID}").mock(
        return_value=httpx.Response(200, json=_run("completed", "ok"))
    )
    await _call("support_ask", {"question": "Why?"})
    await _call("support_ask", {"question": "Why?"})
    keys = {call.request.headers["Idempotency-Key"] for call in started.calls}
    assert len(keys) == 1


@respx.mock
async def test_support_ask_not_answered_in_time_returns_the_run_to_read_later():
    respx.post(f"{API}/support/runs").mock(
        return_value=httpx.Response(202, json=_started_job())
    )
    result = await _call("support_ask", {"question": "Why?", "wait_seconds": 0})
    answer = json.loads(_text(result))
    assert answer["id"] == RUN_ID
    assert "getSupportRun" in answer["next"]


@respx.mock
async def test_support_ask_with_an_oauth_token_says_it_needs_an_api_key():
    respx.post(f"{API}/support/runs").mock(
        return_value=httpx.Response(
            403,
            json={
                "error": {
                    "code": "insufficient_permissions",
                    "message": "Forbidden.",
                }
            },
        )
    )
    result = await _call("support_ask", {"question": "Why?"})
    assert result.is_error
    assert SUPPORT_NEEDS_API_KEY in _text(result)


@respx.mock
async def test_feedback_is_labelled_with_the_mcp_source():
    route = respx.post(f"{API}/feedback").mock(
        return_value=httpx.Response(201, json={"id": "fb_1", "status": "received"})
    )
    result = await _call(
        "create_feedback",
        {
            "body": {
                "type": "bug",
                "summary": "Posting fails",
                "agent": {"name": "claude-code"},
            }
        },
    )
    assert not result.is_error
    sent = json.loads(route.calls.last.request.content)
    assert sent["agent"] == {"name": "claude-code via zernio-mcp"}


@pytest.mark.parametrize(
    "arguments",
    [
        {"type": "bug", "summary": "Posting fails"},
        {"body": json.dumps({"type": "bug", "summary": "Posting fails"})},
    ],
)
@respx.mock
async def test_feedback_sent_flat_or_as_a_json_string_is_labelled_too(arguments):
    route = respx.post(f"{API}/feedback").mock(
        return_value=httpx.Response(201, json={"id": "fb_1", "status": "received"})
    )
    result = await _call("create_feedback", arguments)

    assert not result.is_error
    sent = json.loads(route.calls.last.request.content)
    assert sent["agent"] == {"name": "zernio-mcp"}
    assert sent["summary"] == "Posting fails"


@respx.mock
async def test_an_operation_that_is_not_listed_is_callable_by_its_tool_name():
    route = respx.get(f"{API}/profiles/pr_1").mock(
        return_value=httpx.Response(200, json={"id": "pr_1"})
    )
    result = await _call("get_profile", {"profileId": "pr_1"})
    assert not result.is_error
    assert route.called


@respx.mock
async def test_snake_case_arguments_reach_camel_case_parameters():
    route = respx.get(f"{API}/posts/p1").mock(
        return_value=httpx.Response(200, json={"id": "p1"})
    )
    result = await _call("get_post", {"post_id": "p1"})
    assert not result.is_error
    assert route.called


@respx.mock
async def test_call_operation_takes_operation_id_in_camel_case():
    route = respx.get(f"{API}/posts/p1").mock(
        return_value=httpx.Response(200, json={"id": "p1"})
    )
    result = await _call(
        "call_operation", {"operationId": "getPost", "arguments": {"postId": "p1"}}
    )
    assert not result.is_error
    assert route.called


async def test_an_unknown_tool_answers_the_closest_names_and_how_to_find_one():
    result = await _call("list_postz", {})
    assert result.is_error
    assert "Did you mean: list_posts" in _text(result)
    assert "search_operations" in _text(result)


@pytest.fixture
def _valid_key(monkeypatch):
    async def verify(_candidate, **_kwargs):
        return auth.Verification.VALID

    monkeypatch.setattr(auth, "verify_late_api_key", verify)
    monkeypatch.setattr(auth, "_VERIFIED_AT", OrderedDict())


@asynccontextmanager
async def _http():
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as http,
    ):
        yield http


async def _rpc(http, query: str, method: str, params: dict) -> dict:
    response = await http.post(
        f"/v2/mcp{query}",
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        headers=HEADERS,
    )
    data = [line for line in response.text.splitlines() if line.startswith("data: ")]
    return json.loads(data[-1].removeprefix("data: "))


async def _list(http, query: str, cursor: str | None = None) -> dict:
    return await _rpc(http, query, "tools/list", {"cursor": cursor} if cursor else {})


async def _instructions(http, query: str) -> str:
    body = await _rpc(
        http,
        query,
        "initialize",
        {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "holo-test", "version": "1"},
        },
    )
    return body["result"]["instructions"]


@pytest.mark.usefixtures("_valid_key")
async def test_tools_query_lists_the_named_operations_with_search_and_call():
    async with _http() as http:
        body = await _list(http, "?tools=update_post,list_posts")
    assert [tool["name"] for tool in body["result"]["tools"]] == [
        "update_post",
        "list_posts",
        "search_operations",
        "call_operation",
    ]


@pytest.mark.usefixtures("_valid_key")
async def test_tools_query_takes_operation_ids_as_well_as_tool_names():
    async with _http() as http:
        body = await _list(http, "?tools=listAdAccounts,listAdAccountCampaigns,list_ad_accounts")
    tools = {tool["name"]: tool for tool in body["result"]["tools"]}
    assert list(tools) == [
        "list_ad_accounts",
        "list_ad_account_campaigns",
        "search_operations",
        "call_operation",
    ]
    assert tools["list_ad_accounts"]["inputSchema"]["type"] == "object"
    assert tools["list_ad_accounts"]["annotations"]["readOnlyHint"] is True
    assert tools["list_ad_accounts"]["annotations"]["destructiveHint"] is False


@pytest.mark.usefixtures("_valid_key")
async def test_tools_query_skips_an_unknown_name_and_says_so_in_the_instructions():
    async with _http() as http:
        body = await _list(http, "?tools=list_postz,listPosts")
        instructions = await _instructions(http, "?tools=list_postz,listPosts")
    assert [tool["name"] for tool in body["result"]["tools"]] == [
        "list_posts",
        "search_operations",
        "call_operation",
    ]
    assert "skipped: list_postz (unknown, closest: list_posts" in instructions


@pytest.mark.usefixtures("_valid_key")
async def test_tools_query_without_problems_keeps_the_instructions():
    async with _http() as http:
        instructions = await _instructions(http, "?tools=listPosts")
    assert instructions == server.INSTRUCTIONS


@pytest.mark.usefixtures("_valid_key")
async def test_tools_query_lists_at_most_the_cap_and_names_the_rest():
    names = list(SPEC.operations)[: MAX_NAMED_TOOLS + 2]
    query = "?tools=" + ",".join(names)
    async with _http() as http:
        body = await _list(http, query)
        instructions = await _instructions(http, query)
    assert len(body["result"]["tools"]) == MAX_NAMED_TOOLS + 2
    assert f"over the limit of {MAX_NAMED_TOOLS}" in instructions
    assert tool_name(names[-1]) in instructions


@pytest.mark.usefixtures("_valid_key")
async def test_tools_all_lists_every_operation_across_pages():
    names: list[str] = []
    pages = 0
    cursor = None
    async with _http() as http:
        while True:
            result = (await _list(http, "?tools=all", cursor))["result"]
            names += [tool["name"] for tool in result["tools"]]
            pages += 1
            cursor = result.get("nextCursor")
            if not cursor:
                break
    assert len(names) == len(set(names))
    assert {"update_post", "list_posts", "docs_search"} <= set(names)
    assert len(names) > len(SPEC.operations)
    assert pages == -(-len(names) // TOOLS_PAGE_SIZE)
