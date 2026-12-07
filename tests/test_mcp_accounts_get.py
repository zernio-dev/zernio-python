"""accounts_get accepts the account_id and profile_id its ambiguity message asks for."""

from __future__ import annotations

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.server import mcp

API = "https://api.test.com"


@pytest.fixture(autouse=True)
def _api_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", API)


def _instagram(account_id: str, username: str, profile_id: str = "prof_1") -> dict:
    return {
        "_id": account_id,
        "platform": "instagram",
        "username": username,
        "profileId": profile_id,
        "isActive": True,
    }


def _page(accounts: list[dict]) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "accounts": accounts,
            "hasAnalyticsAccess": False,
            "pagination": {"limit": 25, "nextCursor": None},
        },
    )


async def _text(arguments: dict) -> str:
    async with Client(mcp) as client:
        result = await client.call_tool("accounts_get", arguments)
    return result.content[0].text


@respx.mock
async def test_ambiguous_platform_lists_the_candidates_with_their_account_id() -> None:
    respx.get(f"{API}/v1/accounts").mock(
        return_value=_page(
            [_instagram("acc_1", "brand_a"), _instagram("acc_2", "brand_b")]
        )
    )

    text = await _text({"platform": "instagram"})

    assert "Pass account_id" in text
    assert "brand_a (account_id: acc_1)" in text
    assert "brand_b (account_id: acc_2)" in text


@respx.mock
async def test_account_id_returns_that_account() -> None:
    route = respx.get(f"{API}/v1/accounts/acc_2").mock(
        return_value=httpx.Response(
            200, json={"account": _instagram("acc_2", "brand_b")}
        )
    )

    text = await _text({"platform": "instagram", "account_id": "acc_2"})

    assert route.called
    assert text == "Platform: instagram\nUsername: brand_b\nID: acc_2"


@respx.mock
async def test_account_id_on_another_platform_is_refused() -> None:
    respx.get(f"{API}/v1/accounts/acc_9").mock(
        return_value=httpx.Response(
            200,
            json={"account": {**_instagram("acc_9", "brand_x"), "platform": "tiktok"}},
        )
    )

    text = await _text({"platform": "instagram", "account_id": "acc_9"})

    assert "Account acc_9 is a tiktok account, not instagram." in text


@respx.mock
async def test_profile_id_narrows_the_lookup_to_that_profile() -> None:
    route = respx.get(f"{API}/v1/accounts").mock(
        return_value=_page([_instagram("acc_2", "brand_b", profile_id="prof_2")])
    )

    text = await _text({"platform": "instagram", "profile_id": "prof_2"})

    assert route.calls.last.request.url.params["profileId"] == "prof_2"
    assert text == "Platform: instagram\nUsername: brand_b\nID: acc_2"
