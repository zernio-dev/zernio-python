"""Tells an agent how to get past the card gate (402 PAYMENT_REQUIRED), so it hands the user a link instead of giving up.

831 MCP users hit a 402 in two weeks (most on connect_get_connect_url and
profiles_create) and kept retrying: the tool error said only "Add a payment
method to connect more than 2 accounts." and dropped the API's `dashboard_url`
and `next_action`, the call that gives the user a card link.
"""

from typing import Any

from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from mcp.types import CallToolRequestParams

from late.client.exceptions import LateAPIError

SETUP_LINK_TOOL = "treasury_create_payment_method_setup_link"


def _next_step(action: dict[str, Any], dashboard_url: str | None, setup_link_tool: str | None) -> str | None:
    kind = action.get("type")
    if kind == "create_setup_link" and setup_link_tool is None:
        # A server without the setup-link tool (ChatGPT) hands over the dashboard link instead.
        kind = "open_dashboard"
    if kind == "create_setup_link":
        fallback = f" If you cannot call it, give the user this link: {dashboard_url}" if dashboard_url else ""
        return (
            f"Do not retry yet. Call {setup_link_tool} and give the user the url it returns to add a card; "
            f"never fill in a card form yourself. Retry once the card is saved.{fallback}"
        )
    if kind == "open_dashboard":
        url = action.get("url") or dashboard_url
        return f"Do not retry yet. Give the user this link: {url} Retry once they have done what it asks." if url else None
    if kind == "ask_billing_manager":
        return (
            "Do not retry. Only the workspace owner or a billing admin can fix this: "
            "tell the user to ask them, then try again."
        )
    return None


def payment_required_message(error: LateAPIError, *, setup_link_tool: str | None = SETUP_LINK_TOOL) -> str | None:
    """The tool error for a 402 that carries a way forward; None for any other error.

    `setup_link_tool` is the tool that gives the user a card link, None on a server without it.
    """
    if error.status_code != 402:
        return None
    body = error.details
    dashboard_url = body.get("dashboard_url") if isinstance(body.get("dashboard_url"), str) else None
    action = body.get("next_action")
    step = _next_step(action, dashboard_url, setup_link_tool) if isinstance(action, dict) else None
    if step is None and dashboard_url:
        step = f"Do not retry yet. Give the user this link: {dashboard_url} Retry once they have done what it asks."
    if step is None:
        return None
    return f"Error: {LateAPIError.__str__(error).rstrip('.')}. {step}"


class PaymentRequiredGuidanceMiddleware(Middleware):
    def __init__(self, *, setup_link_tool: str | None = SETUP_LINK_TOOL) -> None:
        self.setup_link_tool = setup_link_tool

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        try:
            return await call_next(context)
        except ToolError as exc:
            refusal = exc.__cause__
            message = payment_required_message(refusal, setup_link_tool=self.setup_link_tool) if isinstance(refusal, LateAPIError) else None
            if message is None:
                raise
            raise ToolError(message) from refusal
