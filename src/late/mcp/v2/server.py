from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Annotated, Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token
from fastmcp.tools import Tool, ToolResult
from mcp.types import ToolAnnotations
from pydantic import Field, PrivateAttr

from late.mcp.api_reads import replaced_v1_reads
from late.mcp.apps import apps_enabled
from late.mcp.auth import build_auth_provider
from late.mcp.hubspot import (
    answer_hubspot_instructions,
    answer_instructions_per_caller,
)
from late.mcp.middleware import (
    ArgumentNamesMiddleware,
    FeedbackSourceMiddleware,
    ToolGuidanceMiddleware,
    WellFormedOutputMiddleware,
    WellFormedOutputTransform,
)
from late.mcp.middleware.feedback_source import with_feedback_source_in_body
from late.mcp.requested_tools import closest_names
from late.mcp.token_access import (
    HideUnreachableToolsMiddleware,
    allows_any_group,
    caller_access,
)
from late.mcp.v2.apps import APP_TOOLS, app_tool_names, register_v2_apps
from late.mcp.v2.execute import answer_of, body_of, prepare_request, send
from late.mcp.v2.help_tools import HELP_TOOLS, register_help_tools
from late.mcp.v2.hubspot import HUBSPOT_INSTRUCTIONS, hubspot_surface, hubspot_tools
from late.mcp.v2.input_schema import (
    InputSchemas,
    errors_without_input,
    problems_of,
    required_arguments,
    tool_name,
    top_level_arguments,
    with_body_fields_folded,
)
from late.mcp.v2.operation_tools import OperationToolsTransform
from late.mcp.v2.resources import register_resources
from late.mcp.v2.slim import Shape, agent_request, listed_with_agent_defaults
from late.mcp.v2.spec import (
    SNAPSHOT_SOURCE,
    JsonObject,
    LoadedSpec,
    Operation,
    index_spec,
    load_spec,
    read_snapshot,
)
from late.mcp.v2.structured import (
    EnvelopeError,
    StructuredErrorsMiddleware,
    structured_answer,
)
from late.mcp.v2.upload_fields import with_upload_fields

if TYPE_CHECKING:
    from collections.abc import Callable, Container, Sequence

    import httpx

    from late.mcp.middleware.tool_guidance import ExplicitTools
    from late.mcp.v2.execute import PreparedRequest

PINNED_OPERATIONS = (
    "listPosts",
    "getPost",
    "createPost",
    "deletePost",
    "validatePostJob",
    "createPostRetry",
    "listProfiles",
    "listAccounts",
    "getAccount",
    "listConversations",
    "listConversationMessages",
    "sendMessage",
    "listPostComments",
    "listCommentedPosts",
    "createCommentReply",
    "getPostMetrics",
    "getAccountMetrics",
    "getMetricsCatalog",
    "getJob",
    "getJobResult",
    "validateMedia",
    "createMediaUpload",
    "completeMediaUpload",
    "createMediaUploadLink",
    "getMediaUploadLink",
    "listManagedAdAccounts",
    "openManagedAdAccount",
    "getManagedAdBudget",
    "listCreatorCampaigns",
    "createCreatorCampaign",
    "inviteCreatorCampaignParticipant",
    "listImessageSenders",
    "orderImessageSender",
    "createImessageOptInLink",
    "listEmailMessages",
    "getEmailMessage",
    "sendEmailMessage",
    "replyToEmailMessage",
    "listWhatsAppTemplates",
    "createWhatsAppTemplate",
    "createBroadcast",
    "createFeedback",
)
SEARCH_OPERATIONS_TOOL = "search_operations"
CALL_OPERATION_TOOL = "call_operation"
FEEDBACK_OPERATION = "createFeedback"
FEEDBACK_TOOL = tool_name(FEEDBACK_OPERATION)
TOOLS_PAGE_SIZE = 100
CATALOG_OPERATION = "listOperations"
MAX_SEARCH_ROWS = 25
_SEARCH_ROW_FIELDS = ("operationId", "method", "path", "summary", "costClass")
_READ_METHODS = frozenset({"GET"})
_REPEATING_COST_CLASSES = frozenset({"send", "job"})
_IDEMPOTENT_METHODS = frozenset({"GET", "PUT", "DELETE"})
_VALIDATION_PATH_SUFFIX = "/validations"

INSTRUCTIONS = """
Zernio API v2: marketing infrastructure for products and agents: posting, DMs and comments inbox,
ads and managed Google Ads accounts (Ad Accounts by Zernio), analytics, white-label creator
campaigns, iMessage, email (Gmail, Outlook, IMAP), SMS/WhatsApp/calls and conversions, through
one API and MCP.

The listed tools are the most used operations. Every other operation is one search away:
call search_operations with a few words ("pause campaign", "whatsapp template"), then
call_operation with the operationId and its arguments. Arguments are the operation's path
and query parameters by name, plus `body` for the JSON request body.

Lists answer { data, pagination: { nextCursor, hasMore } }: pass nextCursor as `cursor`, with
the same filters, for the next page. Long work answers a job at once; follow it with get_job.
Writes that take idempotencyKey generate one when you send none; send the same key to retry
a write safely. The exception is starting an automation run: when its answer is lost, check
the automation's runs before starting again.

Conversion tracking: through call_operation, read the setup with listTrackingSites and
listForwardingRules (by profileId), and take the tag from getTrackingSite (install.snippet).
The required final step is a test event: createTrackingEvents with body { profileId,
testCode: "ZERNIO_TEST", mode: "sync", events: [{ eventName: "Purchase", eventTime,
eventId, actionSource: "web", user: { email, userAgent } }] }. No Meta test code is needed;
the setup is verified once each destination reports eventsSent 1, or TEST_MODE_UNSUPPORTED
under skipped for a platform without a test mode.

To attach a file you cannot upload yourself, call create_media_upload_link and give the person
its uploadUrl; read get_media_upload_link until its status is completed, then use the files' url
as media (a read right after the create can answer 404 once: retry). Read the files before expiresAt: the link is deleted soon after.

Creator campaigns (white-label): isolate each end user with one profile (createProfile with
externalId) and pass profileId on creator campaign operations. Set hostedJoinPage: false,
creatorPortalUrl and creatorReturnOrigins to host the creator experience in your own UI. Each
profile can also save its own brand payout card for creator payouts only (setupProfilePayoutCard
in embedded Stripe Elements or hosted mode, getProfilePayoutCard, deleteProfilePayoutCard), kept
separate from workspace billing cards. Call docs_search for "Add creator campaigns to your product"
for the full walkthrough.

docs_search answers from the Zernio docs; support_ask is a paid diagnosis that needs an API
key. When a call fails in a way that looks like a Zernio bug, or Zernio lacks something you
need, call create_feedback once with a type, a one-line summary, and the endpoint and
requestId when you have them. Never include credentials or customer data.
"""

logger = logging.getLogger(__name__)


def caller_bearer() -> str:
    try:
        token = get_access_token()
    except Exception:
        token = None
    if token is None or not token.token:
        raise EnvelopeError(
            {
                "status": 401,
                "code": "unauthenticated",
                "message": "Sign in to Zernio to use this tool.",
            }
        )
    return token.token


def describe(operation: Operation) -> str:
    lines = [operation.summary.rstrip(".") + "."]
    if operation.operation_id == "getPostMetrics":
        lines[0] = (
            "Read post metrics by id, daily for one post, or list by accountId or profileId. "
            "Across all profiles list only synced posts using syncStatus=synced by date "
            "or a metric sort like sort=likes-desc. For groupBy=dayOfWeek,hour, omit both."
        )
    if operation.pagination == "cursor":
        lines.append(
            "Paginated: pass pagination.nextCursor as cursor with the same filters."
        )
    if operation.cost_class == "job":
        lines.append("Answers a job at once; follow it with get_job.")
    lines.append(
        f"{operation.method} /v2{operation.path} (cost class {operation.cost_class})."
    )
    return " ".join(lines)


def is_read_only(operation: Operation) -> bool:
    return operation.method in _READ_METHODS or operation.path.endswith(
        _VALIDATION_PATH_SUFFIX
    )


def is_idempotent(operation: Operation) -> bool:
    if is_read_only(operation):
        return True
    return (
        operation.method in _IDEMPOTENT_METHODS
        and operation.cost_class not in _REPEATING_COST_CLASSES
    )


def annotations_of(operation: Operation) -> ToolAnnotations:
    reads = is_read_only(operation)
    return ToolAnnotations(
        title=operation.summary[:80],
        readOnlyHint=reads,
        destructiveHint=not reads,
        idempotentHint=is_idempotent(operation),
        openWorldHint=True,
    )


def oauth_meta(operation: Operation) -> JsonObject | None:
    if not operation.oauth_scopes:
        return None
    return {
        "securitySchemes": [{"type": "oauth2", "scopes": list(operation.oauth_scopes)}]
    }


class InvalidArgumentsError(EnvelopeError):
    def __init__(self, envelope: JsonObject, *, invalid_arguments: str) -> None:
        super().__init__(envelope)
        self.invalid_arguments = invalid_arguments


def _folded(name: str) -> str:
    return name.replace("_", "").lower()


class Executor:
    def __init__(self, spec: LoadedSpec) -> None:
        self.spec = spec
        self.schemas = InputSchemas(spec)
        self._by_name = {tool_name(op_id): op_id for op_id in spec.operations}
        self._by_folded: dict[str, str | None] = {}
        for op_id in spec.operations:
            folded = _folded(op_id)
            self._by_folded[folded] = None if folded in self._by_folded else op_id

    def resolve(self, name: str) -> Operation | None:
        """The operation by its id or tool name, ignoring case and underscores
        when that leaves only one."""
        operation_id = (
            name
            if name in self.spec.operations
            else self._by_name.get(name) or self._by_folded.get(_folded(name))
        )
        return self.spec.operations.get(operation_id) if operation_id else None

    def closest(self, name: str) -> list[str]:
        """Operations spelled like ``name`` that start with the same verb, so a
        read never suggests a delete."""
        guess = tool_name(name)
        verb = guess.split("_")[0]
        same_verb = [known for known in self._by_name if known.split("_")[0] == verb]
        return [self._by_name[found] for found in closest_names(guess, same_verb)]

    async def run(
        self,
        operation: Operation,
        arguments: JsonObject,
        *,
        shape: Shape | None = None,
    ) -> object:
        arguments = with_body_fields_folded(operation, arguments)
        arguments = with_upload_fields(operation, arguments)
        self.check(operation, arguments)
        request, response = await self._send(operation, arguments)
        return answer_of(response, request, shape=shape)

    def required_arguments(self, operation_id: str) -> list[str]:
        return required_arguments(self.schemas.schema(operation_id))

    def check(self, operation: Operation, arguments: JsonObject) -> None:
        errors = self.schemas.errors(operation.operation_id, arguments)
        if errors:
            raise InvalidArgumentsError(
                {
                    "code": "invalid_arguments",
                    "message": f"The arguments do not match {operation.operation_id}; nothing was sent.",
                    "issues": problems_of(errors),
                },
                invalid_arguments=errors_without_input(errors),
            )

    async def read(self, operation: Operation, arguments: JsonObject) -> object:
        self.check(operation, arguments)
        request, response = await self._send(operation, arguments)
        answer_of(response, request)
        return body_of(response)

    async def _send(
        self, operation: Operation, arguments: JsonObject
    ) -> tuple[PreparedRequest, httpx.Response]:
        request = prepare_request(operation, arguments)
        return request, await send(request, bearer=caller_bearer())


class OperationTool(Tool):
    _operation: Operation = PrivateAttr()
    _executor: Executor = PrivateAttr()

    @classmethod
    def of(cls, operation: Operation, executor: Executor) -> OperationTool:
        tool = cls(
            name=tool_name(operation.operation_id),
            description=describe(operation),
            parameters=listed_with_agent_defaults(
                operation.operation_id,
                executor.schemas.listed_schema(operation.operation_id),
            ),
            annotations=annotations_of(operation),
            meta=oauth_meta(operation),
        )
        tool._operation = operation
        tool._executor = executor
        return tool

    async def run(self, arguments: dict[str, Any]) -> ToolResult:
        sent, shape = agent_request(self._operation.operation_id, arguments)
        return structured_answer(
            await self._executor.run(self._operation, sent, shape=shape)
        )


def search_rows(
    body: object,
    *,
    known: Container[str],
    required: Callable[[str], list[str]],
    reachable: Callable[[object], bool] = lambda _operation_id: True,
) -> JsonObject:
    rows = body.get("data") if isinstance(body, dict) else None
    if not isinstance(rows, list):
        return {"data": []}
    compact = [
        _search_row(row, known=known, required=required)
        for row in rows
        if isinstance(row, dict) and reachable(row.get("operationId"))
    ]
    answer: JsonObject = {"data": compact[:MAX_SEARCH_ROWS]}
    if len(compact) > MAX_SEARCH_ROWS:
        answer["more"] = len(compact) - MAX_SEARCH_ROWS
        answer["next"] = "More operations match; search with more specific words."
    return answer


def _search_row(
    row: JsonObject, *, known: Container[str], required: Callable[[str], list[str]]
) -> JsonObject:
    compact = {name: row.get(name) for name in _SEARCH_ROW_FIELDS}
    operation_id = row.get("operationId")
    if operation_id not in known:
        compact["callable"] = False
    elif needed := required(str(operation_id)):
        compact["required"] = needed
    return compact


def group_reads(operation: Operation) -> bool:
    """Whether the API's group gate counts the operation as a read: a GET, a
    validation, or a POST whose v1 routes it lists as side-effect free."""
    return (
        operation.method in _READ_METHODS
        or operation.path.endswith(_VALIDATION_PATH_SUFFIX)
        or replaced_v1_reads(operation.replaces_v1)
    )


def caller_reaches_operation(spec: LoadedSpec) -> Callable[[object], bool]:
    """Whether the calling credential can call an operation, by operationId.

    Its OAuth scopes, its resource groups and key-only operations decide
    (late.mcp.token_access); an operation this server's spec copy lacks is kept:
    its row already says callable: false.
    """
    access = caller_access()
    if access.sees_everything:
        return lambda _operation_id: True

    def reachable(operation_id: object) -> bool:
        operation = spec.operations.get(operation_id) if isinstance(operation_id, str) else None
        if operation is None:
            return True
        return allows_any_group(
            access,
            scopes=operation.oauth_scopes,
            write=not is_read_only(operation),
            groups=operation.resource_groups,
            api_key_only=operation.api_key_only,
            group_write=not group_reads(operation),
        )

    return reachable


def feedback_labeller(spec: LoadedSpec) -> Callable[[JsonObject], JsonObject]:
    operation = spec.operations.get(FEEDBACK_OPERATION)
    if operation is None:
        return with_feedback_source_in_body

    def labelled(arguments: JsonObject) -> JsonObject:
        return with_feedback_source_in_body(
            with_body_fields_folded(operation, arguments)
        )

    return labelled


def instructions_with_skipped_tools(
    spec: LoadedSpec, operation_tools: OperationToolsTransform
) -> Callable[[str], str]:
    def instructions_of(default: str) -> str:
        notice = operation_tools.skipped_tools_notice(caller_reaches_operation(spec))
        return default if notice is None else f"{default}\n{notice}\n"

    return instructions_of


def install_middleware(
    server: FastMCP,
    *,
    operation_tools: OperationToolsTransform,
    labelled_feedback: Callable[[JsonObject], JsonObject],
    explicit_tools: ExplicitTools,
) -> None:
    server.add_middleware(WellFormedOutputMiddleware())
    server.add_middleware(StructuredErrorsMiddleware())
    server.add_middleware(ArgumentNamesMiddleware(camel_case_parameters=True))
    server.add_middleware(
        ToolGuidanceMiddleware(
            search_tool=SEARCH_OPERATIONS_TOOL,
            call_tool=CALL_OPERATION_TOOL,
            closest_tools=operation_tools.closest_tools,
            explicit_tools=explicit_tools,
        )
    )
    server.add_middleware(
        FeedbackSourceMiddleware(tool=FEEDBACK_TOOL, labelled=labelled_feedback)
    )
    answer_hubspot_instructions(server, HUBSPOT_INSTRUCTIONS)


def build_v2_server(spec: LoadedSpec) -> FastMCP:
    executor = Executor(spec)
    hubspot_names = hubspot_tools(spec)

    def explicit_tools() -> Sequence[str] | None:
        return hubspot_surface(hubspot_names)

    operation_tools = OperationToolsTransform(
        operations=spec.operations,
        tool_of=lambda operation: OperationTool.of(operation, executor),
        other_tools=(
            SEARCH_OPERATIONS_TOOL,
            CALL_OPERATION_TOOL,
            *HELP_TOOLS,
            *(APP_TOOLS if apps_enabled() else ()),
        ),
        always_listed=(SEARCH_OPERATIONS_TOOL, CALL_OPERATION_TOOL),
        explicit_tools=explicit_tools,
        app_tools=app_tool_names() if apps_enabled() else None,
    )
    server = FastMCP(
        "Zernio API v2",
        instructions=INSTRUCTIONS,
        version="2.0.0",
        website_url="https://zernio.com",
        auth=build_auth_provider(),
        transforms=[operation_tools, WellFormedOutputTransform()],
        list_page_size=TOOLS_PAGE_SIZE,
    )
    install_middleware(
        server,
        operation_tools=operation_tools,
        labelled_feedback=feedback_labeller(spec),
        explicit_tools=explicit_tools,
    )
    answer_instructions_per_caller(
        server, instructions_with_skipped_tools(spec, operation_tools)
    )
    # Every operation tool declares its x-oauth-scopes in securitySchemes; its
    # group and whether it is key-only come from the spec.
    server.add_middleware(
        HideUnreachableToolsMiddleware(
            groups_by_tool={
                tool_name(op.operation_id): op.resource_groups
                for op in spec.operations.values()
                if op.resource_groups
            },
            key_only_tools=frozenset(
                tool_name(op.operation_id) for op in spec.operations.values() if op.api_key_only
            ),
            group_reads=frozenset(
                tool_name(op.operation_id) for op in spec.operations.values() if group_reads(op)
            ),
        )
    )
    for operation_id in PINNED_OPERATIONS:
        operation = spec.operations.get(operation_id)
        if operation is None:
            logger.warning(
                "Pinned v2 operation %s is not in the spec from %s",
                operation_id,
                spec.source,
            )
            continue
        server.add_tool(OperationTool.of(operation, executor))

    @server.tool(
        name=SEARCH_OPERATIONS_TOOL,
        description=(
            "Find any Zernio API v2 operation by words in its name, summary, path or tag. "
            "Answers operationId, method, path, summary, costClass and the required arguments; "
            "run one with call_operation."
        ),
        annotations=ToolAnnotations(
            title="Search API operations",
            readOnlyHint=True,
            idempotentHint=True,
            openWorldHint=True,
        ),
    )
    async def search_operations(
        query: Annotated[
            str,
            Field(
                min_length=1,
                description="Words to look for, e.g. 'instagram story' or 'campaign status'.",
            ),
        ],
    ) -> ToolResult:
        catalog = spec.operations.get(CATALOG_OPERATION)
        if catalog is None:
            raise ToolError("The operation catalog is not in the loaded v2 spec.")
        request = prepare_request(catalog, {"q": query})
        response = await send(request, bearer=caller_bearer())
        answer_of(response, request)
        return structured_answer(
            search_rows(
                body_of(response),
                known=spec.operations,
                required=executor.required_arguments,
                reachable=caller_reaches_operation(spec),
            )
        )

    @server.tool(
        name=CALL_OPERATION_TOOL,
        description=(
            "Run any Zernio API v2 operation by operationId (from search_operations). arguments holds "
            "its path and query parameters by name and `body` for the JSON request body. Arguments are "
            "checked against the operation's schema first; a mismatch answers the issues and sends nothing."
        ),
        annotations=ToolAnnotations(
            title="Call an API operation",
            readOnlyHint=False,
            destructiveHint=True,
            openWorldHint=True,
        ),
    )
    async def call_operation(
        operation_id: Annotated[
            str,
            Field(
                min_length=1,
                description="operationId, e.g. listPosts (snake_case tool names work too).",
            ),
        ],
        arguments: Annotated[
            dict[str, Any] | None,
            Field(description="Path and query parameters by name, plus body."),
        ] = None,
    ) -> ToolResult:
        operation = executor.resolve(operation_id)
        if operation is None:
            closest = executor.closest(operation_id)
            suggestion = f"Closest: {', '.join(closest)}. " if closest else ""
            raise EnvelopeError(
                {
                    "code": "unknown_operation",
                    "message": f"Unknown operation {operation_id!r}: this server's copy "
                    "of the v2 spec does not have it.",
                    "param": "operationId",
                    "next": f"{suggestion}Find operations with search_operations; rows marked "
                    "callable: false are newer than this copy.",
                }
            )
        try:
            return structured_answer(await executor.run(operation, arguments or {}))
        except InvalidArgumentsError as exc:
            schema = executor.schemas.schema(operation.operation_id)
            raise InvalidArgumentsError(
                {**exc.envelope, "arguments": top_level_arguments(schema)},
                invalid_arguments=exc.invalid_arguments,
            ) from exc

    register_help_tools(server, spec=spec, bearer=lambda: caller_bearer())
    register_resources(server)
    register_v2_apps(server, spec)
    return server


def _build_default_server() -> tuple[FastMCP, LoadedSpec]:
    spec = load_spec()
    try:
        return build_v2_server(spec), spec
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        logger.warning(
            "v2 spec at %s cannot build the tools (%s), using the snapshot",
            spec.source,
            exc,
        )
    snapshot = index_spec(read_snapshot(), source=SNAPSHOT_SOURCE)
    return build_v2_server(snapshot), snapshot


def log_spec_source() -> None:
    logger.info("v2 MCP tools built from the spec at %s", v2_spec_source)


v2_mcp, v2_spec = _build_default_server()
v2_spec_source = v2_spec.source
