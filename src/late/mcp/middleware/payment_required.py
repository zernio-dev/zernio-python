"""Tells an agent how to get past a billing gate (402 PAYMENT_REQUIRED), so it hands the user a link instead of giving up.

831 MCP users hit a 402 in two weeks (most on connect_get_connect_url and
profiles_create) and kept retrying: the tool error said only "Add a payment
method to connect more than 2 accounts." and dropped the API's `dashboard_url`.
The v1 body is frozen, so the guidance comes from what it already carries:
`dashboard_url`, and `details.can_add_card` / `details.can_set_up` (false when
only the workspace owner or a billing admin can fix it).
"""

from typing import Any

from fastmcp.exceptions import ToolError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from mcp.types import CallToolRequestParams

from late.client.exceptions import LateAPIError

ASK_BILLING_MANAGER = (
    "Do not retry. Only the workspace owner or a billing admin can fix this: "
    "tell the user to ask them, then try again."
)


def _may_fix(body: dict[str, Any]) -> bool | None:
    details = body.get("details")
    if not isinstance(details, dict):
        return None
    for field in ("can_add_card", "can_set_up"):
        if isinstance(details.get(field), bool):
            return details[field]
    return None


def billing_step(*, may_fix: bool | None, dashboard_url: object) -> str | None:
    """What to do about a 402, or None when it names no way forward."""
    if may_fix is False:
        return ASK_BILLING_MANAGER
    if isinstance(dashboard_url, str) and dashboard_url:
        return (
            f"Do not retry yet. Give the user this link: {dashboard_url} "
            "Retry once they have done what it asks; never fill in a card form yourself."
        )
    return None


def payment_required_message(error: LateAPIError) -> str | None:
    """The tool error for a 402 that carries a way forward; None for any other error."""
    if error.status_code != 402:
        return None
    body = error.details
    step = billing_step(may_fix=_may_fix(body), dashboard_url=body.get("dashboard_url"))
    if step is None:
        return None
    return f"Error: {LateAPIError.__str__(error).rstrip('.')}. {step}"


class PaymentRequiredGuidanceMiddleware(Middleware):
    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        try:
            return await call_next(context)
        except ToolError as exc:
            refusal = exc.__cause__
            message = payment_required_message(refusal) if isinstance(refusal, LateAPIError) else None
            if message is None:
                raise
            raise ToolError(message) from refusal
