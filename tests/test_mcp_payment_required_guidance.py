"""A 402 from a billing gate must tell the agent to hand the user the link that fixes it,
not just "Add a payment method": 831 MCP users hit it in two weeks and retried."""

from __future__ import annotations

import httpx
import pytest
import respx
from fastmcp import Client

from late.client.exceptions import LateAPIError
from late.mcp.middleware.payment_required import (
    ASK_BILLING_MANAGER,
    payment_required_message,
)
from late.mcp.server import mcp
from late.mcp.v2 import server as v2_server
from late.mcp.v2.chatgpt import v2_chatgpt_mcp

CONNECT = "https://api.test.com/v1/connect/instagram"
TOOL_ARGS = {"platform": "instagram", "profile_id": "507f1f77bcf86cd799439011"}
DASHBOARD_URL = "https://zernio.com/dashboard/billing?add_payment_method=1"
MESSAGE = "Add a payment method to connect more than 2 accounts."


def _refusal(*, can_add_card: bool | None = True, dashboard_url: str | None = DASHBOARD_URL) -> dict[str, object]:
    details: dict[str, object] = {"free_tier_account_limit": 2, "current_account_count": 2, "has_payment_method": False}
    if can_add_card is not None:
        details["can_add_card"] = can_add_card
    body: dict[str, object] = {
        "error": MESSAGE,
        "code": "PAYMENT_REQUIRED",
        "reason": "free_tier_exceeded",
        "documentation_url": "https://docs.zernio.com/pricing/payment-method-required",
        "details": details,
    }
    if dashboard_url is not None:
        body["dashboard_url"] = dashboard_url
    return body


@pytest.fixture(autouse=True)
def api_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", "https://api.test.com")


async def _tool_error_text(response: httpx.Response) -> str:
    with respx.mock:
        respx.get(url__startswith=CONNECT).mock(return_value=response)
        async with Client(mcp) as client:
            result = await client.call_tool(
                "call_tool",
                {"name": "connect_get_connect_url", "arguments": TOOL_ARGS},
                raise_on_error=False,
            )
    assert result.is_error
    return result.content[0].text


async def test_a_caller_who_may_add_cards_is_handed_the_dashboard_link() -> None:
    text = await _tool_error_text(httpx.Response(402, json=_refusal()))

    assert text.startswith(f"Error: [402] {MESSAGE} (code: PAYMENT_REQUIRED). Do not retry yet.")
    assert f"Give the user this link: {DASHBOARD_URL} Retry once they have done what it asks" in text
    assert "never fill in a card form yourself" in text


async def test_a_caller_who_cannot_add_cards_is_told_who_can() -> None:
    text = await _tool_error_text(httpx.Response(402, json=_refusal(can_add_card=False)))

    assert "Only the workspace owner or a billing admin can fix this" in text
    assert DASHBOARD_URL not in text


async def test_a_workspace_without_billing_tells_a_member_who_can() -> None:
    body = {
        "error": "Set up billing for this workspace first.",
        "code": "PAYMENT_REQUIRED",
        "reason": "workspace_billing_required",
        "details": {"workspace_id": "ws_1", "can_set_up": False},
    }

    text = await _tool_error_text(httpx.Response(402, json=body))

    assert "Only the workspace owner or a billing admin can fix this" in text


async def test_a_402_without_can_add_card_still_hands_over_the_dashboard_link() -> None:
    text = await _tool_error_text(httpx.Response(402, json=_refusal(can_add_card=None)))

    assert f"Give the user this link: {DASHBOARD_URL}" in text


async def test_other_api_errors_keep_their_message() -> None:
    text = await _tool_error_text(httpx.Response(403, json={"error": "Access denied"}))

    assert text == "Error: [403] Access denied"


def test_a_402_with_nothing_to_act_on_keeps_the_plain_error() -> None:
    assert payment_required_message(LateAPIError("Payment required", status_code=402, details={"error": "Payment required"})) is None


LINK_STEP = f"Do not retry yet. Give the user this link: {DASHBOARD_URL} "


async def _v2_error(monkeypatch, server, tool: str, details: dict[str, object]):
    monkeypatch.setattr(v2_server, "caller_bearer", lambda: "sk_test")
    refusal = {"code": "payment_required", "message": MESSAGE, "details": details}
    with respx.mock as router:
        router.route().mock(return_value=httpx.Response(402, json={"error": refusal}))
        async with Client(server) as client:
            result = await client.call_tool(tool, {}, raise_on_error=False)
    assert result.is_error
    return result


@pytest.mark.parametrize(
    "details",
    [
        {"dashboardUrl": DASHBOARD_URL, "canAddCard": True},
        {"dashboardUrl": DASHBOARD_URL},
        {
            "dashboardUrl": DASHBOARD_URL,
            "nextAction": {"type": "open_dashboard", "url": DASHBOARD_URL, "hint": ""},
        },
    ],
)
async def test_v2_hands_over_the_dashboard_link(monkeypatch, details) -> None:
    result = await _v2_error(monkeypatch, v2_server.v2_mcp, "list_posts", details)

    assert result.structured_content["next"].startswith(LINK_STEP)
    assert result.structured_content["details"] == details


@pytest.mark.parametrize(
    "details",
    [
        {"dashboardUrl": DASHBOARD_URL, "canAddCard": False},
        {
            "dashboardUrl": DASHBOARD_URL,
            "nextAction": {"type": "ask_billing_manager", "roles": [], "hint": ""},
        },
    ],
)
async def test_v2_says_who_can_fix_it_when_the_caller_cannot(
    monkeypatch, details
) -> None:
    result = await _v2_error(monkeypatch, v2_server.v2_mcp, "list_posts", details)

    assert result.structured_content["next"] == ASK_BILLING_MANAGER


async def test_v2_adds_no_step_to_a_402_that_names_none(monkeypatch) -> None:
    result = await _v2_error(monkeypatch, v2_server.v2_mcp, "list_posts", {})

    assert "next" not in result.structured_content


async def test_the_v2_chatgpt_server_hands_over_the_link_too(monkeypatch) -> None:
    result = await _v2_error(
        monkeypatch, v2_chatgpt_mcp, "list_posts", {"dashboardUrl": DASHBOARD_URL}
    )

    assert LINK_STEP in result.content[0].text
