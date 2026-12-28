"""An id with a line break or another control character must be refused before
the request with an error that says what is wrong with the id, not httpx's
InvalidURL about a position in a URL the caller never sees."""

from __future__ import annotations

import httpx
import pytest
import respx
import sentry_sdk
from fastmcp import Client

from late import Late, LateValidationError
from late.mcp import chatgpt_server, http_server
from late.mcp.v2 import server as v2_server

API = "https://api.test.com"
POST_ID = "6b083789c8c3ec3c86d56cdd"


@pytest.fixture
def api():
    with respx.mock(assert_all_called=False) as router:
        yield router.route().mock(return_value=httpx.Response(200, json={}))


@pytest.fixture
def client() -> Late:
    return Late(api_key="test_api_key", base_url=API)


@pytest.mark.parametrize(
    ("post_id", "problem"),
    [
        (f"{POST_ID}\n", r"'\n' at position 24"),
        (f"{POST_ID}\r\n", r"'\r' at position 24"),
        ("\x00", r"'\x00' at position 0"),
        ("abc\x7f", r"'\x7f' at position 3"),
    ],
)
def test_the_error_names_the_character_and_its_place_in_the_id(
    client, api, post_id, problem
) -> None:
    with pytest.raises(LateValidationError) as caught:
        client.posts.get_post(post_id)

    assert f"An id in this call has {problem}." in str(caught.value)
    assert api.call_count == 0


async def test_the_async_client_refuses_it_too(client, api) -> None:
    with pytest.raises(LateValidationError, match="at position 24"):
        await client.posts.aget_post(f"{POST_ID}\n")

    assert api.call_count == 0


@pytest.mark.parametrize("post_id", [POST_ID, "id with spaces", "naïve-ț"])
def test_other_ids_are_still_sent(client, api, post_id) -> None:
    client.posts.get_post(post_id)

    assert api.call_count == 1


@pytest.mark.parametrize("tool", ["posts_get", "posts_get_post"])
async def test_the_mcp_tools_tell_the_agent_without_a_sentry_issue(
    monkeypatch, api, tool
) -> None:
    reported: list[BaseException] = []
    monkeypatch.setattr(sentry_sdk, "capture_exception", reported.append)
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", API)

    async with Client(http_server.mcp) as mcp_client:
        result = await mcp_client.call_tool(
            tool, {"post_id": f"{POST_ID}\n"}, raise_on_error=False
        )

    assert result.is_error
    assert r"An id in this call has '\n' at position 24." in result.content[0].text
    assert api.call_count == 0
    assert reported == []


async def test_the_chatgpt_server_refuses_it_too(monkeypatch, api) -> None:
    monkeypatch.setattr(chatgpt_server, "_bearer", lambda: "sk_test")

    async with Client(chatgpt_server.chatgpt_mcp) as mcp_client:
        result = await mcp_client.call_tool(
            "get_post", {"post_id": f"{POST_ID}\n"}, raise_on_error=False
        )

    assert result.is_error
    assert r"An id in this call has '\n' at position 24." in result.content[0].text
    assert api.call_count == 0


@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("get_post", {"postId": f"{POST_ID}\n"}),
        (
            "call_operation",
            {"operation_id": "getPost", "arguments": {"postId": f"{POST_ID}\n"}},
        ),
    ],
)
async def test_the_v2_tools_refuse_it_in_their_error_envelope(
    monkeypatch, api, tool, arguments
) -> None:
    reported: list[BaseException] = []
    monkeypatch.setattr(sentry_sdk, "capture_exception", reported.append)
    monkeypatch.setattr(v2_server, "caller_bearer", lambda: "sk_test")

    async with Client(http_server.v2_mcp) as mcp_client:
        result = await mcp_client.call_tool(tool, arguments, raise_on_error=False)

    assert result.is_error
    envelope = result.structured_content
    assert envelope["code"] == "invalid_arguments"
    assert envelope["param"] == "postId"
    assert r"An id in this call has '\n' at position 24." in envelope["message"]
    assert api.call_count == 0
    assert reported == []
