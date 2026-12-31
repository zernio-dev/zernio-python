from __future__ import annotations

import json
import uuid

import httpx
import pytest
import respx
from fastmcp import Client
from starlette.testclient import TestClient

from late.mcp import auth
from late.mcp.constants import MCP_PUBLIC_URL, OAUTH_AUTHORIZATION_SERVER
from late.mcp.http_server import build_app
from late.mcp.v2 import execute, operation_tools, server
from late.mcp.v2.input_schema import build_input_schema, build_listed_schema
from late.mcp.v2.server import PINNED_OPERATIONS, v2_mcp
from late.mcp.v2.spec import index_spec, read_snapshot

API = execute.DEFAULT_API_URL
SPEC = index_spec(read_snapshot(), source="snapshot")

EXPECTED_PINNED_TOOLS = [
    "list_posts",
    "get_post",
    "create_post",
    "delete_post",
    "validate_post_job",
    "create_post_retry",
    "list_profiles",
    "list_accounts",
    "get_account",
    "list_conversations",
    "list_conversation_messages",
    "send_message",
    "list_post_comments",
    "list_commented_posts",
    "create_comment_reply",
    "get_post_metrics",
    "get_account_metrics",
    "get_metrics_catalog",
    "get_job",
    "get_job_result",
    "validate_media",
    "create_media_upload",
    "complete_media_upload",
    "create_media_upload_link",
    "get_media_upload_link",
    "list_managed_ad_accounts",
    "open_managed_ad_account",
    "get_managed_ad_budget",
    "list_creator_campaigns",
    "create_creator_campaign",
    "invite_creator_campaign_participant",
    "list_imessage_senders",
    "order_imessage_sender",
    "create_imessage_opt_in_link",
    "list_email_messages",
    "get_email_message",
    "send_email_message",
    "reply_to_email_message",
    "list_whats_app_templates",
    "create_whats_app_template",
    "create_broadcast",
    "create_feedback",
]


@pytest.fixture(autouse=True)
def _signed_in(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "sk_test")


async def _call(name: str, arguments: dict):
    async with Client(v2_mcp) as client:
        return await client.call_tool(name, arguments, raise_on_error=False)


def _text(result) -> str:
    return result.content[0].text


def _schema(operation_id: str) -> dict:
    return build_input_schema(SPEC.operations[operation_id], SPEC)


def test_path_parameters_become_required_arguments():
    schema = _schema("getPost")
    assert schema["required"] == ["postId"]
    assert schema["additionalProperties"] is False


def test_query_parameters_are_optional_and_limit_is_not_sent_by_default():
    schema = _schema("listPosts")
    assert {"limit", "cursor", "status", "profileId"} <= set(schema["properties"])
    assert "required" not in schema
    request = execute.prepare_request(SPEC.operations["listPosts"], {})
    assert request.params == {}


def test_request_body_is_the_body_argument_with_its_definitions():
    schema = _schema("createPost")
    assert "body" in schema["required"]
    assert "idempotencyKey" not in schema["required"]
    assert "idempotency-key" not in schema["properties"]
    dumped = json.dumps(schema)
    assert "#/components/schemas/" not in dumped
    assert '"pattern"' not in dumped
    assert "MediaItem" in schema["$defs"]


def test_every_pinned_operation_is_in_the_snapshot_and_named_in_snake_case():
    assert len(PINNED_OPERATIONS) == 42
    assert all(op in SPEC.operations for op in PINNED_OPERATIONS)


def test_pinned_operations_cover_managed_ads_creators_imessage_email_and_whatsapp():
    pinned = set(PINNED_OPERATIONS)
    assert {"listManagedAdAccounts", "openManagedAdAccount", "getManagedAdBudget"} <= pinned
    assert {"listCreatorCampaigns", "createCreatorCampaign", "inviteCreatorCampaignParticipant"} <= pinned
    assert {"listImessageSenders", "orderImessageSender", "createImessageOptInLink"} <= pinned
    assert {"listEmailMessages", "getEmailMessage", "sendEmailMessage", "replyToEmailMessage"} <= pinned
    assert {"listWhatsAppTemplates", "createWhatsAppTemplate", "createBroadcast"} <= pinned


async def test_tools_list_is_the_pinned_operations_search_call_and_help_tools():
    async with Client(v2_mcp) as client:
        names = [tool.name for tool in await client.list_tools()]
    assert names == [
        *EXPECTED_PINNED_TOOLS,
        "search_operations",
        "call_operation",
        "docs_search",
        "zernio_overview",
        "support_ask",
    ]


@respx.mock
async def test_a_write_that_requires_idempotency_gets_a_generated_key():
    route = respx.post(f"{API}/media/uploads").mock(
        return_value=httpx.Response(201, json={"id": "up_1"})
    )
    result = await _call(
        "create_media_upload",
        {"body": {"filename": "a.png", "contentType": "image/png"}},
    )
    assert not result.is_error
    key = route.calls.last.request.headers["Idempotency-Key"]
    assert uuid.UUID(key)
    assert route.calls.last.request.headers["Authorization"] == "Bearer sk_test"


@respx.mock
async def test_the_agent_idempotency_key_is_sent_as_given():
    route = respx.post(f"{API}/media/uploads").mock(
        return_value=httpx.Response(201, json={"id": "up_1"})
    )
    await _call(
        "create_media_upload",
        {
            "idempotencyKey": "retry-1",
            "body": {"filename": "a.png", "contentType": "image/png"},
        },
    )
    assert route.calls.last.request.headers["Idempotency-Key"] == "retry-1"


def _recording_sleep():
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        waits.append(seconds)

    return waits, sleep


@respx.mock
async def test_a_429_is_retried_after_its_retry_after():
    route = respx.get(f"{API}/posts").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "2"}, json={"error": {}}),
            httpx.Response(200, json={"data": []}),
        ]
    )
    waits, sleep = _recording_sleep()
    request = execute.prepare_request(SPEC.operations["listPosts"], {})
    response = await execute.send(request, bearer="sk_test", sleep=sleep)
    assert response.status_code == 200
    assert waits == [2.0]
    assert route.call_count == 2


@respx.mock
async def test_a_retry_after_beyond_the_cap_answers_the_wait_instead_of_waiting():
    respx.get(f"{API}/posts").mock(
        return_value=httpx.Response(
            429,
            headers={"Retry-After": "120"},
            json={"error": {"code": "rate_limited", "message": "Slow down"}},
        )
    )
    result = await _call("list_posts", {})
    assert result.is_error
    assert "Wait 120 seconds" in _text(result)


@respx.mock
async def test_a_503_on_a_write_without_idempotency_is_not_retried():
    route = respx.patch(f"{API}/posts/p1").mock(
        return_value=httpx.Response(503, json={"error": {"retryable": True}})
    )
    waits, sleep = _recording_sleep()
    request = execute.prepare_request(
        SPEC.operations["updatePost"], {"postId": "p1", "body": {}}
    )
    response = await execute.send(request, bearer="sk_test", sleep=sleep)
    assert response.status_code == 503
    assert route.call_count == 1
    assert waits == []


@respx.mock
async def test_a_retryable_error_on_an_idempotent_write_is_retried_with_the_same_key():
    route = respx.post(f"{API}/media/uploads").mock(
        side_effect=[
            httpx.Response(503, json={"error": {"retryable": True}}),
            httpx.Response(201, json={"id": "up_1"}),
        ]
    )
    _, sleep = _recording_sleep()
    request = execute.prepare_request(
        SPEC.operations["createMediaUpload"],
        {"body": {"filename": "a.png", "contentType": "image/png"}},
    )
    response = await execute.send(request, bearer="sk_test", sleep=sleep)
    assert response.status_code == 201
    keys = {call.request.headers["Idempotency-Key"] for call in route.calls}
    assert keys == {request.idempotency_key}


@respx.mock
async def test_a_write_whose_answer_was_lost_is_never_resent():
    route = respx.patch(f"{API}/posts/p1").mock(side_effect=httpx.ReadTimeout("lost"))
    result = await _call(
        "call_operation",
        {"operation_id": "updatePost", "arguments": {"postId": "p1", "body": {}}},
    )
    assert result.is_error
    assert route.call_count == 1
    assert "may have been applied" in _text(result)


@pytest.mark.parametrize(
    "operation_id,path",
    [
        ("startAutomationManualRun", "manual-runs"),
        ("startAutomationRun", "run"),
    ],
)
@pytest.mark.parametrize(
    "lost", [httpx.ReadTimeout("slow"), httpx.ReadError("dropped")]
)
@respx.mock
async def test_a_run_start_whose_answer_was_lost_is_not_resent_and_points_to_the_runs(
    operation_id, path, lost
):
    route = respx.post(f"{API}/automations/a1/{path}").mock(side_effect=lost)
    result = await _call(
        "call_operation",
        {
            "operation_id": operation_id,
            "arguments": {"automationId": "a1", "body": {"conversationId": "c1"}},
        },
    )
    assert result.is_error
    assert route.call_count == 1
    assert "may have started" in _text(result)
    assert "list_automation_runs" in _text(result)
    assert "idempotencyKey" not in _text(result)
    assert '"retryable":false' in _text(result).replace(" ", "")


@respx.mock
async def test_a_keyed_write_whose_answer_was_lost_is_resent_with_the_same_key():
    route = respx.post(f"{API}/media/uploads").mock(
        side_effect=[
            httpx.ReadError("dropped"),
            httpx.Response(201, json={"id": "up_1"}),
        ]
    )
    _, sleep = _recording_sleep()
    request = execute.prepare_request(
        SPEC.operations["createMediaUpload"],
        {"body": {"filename": "a.png", "contentType": "image/png"}},
    )
    response = await execute.send(request, bearer="sk_test", sleep=sleep)
    assert response.status_code == 201
    keys = {call.request.headers["Idempotency-Key"] for call in route.calls}
    assert keys == {request.idempotency_key}


def _conflict_on_an_open_key(operation_id: str, arguments: dict) -> dict:
    request = execute.prepare_request(
        SPEC.operations[operation_id],
        {**arguments, "idempotencyKey": "k1", "body": {}},
    )
    conflict = httpx.Response(
        409,
        json={
            "error": {
                "code": "idempotency_conflict",
                "message": "Retry with the same key after 2 seconds.",
                "retryable": True,
            }
        },
    )
    return execute.error_envelope(conflict, request)


def test_a_conflict_on_an_open_key_points_a_run_start_to_the_runs():
    answer = _conflict_on_an_open_key(
        "startAutomationManualRun", {"automationId": "a1"}
    )
    assert "list_automation_runs" in answer["next"]
    assert "may have started" in answer["message"]
    assert answer["retryable"] is False


def test_a_conflict_on_an_open_key_still_retries_another_write():
    answer = _conflict_on_an_open_key("createMediaUpload", {})
    assert answer["next"] == "Retry with idempotencyKey k1."
    assert answer["message"] == "Retry with the same key after 2 seconds."
    assert answer["retryable"] is True


@respx.mock
async def test_a_write_that_never_reached_the_api_is_resent():
    route = respx.patch(f"{API}/posts/p1").mock(
        side_effect=[httpx.ConnectError("refused"), httpx.Response(200, json={})]
    )
    _, sleep = _recording_sleep()
    request = execute.prepare_request(
        SPEC.operations["updatePost"], {"postId": "p1", "body": {}}
    )
    response = await execute.send(request, bearer="sk_test", sleep=sleep)
    assert response.status_code == 200
    assert route.call_count == 2


@respx.mock
async def test_a_202_answers_the_job_at_once():
    respx.post(f"{API}/post-jobs").mock(
        return_value=httpx.Response(
            202,
            json={
                "id": "job_1",
                "type": "post_bulk_upload",
                "status": "queued",
                "progress": {"done": 0, "total": 3},
                "result": None,
                "errors": [],
            },
        )
    )
    result = await _call(
        "call_operation",
        {
            "operation_id": "createPostJob",
            "arguments": {"body": {"type": "delete", "postIds": ["p1", "p2", "p3"]}},
        },
    )
    assert not result.is_error, _text(result)
    answer = json.loads(_text(result))
    assert answer["job"] == {
        "id": "job_1",
        "type": "post_bulk_upload",
        "status": "queued",
        "progress": {"done": 0, "total": 3},
    }
    assert "get_job" in answer["next"]


@respx.mock
async def test_a_202_whose_body_is_the_post_answers_the_job_from_the_location_header():
    respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(
            202,
            json={"id": "post_1", "status": "publishing"},
            headers={"Location": "/v2/jobs/job_9"},
        )
    )
    result = await _call("create_post", {"body": {"content": "hi"}})
    answer = json.loads(_text(result))
    assert answer["data"] == {"id": "post_1", "status": "publishing"}
    assert answer["job"] == {"id": "job_9"}
    assert "jobId job_9" in answer["next"]


@respx.mock
async def test_a_202_staged_ad_change_answers_the_change_as_sent():
    change = {
        "id": "chg_1",
        "object": "ad_change",
        "status": "staged",
        "preview": {"budget": 10},
    }
    respx.delete(f"{API}/campaigns/c1").mock(
        return_value=httpx.Response(
            202, json=change, headers={"Location": "/v2/ads/changes/chg_1"}
        )
    )
    result = await _call(
        "call_operation",
        {"operation_id": "deleteCampaign", "arguments": {"campaignId": "c1"}},
    )
    assert json.loads(_text(result)) == change


@respx.mock
async def test_a_file_answer_names_its_type_and_size_instead_of_its_bytes():
    respx.get(url__startswith=f"{API}/files/").mock(
        return_value=httpx.Response(
            200,
            content=b"\x89PNG\r\n\x00\xff",
            headers={"Content-Type": "application/octet-stream"},
        )
    )
    result = await _call(
        "call_operation",
        {
            "operation_id": "downloadFile",
            "arguments": {"fileId": "f1", "accountId": "a1"},
        },
    )
    answer = json.loads(_text(result))
    assert answer["contentType"] == "application/octet-stream"
    assert answer["bytes"] == 8


@respx.mock
async def test_get_job_follows_a_job():
    respx.get(f"{API}/jobs/job_1").mock(
        return_value=httpx.Response(200, json={"id": "job_1", "status": "running"})
    )
    result = await _call("get_job", {"jobId": "job_1"})
    assert json.loads(_text(result)) == {"id": "job_1", "status": "running"}


@respx.mock
async def test_search_operations_answers_compact_rows_from_the_live_catalog():
    rows = [
        {
            "operationId": f"op{i}",
            "method": "GET",
            "path": f"/v2/op{i}",
            "summary": "An operation",
            "tag": "Posts",
            "costClass": "list",
            "pagination": "cursor",
            "idempotency": "none",
        }
        for i in range(30)
    ]
    route = respx.get(f"{API}/operations").mock(
        return_value=httpx.Response(
            200,
            json={"data": rows, "pagination": {"nextCursor": None, "hasMore": False}},
        )
    )
    result = await _call("search_operations", {"query": "post"})
    answer = json.loads(_text(result))
    assert route.calls.last.request.url.params["q"] == "post"
    assert route.calls.last.request.headers["Authorization"] == "Bearer sk_test"
    assert len(answer["data"]) == server.MAX_SEARCH_ROWS
    assert answer["data"][0] == {
        "operationId": "op0",
        "method": "GET",
        "path": "/v2/op0",
        "summary": "An operation",
        "costClass": "list",
        "callable": False,
    }
    assert answer["more"] == 5


@respx.mock
async def test_search_operations_marks_only_operations_missing_from_the_spec():
    known = {"operationId": "listPosts", "method": "GET", "path": "/v2/posts"}
    newer = {"operationId": "createFoo", "method": "POST", "path": "/v2/foo"}
    respx.get(f"{API}/operations").mock(
        return_value=httpx.Response(200, json={"data": [known, newer]})
    )
    result = await _call("search_operations", {"query": "o"})
    rows = json.loads(_text(result))["data"]
    assert "callable" not in rows[0]
    assert rows[1]["callable"] is False


@respx.mock
async def test_search_operations_names_what_a_call_cannot_leave_out():
    found = ["listAutomations", "createWebhookTest", "queryMetaAds", "listPosts"]
    respx.get(f"{API}/operations").mock(
        return_value=httpx.Response(
            200, json={"data": [{"operationId": name} for name in [*found, "createFoo"]]}
        )
    )
    result = await _call("search_operations", {"query": "o"})
    rows = {row["operationId"]: row for row in json.loads(_text(result))["data"]}

    [kind] = rows["listAutomations"]["required"]
    assert kind.startswith("kind (") and "comment" in kind and " | " in kind
    assert rows["createWebhookTest"]["required"] == ["webhookId", "body (event)"]
    assert "body.accountId" in rows["queryMetaAds"]["required"]
    assert "required" not in rows["listPosts"]
    assert "required" not in rows["createFoo"]


def test_every_operation_can_say_what_it_requires():
    executor = server.Executor(SPEC)
    for operation_id in SPEC.operations:
        listed = executor.required_arguments(operation_id)
        schema = executor.schemas.schema(operation_id)
        assert {name.split(".")[0].split(" ")[0] for name in listed} == set(
            schema.get("required", ())
        )


@respx.mock
async def test_call_operation_refuses_arguments_that_do_not_match_and_sends_nothing():
    route = respx.get(url__startswith=API).mock(return_value=httpx.Response(200))
    missing = await _call(
        "call_operation", {"operation_id": "getPost", "arguments": {}}
    )
    unknown = await _call(
        "call_operation",
        {"operation_id": "getPost", "arguments": {"postId": "p1", "postID": "p1"}},
    )
    wrong_type = await _call(
        "call_operation",
        {"operation_id": "listPosts", "arguments": {"limit": "ten"}},
    )
    for result in (missing, unknown, wrong_type):
        assert result.is_error
        assert json.loads(_text(result)) == result.structured_content
        assert result.structured_content["code"] == "invalid_arguments"
        assert result.structured_content["issues"]
        assert isinstance(result.structured_content["arguments"], list)
        assert "$defs" not in _text(result)
    assert route.call_count == 0


@respx.mock
async def test_call_operation_runs_a_valid_call_by_operation_id_or_tool_name():
    route = respx.get(f"{API}/posts/p%2F1").mock(
        return_value=httpx.Response(200, json={"id": "p/1", "note": None})
    )
    by_id = await _call(
        "call_operation", {"operation_id": "getPost", "arguments": {"postId": "p/1"}}
    )
    by_name = await _call(
        "call_operation", {"operation_id": "get_post", "arguments": {"postId": "p/1"}}
    )
    assert json.loads(_text(by_id)) == {"id": "p/1"}
    assert _text(by_name) == _text(by_id)
    assert route.call_count == 2


@respx.mock
async def test_call_operation_folds_body_fields_sent_next_to_the_path_parameters():
    route = respx.patch(f"{API}/profiles/pr1").mock(
        return_value=httpx.Response(200, json={"id": "pr1"})
    )
    flat = await _call(
        "call_operation",
        {
            "operation_id": "updateProfile",
            "arguments": {"profileId": "pr1", "name": "QA", "color": "#fff"},
        },
    )
    as_text = await _call(
        "call_operation",
        {
            "operation_id": "updateProfile",
            "arguments": {"profileId": "pr1", "body": '{"name": "QA"}'},
        },
    )
    assert not flat.is_error
    assert not as_text.is_error
    sent = [json.loads(call.request.content) for call in route.calls]
    assert sent == [{"name": "QA", "color": "#fff"}, {"name": "QA"}]


@respx.mock
async def test_call_operation_folds_body_fields_into_a_partial_body():
    route = respx.post(f"{API}/profiles").mock(
        return_value=httpx.Response(201, json={"id": "pr1"})
    )
    result = await _call(
        "call_operation",
        {
            "operation_id": "createProfile",
            "arguments": {"name": "QA", "body": {"color": "#fff"}},
        },
    )
    assert not result.is_error
    assert json.loads(route.calls[0].request.content) == {
        "name": "QA",
        "color": "#fff",
    }


@respx.mock
async def test_call_operation_still_refuses_a_flat_field_the_body_does_not_take():
    route = respx.post(url__startswith=API).mock(return_value=httpx.Response(201))
    result = await _call(
        "call_operation",
        {"operation_id": "createProfile", "arguments": {"name": "QA", "nmae": "x"}},
    )
    assert result.is_error
    assert "body" in _text(result)
    assert "nmae" in _text(result)
    assert route.call_count == 0


@respx.mock
async def test_call_operation_refuses_a_flat_field_that_contradicts_the_body():
    route = respx.post(url__startswith=API).mock(return_value=httpx.Response(201))
    result = await _call(
        "call_operation",
        {
            "operation_id": "createProfile",
            "arguments": {"name": "A", "body": {"name": "B"}},
        },
    )
    assert result.is_error
    assert "invalid_arguments" in _text(result)
    assert route.call_count == 0


async def test_call_operation_refuses_an_unknown_operation():
    result = await _call("call_operation", {"operation_id": "noSuchThing"})
    assert result.is_error
    assert "search_operations" in _text(result)


@respx.mock
async def test_api_errors_answer_the_compact_error_envelope():
    respx.get(f"{API}/posts/p1").mock(
        return_value=httpx.Response(
            404,
            json={
                "error": {
                    "code": "not_found",
                    "type": "invalid_request",
                    "message": "No post p1",
                    "param": None,
                    "issues": [],
                    "requestId": "req_1",
                    "retryable": False,
                    "docUrl": "https://docs.zernio.com/errors/not_found",
                }
            },
        )
    )
    result = await _call("get_post", {"postId": "p1"})
    assert result.is_error
    answer = result.structured_content
    assert json.loads(_text(result)) == answer
    assert answer == {
        "status": 404,
        "code": "not_found",
        "type": "invalid_request",
        "message": "No post p1",
        "requestId": "req_1",
        "retryable": False,
        "docUrl": "https://docs.zernio.com/errors/not_found",
    }


V2_METADATA_URL = f"{MCP_PUBLIC_URL}/.well-known/oauth-protected-resource/v2/mcp"


async def test_v2_serves_its_own_protected_resource_metadata_and_challenge(
    monkeypatch,
):
    async def rejected(_token, **_options):
        return auth.Verification.INVALID

    monkeypatch.setattr(auth, "verify_late_api_key", rejected)
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client,
    ):
        metadata = await client.get("/.well-known/oauth-protected-resource/v2/mcp")
        unauthenticated = await client.post(
            "/v2/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            headers={"Accept": "application/json, text/event-stream"},
        )
        rejected_token = await client.post(
            "/v2/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            headers={
                "Accept": "application/json, text/event-stream",
                "Authorization": "Bearer late_at_revoked",
            },
        )
    assert metadata.status_code == 200
    assert metadata.json()["resource"] == f"{MCP_PUBLIC_URL}/v2/mcp"
    assert metadata.json()["authorization_servers"] == [OAUTH_AUTHORIZATION_SERVER]
    for response in (unauthenticated, rejected_token):
        assert response.status_code == 401
        assert (
            f'resource_metadata="{V2_METADATA_URL}"'
            in response.headers["www-authenticate"]
        )


LISTED_SCHEMA_BUDGET_CHARS = 140_000


async def test_tools_list_stays_under_its_size_budget():
    async with Client(v2_mcp) as client:
        tools = await client.list_tools()
    assert (
        sum(len(tool.model_dump_json()) for tool in tools) < LISTED_SCHEMA_BUDGET_CHARS
    )


def test_create_post_lists_slim_destinations_but_validates_the_full_shape():
    listed = build_listed_schema(SPEC.operations["createPost"], SPEC)
    items = listed["properties"]["body"]["properties"]["platforms"]["items"]
    assert items["required"] == ["platform", "accountId"]
    assert {"twitter", "instagram", "tiktok"} <= set(
        items["properties"]["platform"]["enum"]
    )
    assert "TwitterPlatformOptions" not in listed.get("$defs", {})
    full = build_input_schema(SPEC.operations["createPost"], SPEC)
    assert "TwitterPlatformOptions" in full["$defs"]


@respx.mock
async def test_a_platform_field_the_full_schema_refuses_is_named_and_nothing_is_sent():
    route = respx.post(f"{API}/posts").mock(return_value=httpx.Response(201))
    destination = {
        "platform": "twitter",
        "accountId": "a1",
        "platformOptions": {"nope": 1},
    }
    result = await _call(
        "create_post", {"body": {"content": "hi", "platforms": [destination]}}
    )
    assert result.is_error
    assert "body.platforms.0.platformOptions" in _text(result)
    assert route.call_count == 0


@pytest.mark.parametrize(
    "operation", ["createCreatorCampaign", "updateCreatorCampaign"]
)
@respx.mock
async def test_campaign_platforms_expect_strings(operation):
    body = {"platforms": ["x"]}
    arguments = {"body": body}
    if operation == "createCreatorCampaign":
        body.update(
            profileId="p1",
            name="Launch",
            brandName="Example",
            economics={"type": "commission", "budgetCents": 1000},
        )
        route = respx.post(f"{API}/creator-campaigns")
    else:
        arguments["campaignId"] = "c1"
        route = respx.patch(f"{API}/creator-campaigns/c1")
    route.respond(200, json={"id": "c1"})
    args = {"operation_id": operation, "arguments": arguments}
    result = await _call("call_operation", args)
    assert result.is_error
    issue = result.structured_content["issues"][0]
    assert issue["path"] == "body.platforms.0"
    assert "twitter" in issue["message"]
    assert "accountId" not in issue["message"]
    assert route.call_count == 0

    body["platforms"] = ["twitter"]
    assert not (await _call("call_operation", args)).is_error
    assert route.call_count == 1
    assert json.loads(route.calls[0].request.content) == body


@pytest.mark.parametrize("invalid", [{}, "twitter"])
@respx.mock
async def test_validate_post_platform_needs_no_account(invalid):
    route = respx.post(f"{API}/posts/validations").respond(200, json={"valid": True})
    body = {"platforms": [invalid]}
    args = {"operation_id": "validatePost", "arguments": {"body": body}}
    result = await _call("call_operation", args)
    assert result.is_error
    assert "platform" in result.structured_content["issues"][0]["message"]
    assert "accountId" not in _text(result)
    assert route.call_count == 0

    body["platforms"] = [{"platform": "twitter"}]
    assert not (await _call("call_operation", args)).is_error
    assert route.call_count == 1
    assert json.loads(route.calls[0].request.content) == body


@pytest.mark.parametrize(
    "extra, expected",
    [
        ({"platformSpecificData": {"privacyStatus": "private"}}, "platformOptions"),
        ({"platformOptions": {"privacyStatus": "private"}}, "privacyLevel"),
    ],
)
@respx.mock
async def test_destination_settings_name_supported_fields_without_sending(
    extra, expected
):
    route = respx.post(f"{API}/posts").mock(return_value=httpx.Response(201))
    destination = {"platform": "tiktok", "accountId": "a1", **extra}
    result = await _call("create_post", {"body": {"platforms": [destination]}})
    assert result.is_error
    issue = result.structured_content["issues"][0]
    assert issue["path"].startswith("body.platforms.0")
    assert next(iter(extra.get("platformOptions", extra))) in issue["message"]
    schema = (
        "TikTokPlatformOptions" if "platformOptions" in extra else "tiktokDestination"
    )
    names = (
        issue["message"]
        .split("Supported fields include ")[1]
        .removesuffix(".")
        .split(", ")
    )
    assert expected in names
    assert set(names) <= SPEC.schemas[schema]["properties"].keys()
    assert "private" not in issue["message"]
    assert "replyToTweetId" not in issue["message"]
    assert len(issue["message"]) <= 300
    assert route.call_count == 0


@respx.mock
async def test_destination_platform_error_points_to_the_right_item_and_can_be_fixed():
    route = respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(201, json={"id": "p1"})
    )
    first = {"platform": "instagram", "accountId": "a1"}
    second = {"platform": "x", "accountId": "a2", "customContent": "draft text"}
    body = {"content": "hi", "platforms": [first, second]}
    args = {"operation_id": "createPost", "arguments": {"body": body}}
    result = await _call("call_operation", args)
    assert result.is_error
    assert json.loads(_text(result)) == result.structured_content
    issue = result.structured_content["issues"][0]
    assert issue["path"] == "body.platforms.1.platform"
    assert "twitter" in issue["message"]
    assert "draft text" not in _text(result)
    assert route.call_count == 0
    second["platform"] = "twitter"
    assert not (await _call("call_operation", args)).is_error
    assert route.call_count == 1
    assert json.loads(route.calls[0].request.content) == body


@pytest.mark.parametrize("destination", ["draft text", {"customContent": "draft text"}])
@respx.mock
async def test_malformed_destination_does_not_repeat_the_post(destination):
    route = respx.post(f"{API}/posts").mock(return_value=httpx.Response(201))
    result = await _call("create_post", {"body": {"platforms": [destination]}})
    assert result.is_error
    assert "platform" in result.structured_content["issues"][0]["message"]
    assert "accountId" in result.structured_content["issues"][0]["message"]
    assert "draft text" not in _text(result)
    assert route.call_count == 0


@respx.mock
async def test_a_provider_429_on_a_write_without_a_key_is_not_resent():
    route = respx.patch(f"{API}/posts/p1").mock(
        return_value=httpx.Response(
            429, json={"error": {"code": "platform_rate_limited", "retryable": True}}
        )
    )
    waits, sleep = _recording_sleep()
    request = execute.prepare_request(
        SPEC.operations["updatePost"], {"postId": "p1", "body": {}}
    )
    response = await execute.send(request, bearer="sk_test", sleep=sleep)
    assert response.status_code == 429
    assert route.call_count == 1
    assert waits == []


@respx.mock
async def test_a_zernio_limit_429_on_a_write_without_a_key_is_resent():
    refused = httpx.Response(
        429,
        headers={"Retry-After": "1"},
        json={
            "error": {
                "details": {"scope": "minute", "limit": 60, "retryAfterSeconds": 1}
            }
        },
    )
    route = respx.patch(f"{API}/posts/p1").mock(
        side_effect=[refused, httpx.Response(200, json={})]
    )
    _, sleep = _recording_sleep()
    request = execute.prepare_request(
        SPEC.operations["updatePost"], {"postId": "p1", "body": {}}
    )
    response = await execute.send(request, bearer="sk_test", sleep=sleep)
    assert response.status_code == 200
    assert route.call_count == 2


@pytest.mark.parametrize(
    "operation_id,read_only,destructive",
    [
        ("createPost", False, True),
        ("validatePost", True, False),
        ("validatePostJob", True, False),
        ("validateMedia", True, False),
        ("listPosts", True, False),
        ("deletePost", False, True),
        ("sendMessage", False, True),
    ],
)
def test_annotations_mark_publishing_writes_destructive_and_validations_read_only(
    operation_id, read_only, destructive
):
    hints = server.annotations_of(SPEC.operations[operation_id])
    assert hints.readOnlyHint is read_only
    assert hints.destructiveHint is destructive


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


@respx.mock
async def test_one_call_never_spends_more_than_its_total_budget():
    clock = _Clock()
    timeouts: list[float] = []

    def timing_out(request: httpx.Request) -> httpx.Response:
        timeout = request.extensions["timeout"]["read"]
        timeouts.append(timeout)
        clock.now += timeout
        raise httpx.ReadTimeout("slow", request=request)

    respx.get(f"{API}/posts").mock(side_effect=timing_out)

    async def sleep(seconds: float) -> None:
        clock.now += seconds

    request = execute.prepare_request(SPEC.operations["listPosts"], {})
    with pytest.raises(Exception, match="did not answer"):
        await execute.send(request, bearer="sk_test", sleep=sleep, clock=clock)
    assert clock.now <= execute.TOTAL_BUDGET_SECONDS
    assert timeouts[0] == execute.REQUEST_TIMEOUT_SECONDS
    assert len(timeouts) == 2


@respx.mock
async def test_a_slow_create_answers_in_its_first_attempt():
    clock = _Clock()

    def saved_after_45_seconds(request: httpx.Request) -> httpx.Response:
        if route.call_count > 0:
            return httpx.Response(409, json={"error": {"code": "idempotency_conflict"}})
        timeout = request.extensions["timeout"]["read"]
        clock.now += min(timeout, 45.0)
        if timeout < 45.0:
            raise httpx.ReadTimeout("slow", request=request)
        return httpx.Response(201, json={"id": "p1"})

    route = respx.post(f"{API}/posts").mock(side_effect=saved_after_45_seconds)
    _, sleep = _recording_sleep()
    request = execute.prepare_request(SPEC.operations["createPost"], {"body": {}})
    response = await execute.send(request, bearer="sk_test", sleep=sleep, clock=clock)
    assert response.status_code == 201
    assert route.call_count == 1


_VIDEO = [{"type": "video", "url": "https://cdn.test.com/long.mp4"}]
_WITH_CUSTOM_MEDIA = {
    "platforms": [{"platform": "tiktok", "accountId": "a", "customMedia": _VIDEO}]
}


@respx.mock
@pytest.mark.parametrize(
    "operation_id,arguments,seconds",
    [
        ("createPost", {"body": {"mediaItems": _VIDEO}}, execute.MEDIA_COPY_SECONDS),
        ("createPost", {"body": _WITH_CUSTOM_MEDIA}, execute.MEDIA_COPY_SECONDS),
        (
            "updatePost",
            {"postId": "p1", "body": {"mediaItems": _VIDEO}},
            execute.MEDIA_COPY_SECONDS,
        ),
        ("createPost", {"body": {"content": "Hi"}}, execute.TOTAL_BUDGET_SECONDS),
        (
            "updatePost",
            {"postId": "p1", "body": {"mediaItems": []}},
            execute.REQUEST_TIMEOUT_SECONDS,
        ),
        (
            "validatePost",
            {"body": {"mediaItems": _VIDEO}},
            execute.REQUEST_TIMEOUT_SECONDS,
        ),
    ],
)
async def test_only_a_post_with_media_waits_for_the_copy(
    operation_id, arguments, seconds
):
    route = respx.route().mock(return_value=httpx.Response(200, json={}))
    request = execute.prepare_request(SPEC.operations[operation_id], arguments)
    await execute.send(request, bearer="sk_test", clock=_Clock())
    assert route.calls.last.request.extensions["timeout"]["read"] == seconds


@respx.mock
async def test_an_update_with_media_that_times_out_is_not_sent_again():
    clock = _Clock()

    def timing_out(request: httpx.Request) -> httpx.Response:
        clock.now += 60.0
        raise httpx.ReadTimeout("slow", request=request)

    route = respx.patch(f"{API}/posts/p1").mock(side_effect=timing_out)
    request = execute.prepare_request(
        SPEC.operations["updatePost"], {"postId": "p1", "body": {"mediaItems": _VIDEO}}
    )
    with pytest.raises(Exception, match="may have been applied"):
        await execute.send(request, bearer="sk_test", clock=clock)
    assert route.call_count == 1


@respx.mock
async def test_api_errors_are_logged_with_their_status_and_code(caplog):
    respx.get(f"{API}/posts/p1").mock(
        return_value=httpx.Response(
            404, json={"error": {"code": "not_found", "message": "No post p1"}}
        )
    )
    with caplog.at_level("INFO", logger="late.mcp.tools"):
        await _call(
            "call_operation",
            {"operation_id": "getPost", "arguments": {"postId": "p1"}},
        )
    lines = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "late.mcp.tools" and "mcp_tool_call" in record.getMessage()
    ]
    fields = lines[-1]
    assert fields["status_code"] == 404
    assert fields["error_code"] == "not_found"
    assert fields["operation_id"] == "getPost"
    assert fields["surface"] == "v2"


def test_health_and_root_say_which_spec_loaded():
    client = TestClient(build_app())
    assert client.get("/health").json()["v2_spec"] == server.v2_spec_source
    assert client.get("/").json()["v2_spec"] == "snapshot"


def test_the_spec_source_is_logged(caplog):
    with caplog.at_level("INFO", logger=server.logger.name):
        server.log_spec_source()
    assert "snapshot" in caplog.text


@respx.mock
async def test_pinned_tools_and_call_operation_answer_the_object_as_structured_content():
    respx.get(f"{API}/posts/p1").mock(
        return_value=httpx.Response(200, json={"id": "p1", "note": None})
    )
    pinned = await _call("get_post", {"postId": "p1"})
    called = await _call(
        "call_operation", {"operation_id": "getPost", "arguments": {"postId": "p1"}}
    )
    for result in (pinned, called):
        assert not result.is_error
        assert result.structured_content == {"id": "p1"}
        assert json.loads(_text(result)) == {"id": "p1"}


@respx.mock
async def test_search_operations_answers_its_rows_as_structured_content():
    respx.get(f"{API}/operations").mock(
        return_value=httpx.Response(
            200, json={"data": [{"operationId": "listPosts", "method": "GET"}]}
        )
    )
    result = await _call("search_operations", {"query": "posts"})
    assert result.structured_content == json.loads(_text(result))
    assert result.structured_content["data"][0]["operationId"] == "listPosts"


async def test_an_unknown_operation_answers_an_error_envelope_with_a_code():
    result = await _call("call_operation", {"operation_id": "listPostz"})
    assert result.is_error
    assert result.structured_content["code"] == "unknown_operation"
    assert result.structured_content["param"] == "operationId"
    assert json.loads(_text(result)) == result.structured_content


@pytest.mark.parametrize(
    ("guess", "suggested"),
    [
        ("getInsightMetrics", "getInsightsMetrics"),
        ("listComments", "listPostComments"),
        ("listInboxConversations", "listConversations"),
    ],
)
async def test_an_unknown_operation_names_the_closest_ones(guess, suggested):
    result = await _call("call_operation", {"operation_id": guess})
    step = result.structured_content["next"]
    assert step.startswith("Closest: ")
    assert suggested in step
    assert "search_operations" in step


def test_a_suggestion_starts_with_the_same_verb():
    closest = server.Executor(SPEC).closest("getCommentAutomation")
    assert "getAutomation" in closest
    assert all(name.startswith("get") for name in closest)


async def test_an_unknown_operation_like_no_other_only_points_to_the_search():
    result = await _call("call_operation", {"operation_id": "zzz"})
    assert result.structured_content["next"].startswith("Find operations with")


@pytest.mark.parametrize(
    "guess", ["createYoutubeVideoEdit", "create_youtube_video_edit"]
)
def test_an_operation_is_found_whatever_its_case(guess):
    operation = server.Executor(SPEC).resolve(guess)
    assert operation is not None
    assert operation.operation_id == "createYouTubeVideoEdit"


def test_no_two_operations_differ_only_by_case_or_underscores():
    names = [name.replace("_", "").lower() for name in SPEC.operations]
    assert len(names) == len(set(names))


async def test_a_failure_that_is_not_an_api_error_still_answers_an_envelope():
    result = await _call("list_postz", {})
    assert result.is_error
    assert result.structured_content == {"code": "tool_failed", "message": _text(result)}


async def test_no_v2_tool_wraps_its_answer_in_a_result_string():
    async with Client(v2_mcp) as client:
        tools = await client.list_tools()
    assert [tool.name for tool in tools if tool.outputSchema] == []


@pytest.mark.parametrize(
    ("operation_id", "hints"),
    [
        ("listPosts", (True, False, True)),
        ("validatePostJob", (True, False, True)),
        ("completeMediaUpload", (False, True, False)),
        ("createPost", (False, True, False)),
        ("deletePost", (False, True, True)),
    ],
)
def test_annotations_follow_the_method_and_cost_class(operation_id, hints):
    annotations = server.annotations_of(SPEC.operations[operation_id])
    assert (
        annotations.readOnlyHint,
        annotations.destructiveHint,
        annotations.idempotentHint,
    ) == hints


def test_a_delete_that_sends_or_starts_a_job_is_not_idempotent():
    repeating = [
        op
        for op in SPEC.operations.values()
        if op.method == "DELETE" and op.cost_class in {"send", "job"}
    ]
    assert repeating
    assert not any(server.annotations_of(op).idempotentHint for op in repeating)


async def test_function_tools_refuse_bad_arguments_with_an_envelope():
    for name, arguments in (
        ("call_operation", {}),
        ("call_operation", {"operation_id": "getPost", "arguments": [1]}),
        ("docs_search", {"query": ""}),
    ):
        result = await _call(name, arguments)
        assert result.is_error
        assert result.structured_content["code"] == "invalid_arguments"
        assert result.structured_content["issues"]
        assert name in result.structured_content["message"]
        assert json.loads(_text(result)) == result.structured_content


def test_the_skipped_tools_notice_names_tools_this_sign_in_cannot_call(monkeypatch):
    monkeypatch.setattr(
        operation_tools, "requested_tools", lambda: ["listPosts", "sendMessage"]
    )
    transform = operation_tools.OperationToolsTransform(
        operations=SPEC.operations, tool_of=lambda _operation: None, other_tools=()
    )
    notice = transform.skipped_tools_notice(lambda operation_id: operation_id != "sendMessage")
    assert notice is not None
    assert "send_message (this sign-in cannot call it)" in notice
    assert "list_posts" not in notice
