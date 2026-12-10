from __future__ import annotations

import logging
from dataclasses import replace
from typing import TYPE_CHECKING

from fastmcp import FastMCP

from late.mcp.auth import build_auth_provider
from late.mcp.chatgpt_tools import (
    ADDS,
    OVERWRITES,
    OVERWRITES_IN_PUBLIC,
    REACHES_OUT,
)
from late.mcp.hubspot import RefuseHubSpotMiddleware
from late.mcp.middleware import (
    ArgumentNamesMiddleware,
    MissingScopeMiddleware,
    RateLimitGuidanceMiddleware,
    WellFormedOutputMiddleware,
    WellFormedOutputTransform,
)
from late.mcp.token_access import HideUnreachableToolsMiddleware
from late.mcp.v2.chatgpt_limits import GUARD_READS, LimitedOperationTool
from late.mcp.v2.chatgpt_shaped import SHAPED_OPERATIONS, register_shaped_tools
from late.mcp.v2.server import (
    Executor,
    annotations_of,
    describe,
    group_reads,
    is_read_only,
    v2_spec,
)
from late.mcp.v2.spec import SNAPSHOT_SOURCE, index_spec, read_snapshot

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

    from mcp.types import ToolAnnotations

    from late.mcp.v2.spec import JsonObject, LoadedSpec, Operation

CHATGPT_OPERATIONS = (
    "listConversationMessages",
    "listPostComments",
    "listConversations",
    "listCommentedPosts",
    "listAutomationRuns",
    "getAccountHealth",
    "getConversation",
    "getAutomation",
    "listReviews",
    "getInsightsMetrics",
    "listAccountPosts",
    "listProfiles",
    "listAccountHealth",
    "queryMetaAds",
    "getWhatsAppAccount",
    "listFormLeads",
    "listBroadcastRecipients",
    "listAdAccountCampaigns",
    "getAd",
    "listAutomations",
    "listAdAccountAds",
    "getGoogleBusinessLocation",
    "getAdMetrics",
    "listAdAccounts",
    "getPostMetrics",
    "getAdSet",
    "getAccountRelationship",
    "getAccountMetrics",
    "listWhatsAppTemplates",
    "listContacts",
    "listLeads",
    "getBroadcast",
    "getCampaign",
    "listAccountStories",
    "getAdAccountMetrics",
    "getPublishingLimits",
    "listMentions",
    "listQueues",
    "getCreative",
    "listPhoneNumbers",
    "listAccountLeadForms",
    "getAdAccount",
    "getCampaignMetrics",
    "getProfileLookup",
    "searchAdAccountTargeting",
    "listAdAccountCreatives",
    "listEmailMessages",
    "searchMessages",
    "getContact",
    "listCalls",
    "listAdAccountAudiences",
    "listAdAccountInstagramIdentities",
    "getInboxMetrics",
    "listTrackingTags",
    "listBroadcasts",
    "listAdAccountKeywords",
    "listAccountInstagramPosts",
    "listAdAccountVideos",
    "getWhatsAppTemplate",
    "getAccount",
    "createAdReviewCheck",
    "getTrackingTagStats",
    "listAccountGroups",
    "listAdAccountImages",
    "getLeadForm",
    "getWhatsAppBusinessProfile",
    "getEmailThread",
    "getTrackingTag",
    "getAdUrlTags",
    "getGoogleBusinessVerifications",
    "listWhatsAppAccountEvents",
    "getAccountMention",
    "listAdAccountHighDemandPeriods",
    "getGoogleBusinessServices",
    "searchAdLibrary",
    "listSounds",
    "getEmailMessage",
    "listWhatsAppGroups",
    "sendMessage",
    "createCommentPrivateReply",
    "createComment",
    "createCommentReply",
    "createPostEdit",
    "sendBroadcast",
    "addBroadcastRecipients",
    "updateComment",
    "createMessageReaction",
    "createProfile",
    "createWhatsAppTemplate",
    "startAutomationRun",
    "createReviewReply",
    "createAdAccountAd",
    "updateCampaign",
    "deleteAccount",
    "createMetricReport",
    "deleteComment",
    "getJob",
    "getJobResult",
)

READS_SENT_AS_POST = frozenset({"createAdReviewCheck", "queryMetaAds"})

WRITE_EFFECTS: Mapping[str, Mapping[str, bool]] = {
    "sendMessage": REACHES_OUT,
    "createCommentPrivateReply": REACHES_OUT,
    "createComment": REACHES_OUT,
    "createCommentReply": REACHES_OUT,
    "createPostEdit": OVERWRITES_IN_PUBLIC,
    "sendBroadcast": REACHES_OUT,
    "addBroadcastRecipients": ADDS,
    "updateComment": OVERWRITES_IN_PUBLIC,
    "createMessageReaction": REACHES_OUT,
    "createProfile": ADDS,
    "createWhatsAppTemplate": ADDS,
    "startAutomationRun": OVERWRITES_IN_PUBLIC,
    "createReviewReply": OVERWRITES_IN_PUBLIC,
    "createAdAccountAd": OVERWRITES_IN_PUBLIC,
    "updateCampaign": OVERWRITES_IN_PUBLIC,
    "deleteAccount": OVERWRITES,
    "createMetricReport": OVERWRITES,
    "deleteComment": OVERWRITES_IN_PUBLIC,
}

DESCRIPTION_LEADS: Mapping[str, str] = {
    "sendMessage": (
        "Sends a message, as the user's own account, to a person outside it: in a "
        "conversation, or a new one with a recipient. Nothing billed per message: an "
        "SMS or RCS conversation or account is refused before anything is sent. Confirm the text and the recipient with the user before calling."
    ),
    "createCommentPrivateReply": (
        "Sends one private message, as the user's own account, to the person who "
        "commented on the user's post, in reply to that comment. Confirm the text "
        "with the user before calling."
    ),
    "startAutomationRun": (
        "Runs one of the user's active workflows once, for one conversation or "
        "contact on the workflow's account or, for a WhatsApp workflow, one phone "
        "number (starting a conversation with it if there is none). Its steps may "
        "message or call that person, or update the workflow's webhooks and CRM, "
        "so confirm with the user before calling."
    ),
    "createAdAccountAd": (
        "Spends the user's ad budget: anything the call does not create PAUSED "
        "(status, or campaignStatus / adSetStatus / adStatus) goes live and starts "
        "spending once the platform approves it. Confirm the ad account, budget, "
        "schedule, targeting and creative with the user before calling."
    ),
    "updateCampaign": (
        "Changes only the campaign's status: body takes status alone, and budget, "
        "bidding or any other field is refused before anything is sent. Resuming restarts spending the user's ad budget and pausing stops "
        "delivery. Confirm the campaign and the new status with the user before calling."
    ),
    "deleteAccount": (
        "Disconnects the social account: its analytics history is deleted at once, "
        "and after a 1-hour grace window the account and its scheduled posts are "
        "removed for good (reconnecting it at zernio.com within that hour restores "
        "them). Confirm the account with the user before calling."
    ),
}

LISTED_SUMMARIES: Mapping[str, str] = {
    "updateCampaign": "Pause or resume a campaign",
}

INSTRUCTIONS = (
    "Zernio schedules and publishes posts to the user's own connected social media accounts, "
    "reads and answers their inbox and comments, and reports how their posts, accounts and ads "
    "perform. Every tool acts only inside the signed-in user's Zernio workspace. Before creating "
    "a post, call list_social_accounts and pass the exact account_ids the user chose; if it is "
    "unclear which account they mean, ask. publish_post_now makes content public right away, so "
    "confirm the final text with the user before calling it. Times are ISO 8601; when a time has "
    "no UTC offset, pass the user's IANA timezone. When the user asks whether a text or media can "
    "go out on a platform, or whether it fits, call validate_post and report its result rather "
    "than answering from general knowledge. Lists answer pagination.nextCursor: pass it as cursor, "
    "with the same filters, for the next page. Long work answers a job at once; follow it with "
    "get_job."
)

logger = logging.getLogger(__name__)


def is_chatgpt_read(operation: Operation) -> bool:
    return is_read_only(operation) or operation.operation_id in READS_SENT_AS_POST


def chatgpt_scope(operation: Operation) -> tuple[str, ...]:
    scopes = operation.oauth_scopes
    if is_chatgpt_read(operation):
        read = next((scope for scope in scopes if scope.endswith(":read")), None)
        if read is not None:
            return (read,)
    return scopes[:1]


def scopes_of(operations: Iterable[Operation]) -> tuple[str, ...]:
    needed = dict.fromkeys(scope for op in operations for scope in chatgpt_scope(op))
    return tuple(
        scope
        for scope in needed
        if not (scope.endswith(":read") and scope.replace(":read", ":write") in needed)
    )


def security_meta(operations: tuple[Operation, ...]) -> JsonObject:
    return {
        "securitySchemes": [{"type": "oauth2", "scopes": list(scopes_of(operations))}]
    }


def chatgpt_annotations(operation: Operation) -> ToolAnnotations:
    generated = annotations_of(operation)
    if is_chatgpt_read(operation):
        return generated.model_copy(
            update={
                "read_only_hint": True,
                "destructive_hint": False,
                "idempotent_hint": True,
            }
        )
    return generated.model_copy(update=dict(WRITE_EFFECTS[operation.operation_id]))


def chatgpt_description(operation: Operation) -> str:
    lead = DESCRIPTION_LEADS.get(operation.operation_id)
    return f"{lead} {describe(operation)}" if lead else describe(operation)


def listed_summary(operation: Operation) -> Operation:
    summary = LISTED_SUMMARIES.get(operation.operation_id)
    return replace(operation, summary=summary) if summary else operation


def chatgpt_operation_tool(
    operation: Operation, executor: Executor
) -> LimitedOperationTool:
    listed = listed_summary(operation)
    reads = tuple(
        executor.spec.operations[read]
        for read in GUARD_READS.get(operation.operation_id, ())
        if read in executor.spec.operations
    )
    return (
        LimitedOperationTool.of(operation, executor)
        .narrowed()
        .model_copy(
            update={
                "description": chatgpt_description(listed),
                "annotations": chatgpt_annotations(listed),
                "meta": security_meta((operation, *reads)),
            }
        )
    )


def listed_operations(spec: LoadedSpec) -> list[Operation]:
    listed = []
    for operation_id in CHATGPT_OPERATIONS:
        operation = spec.operations.get(operation_id)
        if operation is None:
            logger.warning(
                "ChatGPT v2 operation %s is not in the spec from %s, not listed",
                operation_id,
                spec.source,
            )
            continue
        if not is_chatgpt_read(operation) and operation_id not in WRITE_EFFECTS:
            logger.warning(
                "ChatGPT v2 operation %s is a write without WRITE_EFFECTS in the spec "
                "from %s, not listed",
                operation_id,
                spec.source,
            )
            continue
        listed.append(operation)
    return listed


def chatgpt_scopes(spec: LoadedSpec) -> list[str]:
    shaped = [
        spec.operations[op]
        for ops in SHAPED_OPERATIONS.values()
        for op in ops
        if op in spec.operations
    ]
    operations = [*shaped, *listed_operations(spec)]
    return list(
        dict.fromkeys(scope for op in operations for scope in chatgpt_scope(op))
    )


def hide_unreachable_tools(
    *,
    operations_by_tool: Mapping[str, Sequence[Operation]],
    scopes_by_tool: Mapping[str, Sequence[str]],
) -> HideUnreachableToolsMiddleware:
    groups_by_tool = {}
    for name, operations in operations_by_tool.items():
        groups = {op.resource_group for op in operations if op.resource_group}
        if len(groups) == 1:
            groups_by_tool[name] = groups.pop()
    return HideUnreachableToolsMiddleware(
        scopes_by_tool=scopes_by_tool,
        groups_by_tool=groups_by_tool,
        key_only_tools=frozenset(
            name
            for name, operations in operations_by_tool.items()
            if any(op.api_key_only for op in operations)
        ),
        group_reads=frozenset(
            name
            for name, operations in operations_by_tool.items()
            if all(group_reads(op) for op in operations)
        ),
    )


def build_v2_chatgpt_server(spec: LoadedSpec) -> FastMCP:
    executor = Executor(spec)
    server = FastMCP(
        "Zernio",
        instructions=INSTRUCTIONS,
        version="2.0.0",
        website_url="https://zernio.com",
        auth=build_auth_provider(scopes=chatgpt_scopes(spec)),
    )
    scopes_by_tool: dict[str, tuple[str, ...]] = {}
    operations_by_tool: dict[str, list[Operation]] = {}
    shaped = register_shaped_tools(server, executor=executor, meta_of=security_meta)
    for name in shaped:
        operations = [spec.operations[op] for op in SHAPED_OPERATIONS[name]]
        scopes_by_tool[name] = scopes_of(operations)
        operations_by_tool[name] = operations
    for operation in listed_operations(spec):
        tool = chatgpt_operation_tool(operation, executor)
        server.add_tool(tool)
        scopes_by_tool[tool.name] = chatgpt_scope(operation)
        operations_by_tool[tool.name] = [operation]
    server.add_middleware(RefuseHubSpotMiddleware())
    server.add_middleware(WellFormedOutputMiddleware())
    server.add_middleware(RateLimitGuidanceMiddleware())
    server.add_middleware(MissingScopeMiddleware(scopes_by_tool=scopes_by_tool))
    server.add_middleware(
        hide_unreachable_tools(
            operations_by_tool=operations_by_tool, scopes_by_tool=scopes_by_tool
        )
    )
    server.add_middleware(ArgumentNamesMiddleware(camel_case_parameters=True))
    server.add_transform(WellFormedOutputTransform())
    return server


def build_default_chatgpt_server(spec: LoadedSpec) -> FastMCP:
    try:
        return build_v2_chatgpt_server(spec)
    except (LookupError, TypeError, AttributeError, ValueError) as exc:
        logger.warning(
            "v2 spec at %s cannot build the ChatGPT tools (%s), using the snapshot",
            spec.source,
            exc,
        )
    return build_v2_chatgpt_server(index_spec(read_snapshot(), source=SNAPSHOT_SOURCE))


v2_chatgpt_mcp = build_default_chatgpt_server(v2_spec)
