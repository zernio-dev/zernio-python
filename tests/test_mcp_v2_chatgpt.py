from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.chatgpt_server import API_BASE
from late.mcp.http_server import build_app
from late.mcp.v2 import chatgpt, execute, server
from late.mcp.v2.chatgpt import (
    CHATGPT_OPERATIONS,
    WRITE_EFFECTS,
    build_default_chatgpt_server,
    chatgpt_scopes,
    is_chatgpt_read,
    v2_chatgpt_mcp,
)
from late.mcp.v2.chatgpt_shaped import SHAPED_OPERATIONS
from late.mcp.v2.input_schema import tool_name
from late.mcp.v2.spec import LoadedSpec, index_spec, read_snapshot

API = execute.DEFAULT_API_URL
SPEC = index_spec(read_snapshot(), source="snapshot")
SHAPED = list(SHAPED_OPERATIONS)


def _account(account_id: str, platform: str, status: str = "connected") -> dict:
    return {
        "id": account_id,
        "platform": platform,
        "profileId": "prof_1",
        "platformUserId": "pu",
        "username": f"demo_{platform}",
        "displayName": "Demo",
        "profilePicture": None,
        "profileUrl": f"https://{platform}.example/demo",
        "status": status,
        "platformStatus": "active",
        "parentAccountId": None,
        "createdAt": "2026-01-01",
        "updatedAt": "2026-01-01",
    }


ACCOUNTS = {
    "data": [
        _account("acc_tw", "twitter"),
        _account("acc_ig", "instagram", status="disconnected"),
        _account("acc_ads", "metaads"),
    ],
    "pagination": {"nextCursor": None, "hasMore": False},
}


def _post(status: str) -> dict:
    return {
        "id": "post_1",
        "status": status,
        "title": None,
        "content": "Hello",
        "scheduledFor": "2030-01-01T09:00:00Z",
        "timezone": "UTC",
        "mediaItems": [],
        "platforms": [
            {
                "id": "leg_1",
                "accountId": "acc_tw",
                "platform": "twitter",
                "status": status,
                "publishedAt": None,
                "platformPostUrl": None,
                "error": None,
            }
        ],
    }


@pytest.fixture(autouse=True)
def _signed_in(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "sk_test")


async def _tools():
    async with Client(v2_chatgpt_mcp) as client:
        return await client.list_tools()


async def _call(name: str, arguments: dict):
    async with Client(v2_chatgpt_mcp) as client:
        return await client.call_tool(name, arguments, raise_on_error=False)


def _text(result) -> str:
    return result.content[0].text


def test_every_curated_operation_is_in_the_spec():
    assert [op for op in CHATGPT_OPERATIONS if op not in SPEC.operations] == []
    assert len(CHATGPT_OPERATIONS) == len(set(CHATGPT_OPERATIONS))


def test_every_listed_write_says_what_it_does():
    writes = [
        op for op in CHATGPT_OPERATIONS if not is_chatgpt_read(SPEC.operations[op])
    ]
    assert sorted(writes) == sorted(WRITE_EFFECTS)


async def test_the_list_is_the_hand_shaped_tools_then_the_curated_operations():
    names = [tool.name for tool in await _tools()]

    assert names[: len(SHAPED)] == SHAPED
    assert names[len(SHAPED) :] == [tool_name(op) for op in CHATGPT_OPERATIONS]
    assert len(names) == len(set(names))
    assert not {"call_operation", "search_operations"} & set(names)


async def test_every_tool_is_fully_annotated_and_declares_its_oauth_scopes():
    for tool in await _tools():
        hints = tool.annotations
        assert hints.read_only_hint is not None, tool.name
        assert hints.destructive_hint is not None, tool.name
        assert hints.open_world_hint is not None, tool.name
        [scheme] = tool.meta["securitySchemes"]
        assert scheme["type"] == "oauth2", tool.name
        assert set(scheme["scopes"]) <= set(chatgpt_scopes(SPEC)), tool.name


async def test_reads_declare_the_read_scope_and_writes_the_write_scope():
    scopes = {
        tool.name: tool.meta["securitySchemes"][0]["scopes"] for tool in await _tools()
    }

    assert scopes["list_conversations"] == ["messaging:read"]
    assert scopes["send_message"] == ["messaging:write", "accounts:read"]
    assert scopes["list_posts"] == ["posts:read"]
    assert scopes["schedule_post"] == ["posts:write", "accounts:read"]
    assert scopes["update_scheduled_post"] == ["posts:write"]


async def test_the_profile_tool_is_marked_for_openai():
    [profile] = [tool for tool in await _tools() if tool.name == "get_profile"]
    assert profile.meta["openai/profile"] is True


@respx.mock
async def test_get_profile_reads_the_v1_verify_that_accepts_oauth_tokens(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "late_at_oauth_token")
    v1_verify = respx.get(f"{API_BASE}/v1/auth/verify").mock(
        return_value=httpx.Response(
            200, json={"userId": "u1", "name": "Ana", "email": "ana@example.com"}
        )
    )
    v2_verify = respx.get(f"{API}/auth/verify")

    result = await _call("get_profile", {})

    assert not v2_verify.called
    assert (
        v1_verify.calls.last.request.headers["Authorization"]
        == "Bearer late_at_oauth_token"
    )
    assert result.structured_content == {
        "id": "u1",
        "name": "Ana",
        "email": "ana@example.com",
    }


@respx.mock
async def test_list_social_accounts_hides_ad_accounts_and_flags_disconnected_ones():
    respx.get(f"{API}/accounts").mock(return_value=httpx.Response(200, json=ACCOUNTS))

    result = await _call("list_social_accounts", {})

    accounts = result.structured_content["accounts"]
    assert [a["id"] for a in accounts] == ["acc_tw", "acc_ig"]
    assert "1 of 2 connected" in result.content[0].text
    assert "https://zernio.com/dashboard/connections" in result.content[0].text
    assert accounts[1]["status"] == "needs_reconnection"
    assert set(accounts[0]) <= {
        "id",
        "platform",
        "username",
        "display_name",
        "status",
        "profile_url",
    }


@respx.mock
async def test_schedule_post_sends_explicit_targets_and_utc_time():
    respx.get(f"{API}/accounts/acc_tw").mock(
        return_value=httpx.Response(200, json=_account("acc_tw", "twitter"))
    )
    respx.get(f"{API}/accounts").mock(return_value=httpx.Response(200, json=ACCOUNTS))
    created = respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(201, json=_post("scheduled"))
    )

    result = await _call(
        "schedule_post",
        {
            "content": "Hello",
            "account_ids": ["acc_tw"],
            "scheduled_for": "2030-01-01T10:00:00+01:00",
        },
    )

    assert not result.is_error, _text(result)
    request = created.calls.last.request
    assert json.loads(request.content) == {
        "content": "Hello",
        "platforms": [{"platform": "twitter", "accountId": "acc_tw"}],
        "scheduledFor": "2030-01-01T09:00:00Z",
        "timezone": "UTC",
    }
    assert request.headers["Idempotency-Key"]
    assert result.structured_content["post"]["targets"][0]["username"] == "demo_twitter"


@respx.mock
async def test_schedule_post_refuses_an_unknown_account_and_creates_nothing():
    respx.get(f"{API}/accounts/acc_gone").mock(
        return_value=httpx.Response(404, json={"error": {"code": "not_found"}})
    )
    created = respx.post(f"{API}/posts")

    result = await _call(
        "schedule_post",
        {
            "content": "Hello",
            "account_ids": ["acc_gone"],
            "scheduled_for": "2030-01-01T10:00:00+01:00",
        },
    )

    assert result.is_error
    assert "Unknown account id(s): acc_gone" in _text(result)
    assert not created.called


@respx.mock
async def test_schedule_post_rejects_missing_timezone_before_api_calls():
    account_lookup = respx.get(f"{API}/accounts/acc_tw")
    created = respx.post(f"{API}/posts")

    result = await _call(
        "schedule_post",
        {
            "content": "Hello",
            "account_ids": ["acc_tw"],
            "scheduled_for": "2030-01-01T10:00:00",
        },
    )

    assert result.is_error
    assert "timezone" in _text(result)
    assert not account_lookup.called
    assert not created.called


@respx.mock
async def test_schedule_post_derives_summary_verb_from_api_status():
    respx.get(f"{API}/accounts/acc_tw").mock(
        return_value=httpx.Response(200, json=_account("acc_tw", "twitter"))
    )
    respx.get(f"{API}/accounts").mock(return_value=httpx.Response(200, json=ACCOUNTS))
    respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(201, json=_post("draft"))
    )

    result = await _call(
        "schedule_post",
        {
            "content": "Hello",
            "account_ids": ["acc_tw"],
            "scheduled_for": "2030-01-01T10:00:00+01:00",
        },
    )

    assert not result.is_error
    assert _text(result).startswith("Saved post post_1 (draft)")
    assert not _text(result).startswith("Scheduled")


@respx.mock
async def test_publish_post_now_is_explicit():
    respx.get(f"{API}/accounts/acc_tw").mock(
        return_value=httpx.Response(200, json=_account("acc_tw", "twitter"))
    )
    respx.get(f"{API}/accounts").mock(return_value=httpx.Response(200, json=ACCOUNTS))
    created = respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(201, json=_post("publishing"))
    )

    await _call("publish_post_now", {"content": "Hello", "account_ids": ["acc_tw"]})

    assert json.loads(created.calls.last.request.content)["publishNow"] is True


@pytest.mark.parametrize("tool", ["update_scheduled_post", "cancel_scheduled_post"])
@respx.mock
async def test_update_and_cancel_refuse_published_posts(tool):
    respx.get(f"{API}/posts/post_1").mock(
        return_value=httpx.Response(200, json=_post("published"))
    )
    changed = respx.route(method__in=["PATCH", "DELETE"])

    result = await _call(
        tool,
        {"post_id": "post_1", "content": "New"}
        if tool == "update_scheduled_post"
        else {"post_id": "post_1"},
    )

    assert result.is_error
    assert "is published and cannot be" in _text(result)
    assert not changed.called


@respx.mock
async def test_retry_failed_post_starts_the_retry_and_answers_the_post():
    retry = respx.post(f"{API}/posts/post_1/retries").mock(
        return_value=httpx.Response(
            202,
            json={
                "id": "job_9",
                "status": "queued",
                "progress": {"done": 0, "total": 1},
            },
        )
    )
    respx.get(f"{API}/posts/post_1").mock(
        return_value=httpx.Response(200, json=_post("publishing"))
    )
    respx.get(f"{API}/accounts").mock(return_value=httpx.Response(200, json=ACCOUNTS))

    result = await _call("retry_failed_post", {"post_id": "post_1"})

    assert json.loads(retry.calls.last.request.content) == {}
    assert "Retry job job_9 is running." in _text(result)
    assert result.structured_content["post"]["status"] == "publishing"


@respx.mock
async def test_get_post_analytics_sums_the_publications():
    rows = [
        {
            "platform": "twitter",
            "platformPostUrl": "https://x.com/1",
            "syncStatus": "synced",
            "publishedAt": "2026-12-01T10:00:00Z",
            "metrics": {"impressions": 10, "likes": 2, "engagementRate": 5.0},
        },
        {
            "platform": "threads",
            "platformPostUrl": None,
            "syncStatus": "pending",
            "publishedAt": "2026-12-01T10:01:00Z",
            "metrics": {"impressions": 5, "likes": None},
        },
    ]
    route = respx.get(f"{API}/metrics/posts").mock(
        side_effect=[
            httpx.Response(200, json={"data": rows}),
            httpx.Response(200, json={"data": [{"metrics": {"engagementRate": 3.2}}]}),
        ]
    )

    result = await _call("get_post_analytics", {"post_id": "post_1"})

    publications, pooled = (dict(call.request.url.params) for call in route.calls)
    assert publications == {"postId": "post_1", "include": "post"}
    assert pooled == {
        "postId": "post_1",
        "groupBy": "post",
        "metrics": "engagementRate",
    }
    analytics = result.structured_content
    assert analytics["metrics"]["impressions"] == 15
    assert analytics["metrics"]["likes"] == 2
    assert analytics["metrics"]["engagement_rate"] == 3.2
    assert analytics["sync_status"] == "pending"
    assert [p["platform"] for p in analytics["platforms"]] == ["twitter", "threads"]


@respx.mock
async def test_best_time_without_an_account_reads_the_posting_accounts():
    respx.get(f"{API}/accounts").mock(return_value=httpx.Response(200, json=ACCOUNTS))
    slots = [
        {"dayOfWeek": 1, "hour": 9, "postCount": 3, "metrics": {"engagementRate": 2.5}},
        {
            "dayOfWeek": 7,
            "hour": 18,
            "postCount": 4,
            "metrics": {"engagementRate": 4.0},
        },
    ]
    route = respx.get(f"{API}/metrics/posts").mock(
        return_value=httpx.Response(200, json={"data": slots})
    )

    result = await _call("get_best_time_to_post", {})

    params = dict(route.calls.last.request.url.params)
    assert params["accountId"] == "acc_tw,acc_ig"
    assert params["groupBy"] == "dayOfWeek,hour"
    best = result.structured_content
    assert [(s["day"], s["hour_utc"]) for s in best["slots"]] == [
        ("Sunday", 18),
        ("Monday", 9),
    ]
    assert best["based_on_posts"] == 7


@respx.mock
async def test_get_account_analytics_reads_days_and_platform_totals():
    route = respx.get(f"{API}/metrics/accounts").mock(
        side_effect=[
            httpx.Response(
                200,
                json={
                    "data": [
                        {"date": "2026-12-01", "metrics": {"postCount": 2, "likes": 4}}
                    ]
                },
            ),
            httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "date": "2026-11-07",
                            "platform": "twitter",
                            "metrics": {"postCount": 2, "impressions": 30},
                        }
                    ]
                },
            ),
        ]
    )

    result = await _call("get_account_analytics", {"account_id": "acc_tw"})

    assert len(route.calls) == 2
    first, second = (dict(call.request.url.params) for call in route.calls)
    assert "cursor" not in first and "cursor" not in second
    assert first["accountId"] == second["accountId"] == "acc_tw"
    assert (first["groupBy"], first["granularity"]) == ("none", "day")
    assert (
        first["metrics"]
        == second["metrics"]
        == ("postCount,impressions,reach,likes,comments,shares,saves,clicks,views")
    )
    assert first["attribution"] == "publish"
    assert (second["groupBy"], second["granularity"]) == ("platform", "total")
    analytics = result.structured_content
    assert analytics["days"][0]["post_count"] == 2
    assert analytics["platform_totals"][0]["metrics"]["impressions"] == 30


@respx.mock
async def test_a_curated_operation_runs_against_the_v2_api():
    route = respx.get(f"{API}/conversations").mock(
        return_value=httpx.Response(
            200, json={"data": [], "pagination": {"nextCursor": None}}
        )
    )

    result = await _call("list_conversations", {})

    assert not result.is_error, _text(result)
    assert route.called


@asynccontextmanager
async def _http():
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as http,
    ):
        yield http


async def test_v2_chatgpt_has_its_own_protected_resource_metadata():
    async with _http() as http:
        metadata = await http.get("/.well-known/oauth-protected-resource/v2/chatgpt")
        challenge = await http.post(
            "/v2/chatgpt",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
            headers={"Accept": "application/json, text/event-stream"},
        )

    assert metadata.status_code == 200
    assert metadata.json()["resource"] == "https://mcp.zernio.com/v2/chatgpt"
    assert metadata.json()["scopes_supported"] == chatgpt_scopes(SPEC)
    assert challenge.status_code == 401
    assert (
        "oauth-protected-resource/v2/chatgpt" in challenge.headers["www-authenticate"]
    )


@pytest.mark.parametrize(
    ("to_date", "refused"), [("2027-01-01", False), ("2027-01-02", True)]
)
@respx.mock
async def test_get_account_analytics_reads_at_most_366_days(to_date, refused):
    route = respx.get(f"{API}/metrics/accounts").mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    result = await _call(
        "get_account_analytics",
        {"account_id": "acc_tw", "from_date": "2026-01-01", "to_date": to_date},
    )

    assert result.is_error is refused
    if refused:
        assert "from_date to to_date covers 367 days" in _text(result)
        assert not route.called
    else:
        assert len(route.calls) == 2


async def test_get_account_analytics_names_the_tool_argument_in_a_date_error():
    result = await _call("get_account_analytics", {"from_date": "01/12/2026"})

    assert result.is_error
    assert "from_date must be a date as YYYY-MM-DD" in _text(result)


@pytest.mark.parametrize(
    ("status", "starts_now"), [("scheduled", True), ("failed", False)]
)
@respx.mock
async def test_list_posts_with_status_and_account_sends_a_31_day_window(
    status, starts_now
):
    route = respx.get(f"{API}/posts").mock(
        return_value=httpx.Response(200, json={"data": [], "pagination": {}})
    )

    await _call("list_posts", {"status": status, "account_id": "acc_tw"})

    params = dict(route.calls.last.request.url.params)
    start = datetime.fromisoformat(params["fromDate"].replace("Z", "+00:00"))
    end = datetime.fromisoformat(params["toDate"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    assert end - start == timedelta(days=31)
    assert abs(((start if starts_now else end) - now).total_seconds()) < 60


@respx.mock
async def test_list_posts_with_status_only_sends_no_window():
    route = respx.get(f"{API}/posts").mock(
        return_value=httpx.Response(200, json={"data": [], "pagination": {}})
    )

    await _call("list_posts", {"status": "failed"})

    assert "fromDate" not in dict(route.calls.last.request.url.params)


@respx.mock
async def test_list_posts_reads_the_total_count_the_api_answers():
    respx.get(f"{API}/posts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [],
                "pagination": {
                    "nextCursor": None,
                    "hasMore": False,
                    "total": {"count": 9, "precision": "exact"},
                },
            },
        )
    )

    result = await _call("list_posts", {"limit": 2})

    assert not result.is_error
    assert result.structured_content["total"] == 9


async def test_list_posts_says_drafts_without_a_time_need_no_account_filter():
    [tool] = [t for t in await _tools() if t.name == "list_posts"]

    assert "leave account_id out to list every draft" in tool.description


async def test_creating_a_broadcast_is_not_listed_as_in_v1_chatgpt():
    assert "createBroadcast" not in CHATGPT_OPERATIONS
    assert tool_name("createBroadcast") not in [tool.name for tool in await _tools()]


async def test_creating_or_updating_an_automation_is_not_listed_as_in_v1_chatgpt():
    names = [tool.name for tool in await _tools()]

    for operation_id in ("createAutomation", "updateAutomation"):
        assert operation_id in SPEC.operations
        assert operation_id not in CHATGPT_OPERATIONS
        assert tool_name(operation_id) not in names


async def _listed(name: str) -> dict:
    return next(tool for tool in await _tools() if tool.name == name).input_schema


async def test_send_message_lists_no_sms_or_rcs_field_or_channel():
    body = (await _listed("send_message"))["properties"]["body"]["properties"]

    assert [f for f in ("mediaUrls", "sendAt", "rcs") if f in body] == []
    assert body["channel"]["enum"] == ["imessage", "whatsapp"]
    assert "SMS and RCS accounts are refused" in body["accountId"]["description"]


def _sent_message():
    return respx.post(f"{API}/messages").mock(
        return_value=httpx.Response(200, json={"conversationId": "conv_1"})
    )


@respx.mock
@pytest.mark.parametrize(
    "body",
    [
        {"conversationId": "conv_1", "message": "Hi", "sendAt": "2030-01-01T09:00:00Z"},
        {"conversationId": "conv_1", "mediaUrls": ["https://example.com/a.png"]},
        {"conversationId": "conv_1", "rcs": {"fallbackText": "Hi"}},
        {"conversationId": "conv_1", "message": "Hi", "channel": "sms"},
        {"conversationId": "conv_1", "message": "Hi", "channel": "rcs"},
    ],
)
async def test_send_message_refuses_sms_and_rcs_fields_without_any_call(body):
    result = await _call("send_message", {"body": body})

    assert result.is_error
    assert "Nothing was sent" in _text(result)
    assert respx.calls.call_count == 0


@respx.mock
@pytest.mark.parametrize(
    "arguments",
    [
        {"conversationId": "conv_1", "message": "Hi", "channel": "sms"},
        {"body": {"conversationId": "conv_1", "message": "Hi"}, "channel": "rcs"},
        {"conversationId": "conv_1", "sendAt": "2030-01-01T09:00:00Z"},
    ],
)
async def test_send_message_refuses_sms_and_rcs_fields_sent_outside_body(arguments):
    result = await _call("send_message", arguments)

    assert result.is_error
    assert "Nothing was sent" in _text(result)
    assert respx.calls.call_count == 0


@respx.mock
async def test_send_message_refuses_a_conversation_and_an_account_together():
    result = await _call(
        "send_message",
        {"body": {"conversationId": "conv_1", "accountId": "acc_sms", "message": "Hi"}},
    )

    assert result.is_error
    assert "not both" in _text(result)
    assert respx.calls.call_count == 0


@respx.mock
@pytest.mark.parametrize("platform", ["sms", "rcs", "SMS"])
async def test_send_message_refuses_an_sms_or_rcs_conversation_after_one_read(
    platform,
):
    read = respx.get(f"{API}/conversations/conv_1").mock(
        return_value=httpx.Response(200, json={"id": "conv_1", "platform": platform})
    )
    sent = _sent_message()

    result = await _call(
        "send_message", {"body": {"conversationId": "conv_1", "message": "Hi"}}
    )

    assert result.is_error
    assert "billed per message" in _text(result)
    assert read.call_count == 1
    assert not sent.called


@respx.mock
@pytest.mark.parametrize("platform", ["sms", "rcs"])
async def test_send_message_refuses_starting_from_an_sms_or_rcs_account(platform):
    read = respx.get(f"{API}/accounts/acc_1").mock(
        return_value=httpx.Response(200, json=_account("acc_1", platform))
    )
    sent = _sent_message()

    result = await _call(
        "send_message",
        {"body": {"accountId": "acc_1", "to": "+15551234567", "message": "Hi"}},
    )

    assert result.is_error
    assert read.call_count == 1
    assert not sent.called


@respx.mock
async def test_send_message_refuses_when_the_platform_is_unknown():
    respx.get(f"{API}/conversations/conv_1").mock(
        return_value=httpx.Response(200, json={"id": "conv_1"})
    )
    sent = _sent_message()

    result = await _call(
        "send_message", {"body": {"conversationId": "conv_1", "message": "Hi"}}
    )

    assert result.is_error
    assert not sent.called


@respx.mock
async def test_send_message_on_whatsapp_sends_once_after_reading_the_conversation():
    respx.get(f"{API}/conversations/conv_1").mock(
        return_value=httpx.Response(200, json={"id": "conv_1", "platform": "whatsapp"})
    )
    sent = _sent_message()

    result = await _call(
        "send_message", {"body": {"conversationId": "conv_1", "message": "Hi"}}
    )

    assert not result.is_error, _text(result)
    assert sent.call_count == 1
    assert json.loads(sent.calls[0].request.content) == {
        "conversationId": "conv_1",
        "message": "Hi",
    }


async def test_update_campaign_lists_the_status_only():
    schema = await _listed("update_campaign")

    assert sorted(schema["properties"]) == ["body", "campaignId", "idempotencyKey", "stage"]
    assert schema["properties"]["body"]["properties"] == {
        "status": {"type": "string", "enum": ["active", "paused"]}
    }
    assert schema["properties"]["body"]["required"] == ["status"]
    assert "in the body" not in schema["properties"]["stage"]["description"]


@respx.mock
@pytest.mark.parametrize(
    "arguments",
    [
        {"campaignId": "c_1", "body": {"budget": {"amount": 50, "type": "daily"}}},
        {"campaignId": "c_1", "body": {"status": "active", "bidAmount": 2}},
        {"campaignId": "c_1", "body": {"status": "paused", "name": "New"}},
        {"campaignId": "c_1", "body": {"status": "paused", "stage": True}},
        {"campaignId": "c_1", "bidAmount": 2, "body": {"status": "paused"}},
        {"campaignId": "c_1", "status": "paused", "budget": {"amount": 50}},
        {"campaignId": "c_1", "body": {}},
    ],
)
async def test_update_campaign_refuses_anything_but_the_status_without_any_call(
    arguments,
):
    result = await _call("update_campaign", arguments)

    assert result.is_error
    assert "nothing was sent" in _text(result).lower()
    assert respx.calls.call_count == 0


@respx.mock
async def test_update_campaign_sends_the_status():
    route = respx.patch(f"{API}/campaigns/c_1").mock(
        return_value=httpx.Response(200, json={"id": "c_1", "status": "paused"})
    )

    result = await _call(
        "update_campaign", {"campaignId": "c_1", "body": {"status": "paused"}}
    )

    assert not result.is_error, _text(result)
    assert json.loads(route.calls[0].request.content) == {"status": "paused"}


def _spec_with(operations: dict) -> LoadedSpec:
    return LoadedSpec(source="live", operations=operations, schemas=SPEC.schemas)


async def _names(mcp) -> list[str]:
    async with Client(mcp) as client:
        return [tool.name for tool in await client.list_tools()]


async def test_a_listed_read_that_becomes_a_write_is_skipped_not_fatal(caplog):
    changed = replace(SPEC.operations["listConversations"], method="POST")
    spec = _spec_with({**SPEC.operations, "listConversations": changed})

    with caplog.at_level(logging.WARNING):
        names = await _names(build_default_chatgpt_server(spec))

    assert tool_name("listConversations") not in names
    assert tool_name("listPostComments") in names
    assert "listConversations is a write without WRITE_EFFECTS" in caplog.text


async def test_a_spec_missing_a_shaped_operation_lists_the_other_tools(caplog):
    operations = {k: v for k, v in SPEC.operations.items() if k != "getPost"}

    with caplog.at_level(logging.WARNING):
        names = await _names(build_default_chatgpt_server(_spec_with(operations)))

    assert "get_post" not in names
    assert "list_posts" in names
    assert "get_post needs ['getPost']" in caplog.text


async def test_a_live_spec_that_cannot_build_falls_back_to_the_snapshot(
    monkeypatch, caplog
):
    build = chatgpt.build_v2_chatgpt_server

    def refuse_live(spec: LoadedSpec):
        if spec.source == "live":
            raise LookupError("broken")
        return build(spec)

    monkeypatch.setattr(chatgpt, "build_v2_chatgpt_server", refuse_live)

    with caplog.at_level(logging.WARNING):
        names = await _names(build_default_chatgpt_server(_spec_with({})))

    assert names == await _names(v2_chatgpt_mcp)
    assert "cannot build the ChatGPT tools (broken), using the snapshot" in caplog.text


@respx.mock
async def test_chatgpt_operation_tools_answer_text_only():
    respx.get(url__startswith=execute.DEFAULT_API_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    result = await _call("list_conversations", {})
    assert not result.is_error
    assert result.structured_content is None


@respx.mock
async def test_list_social_accounts_empty_links_to_connections_and_rechecks():
    respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    result = await _call("list_social_accounts", {})

    assert result.structured_content["accounts"] == []
    text = result.content[0].text
    assert "https://zernio.com/dashboard/connections" in text
    assert "list_social_accounts" in text


@respx.mock
async def test_list_social_accounts_platform_filter_never_implies_empty_workspace():
    respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    result = await _call("list_social_accounts", {"platform": "instagram"})
    text = result.content[0].text
    assert "platform" in text and "without" in text
    assert "https://zernio.com/dashboard/connections" in text
    assert "No social accounts found" not in text


@respx.mock
async def test_list_social_accounts_all_connected_has_no_setup_link():
    respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(200, json={"data": [_account("acc_tw", "twitter")]})
    )
    result = await _call("list_social_accounts", {})
    text = result.content[0].text
    assert "1 of 1 connected" in text
    assert "dashboard/connections" not in text
