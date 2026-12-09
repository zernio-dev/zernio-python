"""A 402 from the card gate must tell the agent to hand the user a card link,
not just "Add a payment method": 831 MCP users hit it in two weeks and retried."""

from __future__ import annotations

import httpx
import pytest
import respx
from fastmcp import Client

from late.client.exceptions import LateAPIError
from late.mcp.middleware.payment_required import payment_required_message
from late.mcp.server import mcp

CONNECT = "https://api.test.com/v1/connect/instagram"
TOOL_ARGS = {"platform": "instagram", "profile_id": "507f1f77bcf86cd799439011"}
DASHBOARD_URL = "https://zernio.com/dashboard/billing?add_payment_method=1"
MESSAGE = "Add a payment method to connect more than 2 accounts."


def _refusal(next_action: dict[str, object] | None, *, can_add_card: bool = True) -> dict[str, object]:
    body: dict[str, object] = {
        "error": MESSAGE,
        "code": "PAYMENT_REQUIRED",
        "reason": "free_tier_exceeded",
        "documentation_url": "https://docs.zernio.com/pricing/payment-method-required",
        "dashboard_url": DASHBOARD_URL,
        "details": {"free_tier_account_limit": 2, "current_account_count": 2, "has_payment_method": False, "can_add_card": can_add_card},
    }
    if next_action is not None:
        body["next_action"] = next_action
    return body


SETUP_LINK = {
    "type": "create_setup_link",
    "method": "POST",
    "path": "/v1/billing/payment-methods/setup-link",
    "hint": "Card needed for more accounts: POST setup-link, give user its url",
}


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


async def test_a_caller_who_may_add_cards_is_told_to_hand_over_the_setup_link() -> None:
    text = await _tool_error_text(httpx.Response(402, json=_refusal(SETUP_LINK)))

    assert text.startswith(f"Error: [402] {MESSAGE} (code: PAYMENT_REQUIRED). Do not retry yet.")
    assert "Call treasury_create_payment_method_setup_link and give the user the url it returns" in text
    assert DASHBOARD_URL in text


async def test_a_caller_who_cannot_add_cards_is_told_who_can() -> None:
    action = {"type": "ask_billing_manager", "roles": ["owner", "billing_admin"], "hint": "Ask them."}

    text = await _tool_error_text(httpx.Response(402, json=_refusal(action, can_add_card=False)))

    assert "Only the workspace owner or a billing admin can fix this" in text
    assert "treasury_create_payment_method_setup_link" not in text


async def test_a_workspace_admin_gets_the_dashboard_link() -> None:
    action = {"type": "open_dashboard", "url": DASHBOARD_URL, "hint": "Open dashboard_url."}

    text = await _tool_error_text(httpx.Response(402, json=_refusal(action)))

    assert f"Give the user this link: {DASHBOARD_URL} Retry once they have done what it asks." in text


async def test_a_402_from_an_api_without_next_action_still_hands_over_the_dashboard_link() -> None:
    text = await _tool_error_text(httpx.Response(402, json=_refusal(None)))

    assert f"Give the user this link: {DASHBOARD_URL}" in text


async def test_other_api_errors_keep_their_message() -> None:
    text = await _tool_error_text(httpx.Response(403, json={"error": "Access denied"}))

    assert text == "Error: [403] Access denied"


def test_a_402_with_nothing_to_act_on_keeps_the_plain_error() -> None:
    assert payment_required_message(LateAPIError("Payment required", status_code=402, details={"error": "Payment required"})) is None


def test_a_server_without_the_setup_link_tool_hands_over_the_dashboard_link() -> None:
    error = LateAPIError(MESSAGE, status_code=402, details=_refusal(SETUP_LINK))

    text = payment_required_message(error, setup_link_tool=None)

    assert text is not None
    assert f"Give the user this link: {DASHBOARD_URL} Retry once they have done what it asks." in text
    assert "treasury_create_payment_method_setup_link" not in text
