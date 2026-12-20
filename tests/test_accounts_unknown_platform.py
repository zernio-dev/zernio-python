"""Regression tests: MCP accounts listing tolerates unknown platforms.

GET /v1/accounts can return accounts for platforms added on the backend before
this SDK version's generated SocialAccount enum included them (for example,
`kit` or a future platform). The MCP listing and lookup helpers must return
those accounts with their raw platform string instead of failing the whole list
with a Pydantic ValidationError.
"""

from __future__ import annotations

import httpx
import pytest
import respx

from late import Late
from late.mcp import server as mcp_server

API = "https://api.test.com"


@pytest.fixture(autouse=True)
def _api_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", API)


def _page(accounts: list[dict], next_cursor: str | None = None) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "accounts": accounts,
            "hasAnalyticsAccess": False,
            "pagination": {"limit": 100, "nextCursor": next_cursor},
        },
    )


@respx.mock
def test_accounts_list_returns_kit_and_unknown_platforms_with_raw_string() -> None:
    respx.get(f"{API}/v1/accounts").mock(
        return_value=_page(
            [
                {
                    "_id": "acc_ig",
                    "platform": "instagram",
                    "profileId": "prof_1",
                    "username": "acme",
                    "isActive": True,
                },
                {
                    "_id": "acc_kit",
                    "platform": "kit",
                    "profileId": "prof_1",
                    "username": "acme-newsletter",
                    "displayName": "Acme Newsletter",
                    "isActive": True,
                },
                {
                    "_id": "acc_future",
                    "platform": "future_platform",
                    "profileId": "prof_1",
                    "username": "future-handle",
                    "isActive": True,
                },
                {
                    "_id": "acc_raw",
                    "platform": "BrandNewCRM",
                    "profileId": "prof_1",
                    "displayName": "Brand New CRM",
                    "isActive": True,
                },
            ]
        )
    )

    result = mcp_server.accounts_list()

    assert "validation error" not in result.lower()
    assert "Found 4 connected account(s):" in result
    assert "- instagram: acme (ID: acc_ig)" in result
    assert "- kit: acme-newsletter (ID: acc_kit)" in result
    assert "- future_platform: future-handle (ID: acc_future)" in result
    assert "- BrandNewCRM: Brand New CRM (ID: acc_raw)" in result


@respx.mock
def test_accounts_list_preserves_cursor_when_unknown_platform_present() -> None:
    respx.get(f"{API}/v1/accounts").mock(
        return_value=_page(
            [
                {
                    "_id": "acc_kit",
                    "platform": "kit",
                    "profileId": "prof_1",
                    "username": "acme-newsletter",
                    "isActive": True,
                }
            ],
            next_cursor="v1.next-page",
        )
    )

    result = mcp_server.accounts_list()

    assert "Showing 1 connected account(s):" in result
    assert "- kit: acme-newsletter (ID: acc_kit)" in result
    assert 'cursor="v1.next-page"' in result


@respx.mock
def test_accounts_get_returns_unknown_platform_account() -> None:
    respx.get(f"{API}/v1/accounts").mock(
        return_value=_page(
            [
                {
                    "_id": "acc_kit",
                    "platform": "kit",
                    "profileId": "prof_1",
                    "username": "acme-newsletter",
                    "isActive": True,
                }
            ]
        )
    )

    result = mcp_server.accounts_get(platform="kit")

    assert "Platform: kit" in result
    assert "Username: acme-newsletter" in result
    assert "ID: acc_kit" in result


@respx.mock
def test_no_account_message_tolerates_unknown_platform_on_profile() -> None:
    def respond(request: httpx.Request) -> httpx.Response:
        if request.url.params.get("platform") == "twitter":
            return _page([])
        return _page(
            [
                {
                    "_id": "acc_kit",
                    "platform": "kit",
                    "profileId": "prof_1",
                    "username": "acme-newsletter",
                    "isActive": True,
                },
                {
                    "_id": "acc_future",
                    "platform": "future_platform",
                    "profileId": "prof_1",
                    "username": "future-handle",
                    "isActive": True,
                },
            ]
        )

    respx.get(f"{API}/v1/accounts").mock(side_effect=respond)
    client = Late(api_key="test_api_key", base_url=API)

    with pytest.raises(mcp_server._NoAccountError) as exc_info:
        mcp_server._resolve_account(client, "twitter", profile_id="prof_1")

    assert "Available platforms: future_platform, kit." in str(exc_info.value)
