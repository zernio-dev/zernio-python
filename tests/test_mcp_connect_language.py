"""Wire checks for the legacy MCP connect tool, including search dispatch."""

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.server import mcp

PROFILE = "507f1f77bcf86cd799439011"
CONNECT = "https://api.test.com/v1/connect/"


@pytest.fixture(autouse=True)
def api_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", "https://api.test.com")


async def connect(platform: str, **args: object) -> httpx.QueryParams:
    with respx.mock:
        endpoint = respx.get(url__startswith=CONNECT + platform).respond(200, json={})
        async with Client(mcp) as client:
            await client.call_tool(
                "call_tool",
                {
                    "name": "connect_get_connect_url",
                    "arguments": {"platform": platform, "profile_id": PROFILE, **args},
                },
            )
    assert endpoint.call_count == 1
    return endpoint.calls[0].request.url.params


@pytest.mark.parametrize("language", ["en", "es", "pt-BR"])
async def test_social_connect_omits_hosted_signup_language(language: str) -> None:
    params = await connect(
        "instagram", language=language, expected_username="studio", welcome=True
    )
    assert "language" not in params
    assert params["profileId"] == PROFILE
    assert params["expectedUsername"] == "studio"
    assert params["welcome"] == "true"


async def test_plain_connection_still_omits_language() -> None:
    assert "language" not in await connect("linkedin")


async def test_hosted_whatsapp_keeps_language() -> None:
    params = await connect("whatsapp", signup="hosted", language="pt-BR")
    assert params["language"] == "pt-BR"
    assert params["signup"] == "hosted"


async def test_whatsapp_language_does_not_opt_in_to_hosted_signup() -> None:
    params = await connect("whatsapp", language="es")
    assert params["language"] == "es"
    assert "signup" not in params


async def test_search_distinguishes_getting_a_link_from_connecting_an_account() -> None:
    async with Client(mcp) as client:
        result = await client.call_tool(
            "search_tools", {"query": "connect_get_connect_url"}
        )
    text = "\n".join(getattr(item, "text", "") for item in result.content)
    intro = text.split("### connect_get_connect_url\n", 1)[1].split("### ", 1)[0][:450]
    assert "language" in intro and "signup=hosted" in intro
    assert "authUrl" in intro and "accounts_list" in intro
