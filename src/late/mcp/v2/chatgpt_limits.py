from __future__ import annotations

from typing import TYPE_CHECKING, Any

from fastmcp.exceptions import ToolError

from late.mcp.v2.input_schema import with_body_fields_folded
from late.mcp.v2.server import OperationTool

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Mapping

    from fastmcp.tools import ToolResult

    from late.mcp.v2.server import Executor
    from late.mcp.v2.spec import JsonObject

PAID_PER_MESSAGE_PLATFORMS = frozenset({"sms", "rcs"})
PAID_PER_MESSAGE_FIELDS = ("mediaUrls", "sendAt", "rcs")
UNPAID_IMESSAGE_CHANNELS = ("imessage", "whatsapp")
CAMPAIGN_FIELDS = frozenset({"status"})

SEND_MESSAGE_FIELD_DESCRIPTIONS: Mapping[str, str] = {
    "accountId": (
        "With to or toUsername: the account that sends. WhatsApp, iMessage, X, "
        "Bluesky, Slack, Gmail, Outlook and IMAP accounts can start a conversation. "
        "SMS and RCS accounts are refused here."
    ),
    "to": (
        "With accountId: the recipient. A phone number in international format "
        "(WhatsApp, iMessage), an email address (Gmail, Outlook, IMAP, iMessage), "
        "a Slack member id or an X user id."
    ),
    "channel": "iMessage only: imessage or whatsapp. SMS and RCS are refused here.",
}

NOT_SENT = "Nothing was sent."
STAGE_ONLY = "true stores the status change as a staged change instead of sending it."


def body_of_arguments(arguments: JsonObject) -> JsonObject:
    body = arguments.get("body")
    return body if isinstance(body, dict) else {}


def with_body(schema: JsonObject, body: JsonObject) -> JsonObject:
    return {**schema, "properties": {**schema["properties"], "body": body}}


def narrowed_send_message(schema: JsonObject) -> JsonObject:
    body = schema["properties"]["body"]
    fields = {
        name: field
        for name, field in body["properties"].items()
        if name not in PAID_PER_MESSAGE_FIELDS
    }
    for name, description in SEND_MESSAGE_FIELD_DESCRIPTIONS.items():
        if name in fields:
            fields[name] = {**fields[name], "description": description}
    if "channel" in fields:
        fields["channel"] = {
            **fields["channel"],
            "enum": list(UNPAID_IMESSAGE_CHANNELS),
        }
    return with_body(schema, {**body, "properties": fields})


def narrowed_update_campaign(schema: JsonObject) -> JsonObject:
    body = schema["properties"]["body"]
    fields = {name: body["properties"][name] for name in CAMPAIGN_FIELDS}
    narrowed = with_body(
        schema, {**body, "properties": fields, "required": sorted(fields)}
    )
    stage = narrowed["properties"].get("stage")
    if not isinstance(stage, dict):
        return narrowed
    properties = {
        **narrowed["properties"],
        "stage": {**stage, "description": STAGE_ONLY},
    }
    return {**narrowed, "properties": properties}


async def sending_platform(executor: Executor, body: JsonObject) -> str | None:
    if body.get("conversationId") and body.get("accountId"):
        raise ToolError(
            "Pass conversationId to reply, or accountId with a recipient to start a "
            f"conversation, not both. {NOT_SENT}"
        )
    if body.get("conversationId"):
        operation_id, key = "getConversation", "conversationId"
    elif body.get("accountId"):
        operation_id, key = "getAccount", "accountId"
    else:
        return None
    found = await executor.read(
        executor.spec.operations[operation_id], {key: body[key]}
    )
    platform = found.get("platform") if isinstance(found, dict) else None
    if not isinstance(platform, str):
        raise ToolError(
            f"Zernio did not say which platform {key} {body[key]} is on. {NOT_SENT}"
        )
    return platform.lower()


async def refuse_paid_message(executor: Executor, arguments: JsonObject) -> None:
    body = body_of_arguments(arguments)
    paid_fields = [name for name in PAID_PER_MESSAGE_FIELDS if name in body]
    if paid_fields:
        raise ToolError(
            f"{', '.join(paid_fields)} only apply to SMS and RCS, which are billed per "
            f"message and not sent from ChatGPT. {NOT_SENT}"
        )
    channel = body.get("channel")
    if channel is not None and channel not in UNPAID_IMESSAGE_CHANNELS:
        raise ToolError(
            f"channel {channel!r} is not sent from ChatGPT: SMS and RCS are billed "
            f"per message. Use imessage or whatsapp. {NOT_SENT}"
        )
    platform = await sending_platform(executor, body)
    if platform in PAID_PER_MESSAGE_PLATFORMS:
        raise ToolError(
            f"This is an {platform.upper()} conversation or account. SMS and RCS are "
            "billed per message and are not sent from ChatGPT; the user can send it "
            f"at zernio.com. {NOT_SENT}"
        )


async def refuse_campaign_change_beyond_status(
    _executor: Executor, arguments: JsonObject
) -> None:
    body = body_of_arguments(arguments)
    beyond = sorted(set(body) - CAMPAIGN_FIELDS)
    if beyond:
        raise ToolError(
            f"update_campaign only pauses or resumes a campaign here; {', '.join(beyond)} "
            f"cannot be changed from ChatGPT (the user changes them at zernio.com). {NOT_SENT}"
        )
    if "status" not in body:
        raise ToolError(f"Pass body.status: active or paused. {NOT_SENT}")


NARROWED_SCHEMAS: Mapping[str, Callable[[JsonObject], JsonObject]] = {
    "sendMessage": narrowed_send_message,
    "updateCampaign": narrowed_update_campaign,
}

GUARD_READS: Mapping[str, tuple[str, ...]] = {
    "sendMessage": ("getConversation", "getAccount"),
}

CALL_GUARDS: Mapping[str, Callable[[Executor, JsonObject], Awaitable[None]]] = {
    "sendMessage": refuse_paid_message,
    "updateCampaign": refuse_campaign_change_beyond_status,
}


class LimitedOperationTool(OperationTool):
    async def run(self, arguments: dict[str, Any]) -> ToolResult:
        folded = with_body_fields_folded(self._operation, arguments)
        guard = CALL_GUARDS.get(self._operation.operation_id)
        if guard is not None:
            await guard(self._executor, folded)
        result = await super().run(folded)
        return result.model_copy(update={"structured_content": None})

    def narrowed(self) -> LimitedOperationTool:
        narrow = NARROWED_SCHEMAS.get(self._operation.operation_id)
        if narrow is None:
            return self
        return self.model_copy(update={"parameters": narrow(self.parameters)})
