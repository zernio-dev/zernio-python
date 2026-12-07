"""Drafts save before any account is connected; other modes say how to connect one."""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.server import mcp

API = "https://api.test.com"
CONNECT_URL = "https://zernio.com/dashboard/connections"
DRAFT_RESPONSE = {
    "post": {"_id": "post_1", "content": "hi", "status": "draft", "platforms": []},
    "message": "Draft saved successfully",
}


@pytest.fixture(autouse=True)
def _api_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", API)


def _page(accounts: list[dict]) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "accounts": accounts,
            "hasAnalyticsAccess": False,
            "pagination": {"limit": 25, "nextCursor": None},
        },
    )


def _twitter(account_id: str) -> dict:
    return {
        "_id": account_id,
        "platform": "twitter",
        "username": "acme",
        "profileId": "prof_1",
        "isActive": True,
    }


def _only_twitter(*twitter_ids: str):
    """Workspace with the given twitter accounts and nothing on any other platform."""

    def respond(request: httpx.Request) -> httpx.Response:
        if request.url.params.get("platform") == "twitter":
            return _page([_twitter(i) for i in twitter_ids])
        return _page([])

    return respond


async def _text(tool: str, arguments: dict) -> str:
    async with Client(mcp) as client:
        result = await client.call_tool(tool, arguments)
    return result.content[0].text


def _body(route: respx.Route) -> dict:
    return json.loads(route.calls.last.request.content)


@respx.mock
async def test_posts_create_draft_saves_with_no_platform_when_none_is_connected() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_page([]))
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json=DRAFT_RESPONSE)
    )

    text = await _text(
        "posts_create", {"content": "hi", "platform": "LinkedIn", "is_draft": True}
    )

    assert create.call_count == 1
    body = _body(create)
    assert body["platforms"] == []
    assert body["isDraft"] is True
    assert "profileId" not in body
    assert text.startswith("📝 Draft saved\nPost ID: post_1")
    assert "Not on the draft yet: linkedin" in text
    assert CONNECT_URL in text
    assert "connect_get_connect_url (platform=linkedin" in text


@respx.mock
async def test_posts_create_draft_files_the_platformless_draft_under_the_profile() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_page([]))
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json=DRAFT_RESPONSE)
    )

    await _text(
        "posts_create",
        {"content": "hi", "platform": "linkedin", "profile_id": "prof_9", "is_draft": True},
    )

    assert _body(create)["profileId"] == "prof_9"


@respx.mock
async def test_posts_create_without_draft_still_fails_and_says_how_to_connect() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_page([]))
    create = respx.post(f"{API}/v1/posts")

    text = await _text("posts_publish_now", {"content": "hi", "platform": "linkedin"})

    assert create.call_count == 0
    assert text.startswith("❌ No linkedin account connected.")
    assert CONNECT_URL in text
    assert "posts_create with is_draft=true" in text


@respx.mock
async def test_cross_post_draft_keeps_connected_platforms_and_names_the_rest() -> None:
    respx.get(f"{API}/v1/accounts").mock(side_effect=_only_twitter("acc_tw"))
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json=DRAFT_RESPONSE)
    )

    text = await _text(
        "posts_cross_post",
        {
            "content": "hi",
            "platforms": "twitter,linkedin,bluesky",
            "profile_id": "prof_9",
            "is_draft": True,
        },
    )

    body = _body(create)
    assert body["platforms"] == [{"platform": "twitter", "accountId": "acc_tw"}]
    # profileId only files drafts with no platforms.
    assert "profileId" not in body
    assert text.startswith("📝 Draft saved for: twitter\n")
    assert "Not on the draft yet: linkedin, bluesky" in text
    assert CONNECT_URL in text


@respx.mock
async def test_cross_post_draft_with_nothing_connected_saves_with_no_platforms() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_page([]))
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json=DRAFT_RESPONSE)
    )

    text = await _text(
        "posts_cross_post",
        {"content": "hi", "platforms": "twitter,linkedin", "profile_id": "prof_9", "is_draft": True},
    )

    body = _body(create)
    assert body["platforms"] == []
    assert body["profileId"] == "prof_9"
    assert text.startswith("📝 Draft saved\nPost ID: post_1")
    assert "Not on the draft yet: twitter, linkedin" in text


@respx.mock
async def test_cross_post_draft_still_stops_on_an_ambiguous_account() -> None:
    respx.get(f"{API}/v1/accounts").mock(side_effect=_only_twitter("acc_a", "acc_b"))
    create = respx.post(f"{API}/v1/posts")

    text = await _text(
        "posts_cross_post",
        {"content": "hi", "platforms": "twitter,linkedin", "is_draft": True},
    )

    assert create.call_count == 0
    assert "Multiple twitter accounts available" in text
    assert "is_draft=true" not in text


@respx.mock
async def test_cross_post_scheduled_fails_with_connect_steps_and_draft_option() -> None:
    respx.get(f"{API}/v1/accounts").mock(side_effect=_only_twitter("acc_tw"))
    create = respx.post(f"{API}/v1/posts")

    text = await _text(
        "posts_cross_post", {"content": "hi", "platforms": "twitter,linkedin"}
    )

    assert create.call_count == 0
    assert "linkedin: No linkedin account connected." in text
    assert CONNECT_URL in text
    assert "posts_cross_post with is_draft=true" in text


@respx.mock
async def test_accounts_list_with_nothing_connected_links_the_connect_page() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_page([]))

    text = await _text("accounts_list", {})

    assert text.startswith("No accounts connected.")
    assert CONNECT_URL in text
    assert "connect_get_connect_url" in text


@respx.mock
async def test_cross_post_scheduled_does_not_offer_a_draft_that_would_also_fail() -> None:
    respx.get(f"{API}/v1/accounts").mock(side_effect=_only_twitter("acc_a", "acc_b"))

    text = await _text(
        "posts_cross_post", {"content": "hi", "platforms": "twitter,linkedin"}
    )

    assert "Multiple twitter accounts available" in text
    assert "linkedin: No linkedin account connected." in text
    assert "is_draft=true" not in text


@respx.mock
async def test_draft_for_an_unknown_platform_name_fails_instead_of_saving_platformless() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_page([]))
    create = respx.post(f"{API}/v1/posts")

    text = await _text("posts_create", {"content": "hi", "platform": "x", "is_draft": True})

    assert create.call_count == 0
    assert text.startswith("❌ No x account found, and x is not a platform posts can target.")
    assert "twitter" in text
    assert "connect_get_connect_url" not in text


@respx.mock
async def test_connect_hint_reuses_the_profile_the_caller_passed() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_page([]))
    respx.post(f"{API}/v1/posts").mock(return_value=httpx.Response(201, json=DRAFT_RESPONSE))

    text = await _text(
        "posts_create",
        {"content": "hi", "platform": "linkedin", "profile_id": "prof_9", "is_draft": True},
    )

    assert "connect_get_connect_url (platform=linkedin, profile_id=prof_9;" in text
