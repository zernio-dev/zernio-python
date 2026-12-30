"""Contract tests for the ChatGPT plugin surface (late.mcp.chatgpt_server).

OpenAI reviews exactly what tools/list advertises and what tools/call returns,
so these tests pin the reviewable contract: every tool carries all three hint
values plus a securitySchemes entry, the profile tool is marked, structured
results contain only the declared fields, and writes refuse the inputs that
sank the previous submissions (guessed accounts, silent publish, editing a
published post).
"""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp import auth, chatgpt_server
from late.mcp.chatgpt_server import chatgpt_mcp
from late.mcp.chatgpt_shapes import media_items_of
from late.mcp.chatgpt_tools import CHATGPT_GENERATED_TOOLS

API = chatgpt_server.API_BASE

ACCOUNTS = {
    "accounts": [
        {
            "_id": "acc_tw",
            "platform": "twitter",
            "username": "demo",
            "displayName": "Demo",
            "isActive": True,
            "enabled": True,
            "profileUrl": "https://x.com/demo",
            "userId": "u1",
            "profilePicture": "https://img",
            "createdAt": "2026-01-01",
        },
        {
            "_id": "acc_ig",
            "platform": "instagram",
            "username": "demo_ig",
            "isActive": True,
            "needsReconnection": True,
            "enabled": True,
        },
        {
            "_id": "acc_th",
            "platform": "threads",
            "username": "demo_th",
            "isActive": True,
            "enabled": True,
        },
        {
            "_id": "acc_ads",
            "platform": "metaads",
            "username": "ads",
            "isActive": True,
            "enabled": True,
        },
        {
            "_id": "acc_reddit_ads",
            "platform": "redditads",
            "username": "reddit_ads",
            "isActive": True,
            "enabled": True,
        },
        {
            "_id": "acc_off",
            "platform": "linkedin",
            "username": "off",
            "isActive": True,
            "enabled": False,
        },
    ]
}

POST = {
    "_id": "post_1",
    "userId": "u1",
    "content": "Hello",
    "status": "scheduled",
    "scheduledFor": "2030-01-01T09:00:00.000Z",
    "timezone": "UTC",
    "createdAt": "2026-01-01T00:00:00Z",
    "metadata": {"secret": 1},
    "mediaItems": [{"type": "image", "url": "https://cdn/x.png", "size": 12}],
    "platforms": [
        {
            "platform": "twitter",
            "accountId": {
                "_id": "acc_tw",
                "username": "demo",
                "profilePicture": "https://img",
            },
            "status": "pending",
        }
    ],
}


@pytest.fixture(autouse=True)
def _api_key(monkeypatch):
    monkeypatch.setenv("ZERNIO_API_KEY", "sk_test")


async def _call(name: str, **args):
    async with Client(chatgpt_mcp) as client:
        return await client.call_tool(name, args, raise_on_error=False)


async def test_every_tool_is_fully_annotated_for_review():
    async with Client(chatgpt_mcp) as client:
        tools = [
            t for t in await client.list_tools() if t.name not in CHATGPT_GENERATED_TOOLS
        ]
    assert len(tools) == 13
    for tool in tools:
        hints = tool.annotations
        assert hints is not None, tool.name
        assert isinstance(hints.read_only_hint, bool), tool.name
        assert isinstance(hints.destructive_hint, bool), tool.name
        assert isinstance(hints.open_world_hint, bool), tool.name
        assert tool.meta and tool.meta["securitySchemes"][0]["type"] == "oauth2", (
            tool.name
        )
        assert tool.output_schema, tool.name
        assert tool.description and tool.description.startswith("Use this"), tool.name
    by_name = {t.name: t for t in tools}
    assert by_name["get_profile"].meta["openai/profile"] is True
    read_only = {n for n, t in by_name.items() if t.annotations.read_only_hint}
    assert read_only == {
        "get_profile",
        "list_social_accounts",
        "list_posts",
        "get_post",
        "validate_post",
        "get_post_analytics",
        "get_account_analytics",
        "get_best_time_to_post",
    }
    public_writes = {n for n, t in by_name.items() if t.annotations.open_world_hint}
    assert public_writes == {"schedule_post", "publish_post_now", "retry_failed_post"}
    assert by_name["schedule_post"].annotations.destructive_hint is False
    assert by_name["publish_post_now"].annotations.destructive_hint is True


async def test_schedule_post_definition_requires_explicit_confirmation():
    async with Client(chatgpt_mcp) as client:
        tools = {t.name: t for t in await client.list_tools()}

    tool = tools["schedule_post"]
    desc = (tool.description or "").lower()
    assert tool.annotations is not None
    assert tool.annotations.destructive_hint is False
    assert "before calling" in desc
    assert "list_social_accounts" in desc
    assert "exact post text" in desc
    assert "account names and platforms" in desc
    assert "date, time, and timezone" in desc
    assert "media" in desc and "title" in desc
    assert "explicit approval" in desc


@respx.mock
async def test_list_social_accounts_hides_ads_and_disabled_and_strips_internal_fields():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    result = await _call("list_social_accounts")
    accounts = result.structured_content["accounts"]
    assert [a["id"] for a in accounts] == ["acc_tw", "acc_ig", "acc_th"]
    assert "2 of 3 connected" in result.content[0].text
    assert "https://zernio.com/dashboard/connections" in result.content[0].text
    assert accounts[1]["status"] == "needs_reconnection"
    dumped = json.dumps(result.structured_content)
    assert (
        "profilePicture" not in dumped
        and "userId" not in dumped
        and "createdAt" not in dumped
    )


@respx.mock
async def test_get_post_unwraps_populated_account_and_keeps_only_declared_fields():
    respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": POST})
    )
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    result = await _call("get_post", post_id="post_1")
    post = result.structured_content["post"]
    assert post["targets"][0] == {
        "platform": "twitter",
        "account_id": "acc_tw",
        "username": "demo",
        "status": "pending",
    }
    assert post["media_urls"] == ["https://cdn/x.png"]
    dumped = json.dumps(result.structured_content)
    for leaked in ("userId", "metadata", "createdAt", "profilePicture", "secret"):
        assert leaked not in dumped


@respx.mock
async def test_get_post_takes_the_camelcase_post_id():
    respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": POST})
    )
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    result = await _call("get_post", postId="post_1")
    assert not result.is_error, result.content[0].text


@respx.mock
async def test_list_posts_clamps_an_oversized_limit_instead_of_rejecting_it():
    # ChatGPT regularly asks for more than 50 posts; the call used to fail
    # schema validation ("limit: less_than_equal") before reaching the API.
    route = respx.get(f"{API}/v1/posts").mock(
        return_value=httpx.Response(
            200, json={"posts": [POST], "pagination": {"total": 120}}
        )
    )
    result = await _call("list_posts", limit=100)
    assert not result.is_error, result.content
    assert route.calls.last.request.url.params["limit"] == "50"
    assert result.structured_content["total"] == 120
    text = result.content[0].text
    assert "1 of 120" in text
    assert "50 is the most one call returns" in text and "capped" in text


@respx.mock
async def test_list_posts_does_not_mention_clamping_for_a_normal_limit():
    route = respx.get(f"{API}/v1/posts").mock(
        return_value=httpx.Response(
            200, json={"posts": [POST], "pagination": {"total": 1}}
        )
    )
    result = await _call("list_posts", limit=10)
    assert route.calls.last.request.url.params["limit"] == "10"
    assert "capped" not in result.content[0].text


@respx.mock
async def test_schedule_post_requires_known_accounts_and_a_timezone():
    accounts = respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    create = respx.post(f"{API}/v1/posts")

    naive = await _call(
        "schedule_post",
        content="x",
        account_ids=["acc_tw"],
        scheduled_for="2030-01-01T09:00:00",
    )
    assert naive.is_error and "timezone" in naive.content[0].text

    blank_tz = await _call(
        "schedule_post",
        content="x",
        account_ids=["acc_tw"],
        scheduled_for="2030-01-01T09:00:00",
        timezone="   ",
    )
    assert blank_tz.is_error and "timezone" in blank_tz.content[0].text

    invalid_tz = await _call(
        "schedule_post",
        content="x",
        account_ids=["acc_tw"],
        scheduled_for="2030-01-01T09:00:00",
        timezone="Mars/Olympus",
    )
    assert invalid_tz.is_error and "Invalid timezone" in invalid_tz.content[0].text

    past = await _call(
        "schedule_post",
        content="x",
        account_ids=["acc_tw"],
        scheduled_for="2020-01-01T09:00:00Z",
    )
    assert past.is_error and "past" in past.content[0].text

    past_with_iana = await _call(
        "schedule_post",
        content="x",
        account_ids=["acc_tw"],
        scheduled_for="2020-01-01T09:00:00",
        timezone="Europe/Madrid",
    )
    assert past_with_iana.is_error and "past" in past_with_iana.content[0].text

    # Time/timezone validation happens before any API request.
    assert not accounts.called
    assert not create.called

    unknown = await _call(
        "schedule_post",
        content="x",
        account_ids=["nope"],
        scheduled_for="2030-01-01T09:00:00Z",
    )
    assert unknown.is_error and "Unknown account id" in unknown.content[0].text
    assert not create.called


@respx.mock
async def test_schedule_post_accepts_naive_time_with_explicit_iana_timezone():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json={"post": POST})
    )
    result = await _call(
        "schedule_post",
        content="Hello",
        account_ids=["acc_tw"],
        scheduled_for="2030-01-01T09:00:00",
        timezone="Europe/Madrid",
    )
    assert not result.is_error
    body = json.loads(create.calls[0].request.content)
    assert body.pop("externalId").startswith("chatgpt-")
    assert body == {
        "content": "Hello",
        "platforms": [{"platform": "twitter", "accountId": "acc_tw"}],
        "scheduledFor": "2030-01-01T09:00:00",
        "timezone": "Europe/Madrid",
    }
    assert result.content[0].text.startswith(
        "Scheduled post post_1 (scheduled) to twitter @demo for 2030-01-01T09:00:00.000Z."
    )


@pytest.mark.parametrize(
    ("status", "expected_verb"),
    [
        ("draft", "Saved"),
        ("publishing", "Submitted"),
        ("partial", "Partially published"),
        ("failed", "Created"),
        ("published", "Published"),
        ("unknown", "Created"),
    ],
)
@respx.mock
async def test_schedule_post_derives_summary_verb_from_api_status(
    status: str, expected_verb: str
):
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json={"post": {**POST, "status": status}})
    )

    result = await _call(
        "schedule_post",
        content="Hello",
        account_ids=["acc_tw"],
        scheduled_for="2030-01-01T09:00:00Z",
    )

    assert not result.is_error
    assert result.structured_content["post"]["status"] == status
    text = result.content[0].text
    assert text.startswith(f"{expected_verb} post post_1 ({status})")
    assert not text.startswith("Scheduled")
    assert " for 2030-01-01T09:00:00.000Z" not in text


@respx.mock
async def test_publish_post_now_derives_summary_verb_from_api_status():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json={"post": {**POST, "status": "partial"}})
    )

    result = await _call(
        "publish_post_now",
        content="Hello",
        account_ids=["acc_tw"],
    )

    assert not result.is_error
    text = result.content[0].text
    assert text.startswith("Partially published post post_1 (partial)")
    assert not text.startswith("Published ")


def _lose_the_create(lost: Exception | None = None, **saved):
    """The create loses its answer; the lookup finds it as saved, or not at all."""
    sent: list[dict] = []

    def lose(request):
        sent.append(json.loads(request.content))
        raise lost or httpx.ReadTimeout("")

    def look_up(request):
        assert request.url.params["externalId"] == sent[0]["externalId"]
        if not saved:
            return httpx.Response(200, json={"posts": []})
        found = {**POST, "externalId": sent[0]["externalId"], **saved}
        return httpx.Response(200, json={"posts": [found]})

    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    respx.post(f"{API}/v1/posts").mock(side_effect=lose)
    respx.get(f"{API}/v1/posts").mock(side_effect=look_up)
    return sent


@respx.mock
@pytest.mark.parametrize("lost", [httpx.ReadTimeout(""), httpx.ReadError("")])
@pytest.mark.parametrize("status", ["publishing", "scheduled"])
async def test_a_slow_publish_returns_the_post_id_and_says_not_to_publish_again(
    lost, status
):
    sent = _lose_the_create(lost, status=status)

    result = await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])

    text = result.content[0].text
    assert not result.is_error
    assert result.structured_content["post"]["id"] == "post_1"
    assert "Do not publish it again" in text
    assert f"post post_1 ({status})" in text
    assert len(sent) == 1


@respx.mock
async def test_a_slow_publish_that_just_finished_returns_its_result():
    _lose_the_create(status="published")

    result = await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])

    assert not result.is_error
    assert result.content[0].text.startswith("Published post post_1 (published)")


@respx.mock
@pytest.mark.parametrize("saved", [{}, {"externalId": "another-post"}])
async def test_a_lost_create_it_cannot_find_says_exactly_where_to_look(saved):
    sent = _lose_the_create(**saved)

    result = await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])

    text = result.content[0].text
    assert result.is_error
    assert "Do not send it again before checking" in text
    assert "list_posts with one of its account ids and status published" in text
    assert len(sent) == 1


@respx.mock
@pytest.mark.parametrize(
    "answer",
    [
        httpx.Response(200, json={}),
        httpx.Response(200, json={"posts": [None]}),
        httpx.Response(200, text="<html></html>"),
        httpx.Response(500, json={}),
    ],
    ids=["no posts", "empty post", "a web page", "an error"],
)
async def test_an_odd_lookup_answer_still_says_to_check_first(answer):
    _lose_the_create()
    respx.get(f"{API}/v1/posts").mock(return_value=answer)

    result = await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])

    assert result.is_error
    assert "Do not send it again before checking" in result.content[0].text


@respx.mock
async def test_every_create_carries_its_own_id():
    sent = _lose_the_create()

    await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])
    first = sent.pop()["externalId"]
    await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])

    assert first.startswith("chatgpt-")
    assert sent[0]["externalId"] != first


@respx.mock
async def test_a_lost_schedule_returns_the_saved_post():
    _lose_the_create(status="scheduled")

    result = await _call(
        "schedule_post",
        content="Hello",
        account_ids=["acc_tw"],
        scheduled_for="2030-01-01T09:00:00Z",
    )

    assert not result.is_error
    assert result.content[0].text.startswith("Scheduled post post_1")


@respx.mock
async def test_a_publish_with_no_time_left_is_not_sent(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(chatgpt_server.time, "monotonic", lambda: now[0])

    def slow_accounts(_request):
        now[0] += 38
        return httpx.Response(200, json=ACCOUNTS)

    respx.get(f"{API}/v1/accounts").mock(side_effect=slow_accounts)
    create = respx.post(f"{API}/v1/posts")

    result = await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])

    assert result.is_error
    assert "was not sent" in result.content[0].text
    assert not create.called


@respx.mock
async def test_a_real_refusal_still_arrives_as_the_apis_own_error():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(409, json={"error": "Already posted"})
    )

    result = await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])

    assert result.is_error
    assert result.content[0].text == "Already posted"


@respx.mock
async def test_a_call_that_never_left_says_nothing_was_sent():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    respx.post(f"{API}/v1/posts").mock(side_effect=httpx.ConnectTimeout(""))

    result = await _call("publish_post_now", content="Hello", account_ids=["acc_ig"])

    assert result.is_error
    assert "nothing was sent" in result.content[0].text


@respx.mock
async def test_a_lost_retry_says_not_to_publish_again_and_a_lost_edit_to_check():
    respx.post(f"{API}/v1/posts/post_1/retry").mock(side_effect=httpx.ReadTimeout(""))
    respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": POST})
    )
    respx.put(f"{API}/v1/posts/post_1").mock(side_effect=httpx.ReadTimeout(""))

    retried = await _call("retry_failed_post", post_id="post_1")
    edited = await _call("update_scheduled_post", post_id="post_1", content="Bye")

    assert "Do not retry it again" in retried.content[0].text
    assert "may have been applied" in edited.content[0].text


@respx.mock
async def test_a_lost_read_or_check_is_simply_tried_again():
    respx.get(f"{API}/v1/posts/post_1").mock(side_effect=httpx.ReadTimeout(""))
    respx.post(f"{API}/v1/tools/validate/post").mock(side_effect=httpx.ReadTimeout(""))
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )

    read = await _call("get_post", post_id="post_1")
    checked = await _call("validate_post", content="Hello", account_ids=["acc_ig"])

    for result in (read, checked):
        assert result.is_error
        assert "Try again in a moment" in result.content[0].text


@respx.mock
async def test_slow_account_lookups_leave_the_publish_less_time(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(chatgpt_server.time, "monotonic", lambda: now[0])
    waits: list[tuple[str, float]] = []

    def slow_accounts(_request):
        now[0] += 8
        return httpx.Response(200, json=ACCOUNTS)

    def never_answers(request):
        read = request.extensions["timeout"]["read"]
        waits.append((request.method, read))
        now[0] += read
        raise httpx.ReadTimeout("")

    respx.get(f"{API}/v1/accounts").mock(side_effect=slow_accounts)
    respx.post(f"{API}/v1/posts").mock(side_effect=never_answers)
    respx.get(f"{API}/v1/posts").mock(side_effect=never_answers)

    result = await _call(
        "publish_post_now", content="Hello", account_ids=["acc_tw", "acc_ig", "acc_th"]
    )

    assert result.is_error
    assert waits == [("POST", 19.0), ("GET", 5.0)]
    assert now[0] - 1000.0 <= 48


@respx.mock
async def test_schedule_post_sends_utc_time_and_explicit_targets():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json={"post": POST})
    )
    result = await _call(
        "schedule_post",
        content="Hello",
        account_ids=["acc_tw"],
        scheduled_for="2030-01-01T11:00:00+02:00",
        media_urls=["https://cdn/clip.mp4"],
    )
    assert not result.is_error
    body = json.loads(create.calls[0].request.content)
    assert body.pop("externalId").startswith("chatgpt-")
    assert body == {
        "content": "Hello",
        "platforms": [{"platform": "twitter", "accountId": "acc_tw"}],
        "scheduledFor": "2030-01-01T09:00:00Z",
        "timezone": "UTC",
        "mediaItems": [{"type": "video", "url": "https://cdn/clip.mp4"}],
    }
    assert "publishNow" not in body


@respx.mock
async def test_schedule_post_accepts_a_threads_account():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json={"post": POST})
    )
    result = await _call(
        "schedule_post",
        content="Hello",
        account_ids=["acc_th"],
        scheduled_for="2030-01-01T09:00:00Z",
    )
    assert not result.is_error
    body = json.loads(create.calls[0].request.content)
    assert body["platforms"] == [{"platform": "threads", "accountId": "acc_th"}]


@respx.mock
async def test_publish_now_is_explicit_and_never_implied_by_schedule_post():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json=ACCOUNTS)
    )
    create = respx.post(f"{API}/v1/posts").mock(
        return_value=httpx.Response(201, json={"post": {**POST, "status": "published"}})
    )
    result = await _call("publish_post_now", content="Hello", account_ids=["acc_tw"])
    assert not result.is_error
    assert json.loads(create.calls[0].request.content)["publishNow"] is True


@respx.mock
async def test_cancel_and_update_refuse_published_posts():
    respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": {**POST, "status": "published"}})
    )
    delete = respx.delete(f"{API}/v1/posts/post_1")
    cancelled = await _call("cancel_scheduled_post", post_id="post_1")
    assert cancelled.is_error and "published" in cancelled.content[0].text
    updated = await _call("update_scheduled_post", post_id="post_1", content="new")
    assert updated.is_error and "published" in updated.content[0].text
    assert not delete.called


@respx.mock
async def test_api_errors_surface_the_api_message_not_a_stack_trace():
    respx.get(f"{API}/v1/posts/missing").mock(
        return_value=httpx.Response(
            404, json={"error": {"code": "not_found", "message": "Post not found"}}
        )
    )
    result = await _call("get_post", post_id="missing")
    assert result.is_error
    assert result.content[0].text == "Post not found"


@respx.mock
async def test_retry_failed_post_surfaces_partial_207_message_and_error():
    retry = respx.post(f"{API}/v1/posts/post_1/retry").mock(
        return_value=httpx.Response(
            207,
            json={
                "post": POST,
                "message": "Retry completed for some platforms",
                "error": "LinkedIn needs reconnection",
            },
        )
    )

    result = await _call("retry_failed_post", post_id="post_1")

    assert retry.called
    assert not result.is_error
    summary = result.content[0].text
    assert "partial result" in summary
    assert "Retry completed for some platforms" in summary
    assert "API error: LinkedIn needs reconnection" in summary
    assert "Retried post post_1" in summary


@respx.mock
async def test_retry_failed_post_marks_207_partial_without_error_field():
    respx.post(f"{API}/v1/posts/post_1/retry").mock(
        return_value=httpx.Response(
            207,
            json={"post": POST, "message": "Retry completed for some platforms"},
        )
    )

    result = await _call("retry_failed_post", post_id="post_1")

    assert not result.is_error
    summary = result.content[0].text
    assert "partial result" in summary
    assert "Retry completed for some platforms" in summary
    assert "Retried post post_1" in summary


@respx.mock
@pytest.mark.parametrize(
    "api_message",
    ["Post retry successful", "Post retry in progress"],
)
async def test_retry_failed_post_200_success_message_has_no_partial_prefix(
    api_message: str,
):
    respx.post(f"{API}/v1/posts/post_1/retry").mock(
        return_value=httpx.Response(
            200,
            json={
                "post": {**POST, "status": "published"},
                "message": api_message,
            },
        )
    )

    result = await _call("retry_failed_post", post_id="post_1")

    assert not result.is_error
    summary = result.content[0].text
    assert "partial" not in summary.lower()
    assert summary.startswith(f"{api_message}. ")
    assert "Retried post post_1" in summary


@respx.mock
async def test_retry_failed_post_200_with_top_level_error_reports_partial():
    respx.post(f"{API}/v1/posts/post_1/retry").mock(
        return_value=httpx.Response(
            200,
            json={
                "post": POST,
                "message": "Post retry completed with issues",
                "error": "Twitter rate limited",
            },
        )
    )

    result = await _call("retry_failed_post", post_id="post_1")

    assert not result.is_error
    summary = result.content[0].text
    assert "partial result" in summary
    assert "Post retry completed with issues" in summary
    assert "API error: Twitter rate limited" in summary
    assert "Retried post post_1" in summary


@respx.mock
async def test_best_time_returns_named_days_best_first():
    respx.get(f"{API}/v1/analytics/best-time").mock(
        return_value=httpx.Response(
            200,
            json={
                "slots": [
                    {
                        "day_of_week": 0,
                        "hour": 9,
                        "avg_engagement": 1.5,
                        "post_count": 2,
                    },
                    {
                        "day_of_week": 6,
                        "hour": 18,
                        "avg_engagement": 4.25,
                        "post_count": 1,
                    },
                ]
            },
        )
    )
    result = await _call("get_best_time_to_post")
    slots = result.structured_content["slots"]
    assert slots[0] == {
        "day": "Sunday",
        "hour_utc": 18,
        "avg_engagement": 4.25,
        "post_count": 1,
    }
    assert result.structured_content["based_on_posts"] == 3


@respx.mock
async def test_an_api_401_evicts_the_cached_token_so_chatgpt_gets_a_401_and_refreshes():
    auth._VERIFIED_AT[auth.token_cache_key("sk_test")] = 0.0
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(401, json={"error": "Invalid API key"})
    )

    result = await _call("list_social_accounts")

    assert result.is_error
    assert auth.token_cache_key("sk_test") not in auth._VERIFIED_AT


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://x.com/a.mp4", {"type": "video", "url": "https://x.com/a.mp4"}),
        (
            "https://x.com/a.jpg?w=1",
            {"type": "image", "url": "https://x.com/a.jpg?w=1"},
        ),
        ("https://x.com/a.pdf", {"type": "document", "url": "https://x.com/a.pdf"}),
        (
            "https://drive.google.com/file/d/abc/view?usp=sharing",
            {"url": "https://drive.google.com/file/d/abc/view?usp=sharing"},
        ),
    ],
)
def test_media_items_only_type_what_the_extension_proves(url, expected):
    assert media_items_of([url]) == [expected]


@respx.mock
async def test_list_social_accounts_empty_links_to_connections_and_rechecks():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json={"accounts": []})
    )

    result = await _call("list_social_accounts")

    assert result.structured_content["accounts"] == []
    text = result.content[0].text
    assert "https://zernio.com/dashboard/connections" in text
    assert "list_social_accounts" in text


@respx.mock
async def test_list_social_accounts_empty_page_continues_before_suggesting_setup():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(
            200,
            json={
                "accounts": [{"_id": "ad", "platform": "metaads"}],
                "pagination": {"nextCursor": "page2"},
            },
        )
    )
    result = await _call("list_social_accounts")
    text = result.content[0].text
    assert "cursor=page2" in text
    assert "0 of 0" not in text
    assert "dashboard/connections" not in text
    assert result.structured_content["next_cursor"] == "page2"


@respx.mock
async def test_list_social_accounts_empty_last_page_does_not_restart_setup():
    respx.get(f"{API}/v1/accounts").mock(
        return_value=httpx.Response(200, json={"accounts": []})
    )
    result = await _call("list_social_accounts", cursor="page2")
    text = result.content[0].text
    assert "No more" in text
    assert "dashboard/connections" not in text
