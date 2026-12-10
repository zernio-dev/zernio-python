from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Annotated

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult
from mcp.types import ToolAnnotations
from pydantic import Field

from late.client.exceptions import LateAPIError
from late.mcp.docs_search import docs_search_answer
from late.mcp.idempotency import same_arguments_key
from late.mcp.response_format import format_payload
from late.mcp.support_hints import (
    SUPPORT_NEEDS_API_KEY,
    SUPPORT_QUESTION_STILL_SUBMITTING,
    SUPPORT_TERMINAL_STATUSES,
)
from late.mcp.v2.execute import answer_text, body_of, prepare_request, send
from late.mcp.v2.input_schema import BODY_ARGUMENT, IDEMPOTENCY_ARGUMENT
from late.mcp.v2.resources import OVERVIEW
from late.mcp.v2.structured import structured_answer, text_answer, with_next_step

if TYPE_CHECKING:
    from collections.abc import Callable

    from fastmcp import FastMCP

    from late.mcp.v2.spec import JsonObject, LoadedSpec

DOCS_SEARCH_TOOL = "docs_search"
OVERVIEW_TOOL = "zernio_overview"
SUPPORT_ASK_TOOL = "support_ask"
HELP_TOOLS = (DOCS_SEARCH_TOOL, OVERVIEW_TOOL, SUPPORT_ASK_TOOL)
CREATE_SUPPORT_RUN = "createSupportRun"
GET_SUPPORT_RUN = "getSupportRun"
MAX_SUPPORT_WAIT_SECONDS = 120
_DEFAULT_POLL_SECONDS = 5.0
_SUPPORT_HINTS = {
    "insufficient_permissions": SUPPORT_NEEDS_API_KEY,
    "idempotency_conflict": SUPPORT_QUESTION_STILL_SUBMITTING,
    "support_run_in_progress": "This thread already has a question running. Find it with call_operation listSupportRuns (threadId) and read it with getSupportRun.",
    "support_active_runs_limit": "Three questions are already running for this account. Wait for one to finish before asking again.",
    "support_monthly_cap_exceeded": "The Support Assistant's monthly spend cap is reached. Do not retry this question now.",
}
_SUPPORT_DESCRIPTION = (
    "Ask Zernio's Support Assistant to diagnose a problem with the user's Zernio workspace, "
    "and wait for its answer. PAID: each question is billed when it finishes, never more "
    "than max_cost_usd. Use it once per unexplained Zernio API error, after docs_search did "
    "not explain it; the same arguments return the same run, never a second charge. For a "
    f"follow-up, pass thread_id from the previous answer. Needs an API key: {SUPPORT_NEEDS_API_KEY} "
    "If the answer is not ready within wait_seconds, the result carries the run id: read it "
    "later with call_operation getSupportRun."
)
_SUPPORT_STILL_RUNNING = (
    "Still running. Call call_operation with getSupportRun and runId {run_id} after "
    "pollAfterSeconds. Calling support_ask again with the same arguments returns this same run."
)

logger = logging.getLogger(__name__)


class SupportAssistant:
    def __init__(self, spec: LoadedSpec, *, bearer: Callable[[], str]) -> None:
        self._spec = spec
        self._bearer = bearer

    async def ask(self, body: JsonObject, *, wait_seconds: int) -> ToolResult:
        loop = asyncio.get_running_loop()
        deadline = loop.time() + max(0, min(wait_seconds, MAX_SUPPORT_WAIT_SECONDS))
        run = _started_run(await self._start(body))
        run_id = run["id"]
        while (
            run.get("status") not in SUPPORT_TERMINAL_STATUSES
            and (remaining := deadline - loop.time()) > 0
        ):
            await asyncio.sleep(min(_poll_seconds(run), remaining))
            run = await self._call(GET_SUPPORT_RUN, {"runId": run_id})
        if run.get("status") not in SUPPORT_TERMINAL_STATUSES:
            run["next"] = _SUPPORT_STILL_RUNNING.format(run_id=run_id)
        return structured_answer(run)

    async def _start(self, body: JsonObject) -> JsonObject:
        key = same_arguments_key("support-v2", body)
        return await self._call(
            CREATE_SUPPORT_RUN, {BODY_ARGUMENT: body, IDEMPOTENCY_ARGUMENT: key}
        )

    async def _call(self, operation_id: str, arguments: JsonObject) -> JsonObject:
        request = prepare_request(self._spec.operations[operation_id], arguments)
        response = await send(request, bearer=self._bearer())
        if response.status_code >= 400:
            try:
                answer_text(response, request)
            except ToolError as exc:
                raise _with_hint(exc) from exc.__cause__
        body = body_of(response)
        return body if isinstance(body, dict) else {}


def _started_run(job: JsonObject) -> JsonObject:
    run = job.get("run")
    if not isinstance(run, dict) or not run.get("id"):
        raise ToolError(
            format_payload({"error": "The API started no support run.", "answer": job})
        )
    return {"id": run["id"], "threadId": run.get("threadId"), "status": "queued"}


def _poll_seconds(run: JsonObject) -> float:
    seconds = run.get("pollAfterSeconds")
    return (
        float(seconds) if isinstance(seconds, (int, float)) else _DEFAULT_POLL_SECONDS
    )


def _with_hint(exc: ToolError) -> ToolError:
    cause = exc.__cause__
    code = cause.details.get("code") if isinstance(cause, LateAPIError) else None
    hint = _SUPPORT_HINTS.get(code) if isinstance(code, str) else None
    return with_next_step(exc, hint) if hint else exc


def support_body(
    *, question: str, thread_id: str, context: dict[str, str], max_cost_usd: float
) -> JsonObject:
    body: JsonObject = {"message": question.strip(), "maxCostUsd": max_cost_usd}
    if thread_id:
        body["threadId"] = thread_id
    present = {name: value for name, value in context.items() if value}
    if present:
        body["context"] = present
    return body


def register_help_tools(
    server: FastMCP, *, spec: LoadedSpec, bearer: Callable[[], str]
) -> None:
    _register_docs_search(server)
    _register_overview(server)
    if CREATE_SUPPORT_RUN in spec.operations and GET_SUPPORT_RUN in spec.operations:
        _register_support_ask(server, SupportAssistant(spec, bearer=bearer))
    else:
        logger.warning(
            "support_ask is off: the v2 spec from %s has no support runs", spec.source
        )


def _register_docs_search(server: FastMCP) -> None:
    @server.tool(
        name=DOCS_SEARCH_TOOL,
        description=(
            "Search the Zernio documentation (guides, API reference, platform notes) and "
            "answer the most relevant sections."
        ),
        annotations=ToolAnnotations(
            title="Search the Zernio docs",
            readOnlyHint=True,
            destructiveHint=False,
            openWorldHint=False,
        ),
    )
    def docs_search(
        query: Annotated[
            str,
            Field(
                min_length=1,
                description="What to look for, e.g. 'webhooks', 'create post', 'authentication'.",
            ),
        ],
    ) -> ToolResult:
        return text_answer(docs_search_answer(query))


def _register_overview(server: FastMCP) -> None:
    @server.tool(
        name=OVERVIEW_TOOL,
        description="Show what this Zernio API v2 server can do and how to find and call the right operation.",
        annotations=ToolAnnotations(
            title="Zernio server overview",
            readOnlyHint=True,
            destructiveHint=False,
            openWorldHint=False,
        ),
    )
    def zernio_overview() -> ToolResult:
        return text_answer(OVERVIEW)


def _register_support_ask(server: FastMCP, assistant: SupportAssistant) -> None:
    @server.tool(
        name=SUPPORT_ASK_TOOL,
        description=_SUPPORT_DESCRIPTION,
        annotations=ToolAnnotations(
            title="Ask Zernio's Support Assistant (paid)",
            readOnlyHint=False,
            destructiveHint=True,
            openWorldHint=True,
        ),
    )
    async def support_ask(
        question: Annotated[
            str,
            Field(
                min_length=1,
                max_length=10000,
                description="The problem to diagnose, with the error message and what was attempted.",
            ),
        ],
        thread_id: Annotated[
            str, Field(description="threadId of a previous answer, for a follow-up.")
        ] = "",
        post_id: Annotated[
            str, Field(description="The post the question is about.")
        ] = "",
        account_id: Annotated[
            str, Field(description="The connected account the question is about.")
        ] = "",
        profile_id: Annotated[
            str, Field(description="The profile the question is about.")
        ] = "",
        max_cost_usd: Annotated[
            float,
            Field(ge=0.5, le=3, description="Most this question may cost, in USD."),
        ] = 1.0,
        wait_seconds: Annotated[
            int,
            Field(
                ge=0,
                le=MAX_SUPPORT_WAIT_SECONDS,
                description="How long to wait for the answer before returning the run id.",
            ),
        ] = 45,
    ) -> ToolResult:
        body = support_body(
            question=question,
            thread_id=thread_id,
            context={
                "postId": post_id,
                "accountId": account_id,
                "profileId": profile_id,
            },
            max_cost_usd=max_cost_usd,
        )
        return await assistant.ask(body, wait_seconds=wait_seconds)
