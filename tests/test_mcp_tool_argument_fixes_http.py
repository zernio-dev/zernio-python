"""The argument fixes hold through the hosted HTTP app, with every middleware it adds."""

import json
from collections import OrderedDict
from contextlib import asynccontextmanager

import httpx
import pytest
import respx

from late.mcp import auth
from late.mcp.http_server import build_app

pytestmark = pytest.mark.anyio

API = "https://api.test.com"
ACCOUNT_ID = "65f0c1a2b3c4d5e6f7a8b9c0"
HEADERS = {
    "Accept": "application/json, text/event-stream",
    "Authorization": "Bearer valid-test-key",
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def _valid_key(monkeypatch):
    async def verify(_candidate, **_kwargs):
        return auth.Verification.VALID

    monkeypatch.setattr(auth, "verify_late_api_key", verify)
    monkeypatch.setattr(auth, "_VERIFIED_AT", OrderedDict())
    monkeypatch.setenv("ZERNIO_BASE_URL", API)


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


async def call_tool(name: str, arguments: dict) -> dict:
    async with mcp_client() as client:
        response = await client.post(
            "/mcp",
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": name, "arguments": arguments},
            },
            headers=HEADERS,
        )
    assert response.status_code == 200
    data = [line for line in response.text.splitlines() if line.startswith("data: ")]
    return json.loads(data[-1].removeprefix("data: "))["result"]


@respx.mock
async def test_call_tool_with_string_arguments_and_aliases_over_http() -> None:
    posts = respx.get(f"{API}/v1/posts").mock(
        return_value=httpx.Response(200, json={"posts": [], "pagination": {}})
    )

    result = await call_tool(
        "call_tool",
        {
            "name": "posts_list",
            "arguments": json.dumps({"accountId": ACCOUNT_ID, "since": "2026-12-01"}),
        },
    )

    assert result["isError"] is False, result
    params = posts.calls.last.request.url.params
    assert params["accountId"] == ACCOUNT_ID
    assert params["fromDate"] == "2026-12-01"


@respx.mock
async def test_accounts_get_by_id_over_http() -> None:
    respx.get(f"{API}/v1/accounts/{ACCOUNT_ID}").mock(
        return_value=httpx.Response(
            200,
            json={
                "account": {
                    "_id": ACCOUNT_ID,
                    "platform": "instagram",
                    "username": "acme",
                }
            },
        )
    )

    result = await call_tool("accounts_get", {"accountId": ACCOUNT_ID})

    assert result["isError"] is False, result
    assert (
        result["content"][0]["text"]
        == f"Platform: instagram\nUsername: acme\nID: {ACCOUNT_ID}"
    )


async def test_unknown_tool_over_http_suggests_did_you_mean() -> None:
    result = await call_tool("call_tool", {"name": "posts_lst", "arguments": {}})

    assert result["isError"] is True
    assert result["content"][0]["text"].startswith(
        "Unknown tool 'posts_lst'. Did you mean: posts_list, "
    )
