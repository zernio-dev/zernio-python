from __future__ import annotations

import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.v2 import execute, server
from late.mcp.v2.server import PINNED_OPERATIONS, v2_mcp
from late.mcp.v2.slim import DEFAULT_LIMITS, SLIM_VIEWS, listed_with_agent_defaults
from late.mcp.v2.spec import index_spec, read_snapshot

API = execute.DEFAULT_API_URL
SPEC = index_spec(read_snapshot(), source="snapshot")
PAGE = {"nextCursor": "c2", "hasMore": True}


@pytest.fixture(autouse=True)
def _signed_in(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "sk_test")


async def _call(name: str, arguments: dict) -> dict:
    async with Client(v2_mcp) as client:
        result = await client.call_tool(name, arguments, raise_on_error=False)
    assert not result.is_error, result.content[0].text
    answer: dict = json.loads(result.content[0].text)
    return answer


async def _listed() -> dict:
    async with Client(v2_mcp) as client:
        return {tool.name: tool.inputSchema for tool in await client.list_tools()}


def test_every_pinned_cursor_list_has_a_default_limit():
    paginated = {
        op for op in PINNED_OPERATIONS if SPEC.operations[op].pagination == "cursor"
    }
    assert paginated == set(DEFAULT_LIMITS)
    assert all(20 <= limit <= 25 for limit in DEFAULT_LIMITS.values())


async def test_listed_list_tools_say_their_default_limit_and_only_slim_reads_take_view():
    listed = await _listed()
    posts = listed["list_posts"]["properties"]
    assert posts["limit"]["default"] == 20
    assert "Defaults to 20 here." in posts["limit"]["description"]
    assert "view" not in posts
    messages = listed["list_conversation_messages"]["properties"]
    assert messages["view"]["enum"] == ["slim", "full"]
    assert {
        name for name, schema in listed.items() if "view" in schema["properties"]
    } == {
        "list_conversation_messages",
        "list_post_comments",
        "list_commented_posts",
        "get_post_metrics",
    }
    assert set(SLIM_VIEWS) == {
        "listConversationMessages",
        "listPostComments",
        "listCommentedPosts",
        "getPostMetrics",
    }


@respx.mock
async def test_a_list_without_limit_sends_the_default_and_a_sent_limit_wins():
    route = respx.get(f"{API}/posts").mock(
        return_value=httpx.Response(200, json={"data": [], "pagination": PAGE})
    )
    await _call("list_posts", {})
    await _call("list_posts", {"limit": 100})
    assert route.calls[0].request.url.params["limit"] == "20"
    assert route.calls[1].request.url.params["limit"] == "100"


@respx.mock
async def test_call_operation_sends_the_api_default_and_the_full_answer():
    row = {"id": "m1", "message": "hi", "senderId": "s1", "platform": "whatsapp"}
    route = respx.get(f"{API}/conversations/c1/messages").mock(
        return_value=httpx.Response(200, json={"data": [row], "pagination": PAGE})
    )
    async with Client(v2_mcp) as client:
        result = await client.call_tool(
            "call_operation",
            {
                "operation_id": "listConversationMessages",
                "arguments": {"conversationId": "c1"},
            },
        )
    assert "limit" not in route.calls[0].request.url.params
    assert json.loads(result.content[0].text)["data"] == [row]


MESSAGE = {
    "id": "m1",
    "conversationId": "c1",
    "accountId": "a1",
    "platform": "whatsapp",
    "direction": "incoming",
    "message": "hello",
    "senderId": "34600000000",
    "senderName": "Ana",
    "senderPhoneNumber": "+34600000000",
    "createdAt": "2026-12-01T10:00:00Z",
    "sentAt": "2026-12-01T10:00:00Z",
    "readAt": "2026-12-01T10:01:00Z",
    "attachments": [
        {
            "id": "f1",
            "type": "image",
            "url": "https://x/1.png",
            "previewUrl": "https://x/p.png",
            "refreshUrl": "https://x/r",
            "mimeType": "image/png",
        }
    ],
    "storyReply": {"storyId": "s1", "storyUrl": "https://x/s"},
    "editHistory": [{"text": "helo", "editedAt": "2026-12-01T10:00:30Z"}],
    "metadata": {"emailSubject": "Hi"},
    "deliveryStatus": "read",
    "deliveryError": {
        "code": 131047,
        "title": "Re-engagement",
        "message": "Outside the 24 hour window",
    },
    "isEdited": False,
    "isDeleted": True,
    "editCount": 0,
}


@respx.mock
async def test_conversation_messages_keep_the_fields_an_agent_reads_and_full_keeps_all():
    route = respx.get(f"{API}/conversations/c1/messages").mock(
        return_value=httpx.Response(
            200,
            json={"data": [MESSAGE], "pagination": PAGE, "sortApplied": "sent-asc"},
        )
    )
    slim = await _call("list_conversation_messages", {"conversationId": "c1"})
    full = await _call(
        "list_conversation_messages", {"conversationId": "c1", "view": "full"}
    )
    assert slim == {
        "data": [
            {
                "id": "m1",
                "direction": "incoming",
                "message": "hello",
                "senderId": "34600000000",
                "senderName": "Ana",
                "createdAt": "2026-12-01T10:00:00Z",
                "attachments": [
                    {
                        "type": "image",
                        "url": "https://x/1.png",
                        "refreshUrl": "https://x/r",
                    }
                ],
                "deliveryStatus": "read",
                "deliveryError": {
                    "code": 131047,
                    "message": "Outside the 24 hour window",
                },
                "storyReply": {"storyId": "s1", "storyUrl": "https://x/s"},
                "editHistory": [{"text": "helo", "editedAt": "2026-12-01T10:00:30Z"}],
                "metadata": {"emailSubject": "Hi"},
                "isDeleted": True,
            }
        ],
        "pagination": PAGE,
        "sortApplied": "sent-asc",
    }
    assert full["data"] == [MESSAGE]
    assert all("view" not in call.request.url.params for call in route.calls)
    assert all(call.request.url.params["limit"] == "25" for call in route.calls)


def _comment(index: int, **extra: object) -> dict:
    return {
        "id": f"c{index}",
        "platformCommentId": f"p{index}",
        "message": f"comment {index}",
        "createdTime": "2026-12-01T10:00:00Z",
        "from": {
            "id": "u1",
            "name": "Ana",
            "picture": "https://x/a.png",
            "isOwner": False,
        },
        "likeCount": 0,
        "replyCount": 0,
        "platform": "facebook",
        "url": None,
        "isHidden": False,
        "canReply": True,
        "canDelete": True,
        "canHide": True,
        "canLike": True,
        "isLiked": False,
        **extra,
    }


@respx.mock
async def test_post_comments_keep_three_replies_true_flags_and_the_author_name():
    replies = [_comment(index) for index in range(2, 7)]
    body = {
        "data": [_comment(1, replyCount=5, replies=replies)],
        "pagination": PAGE,
        "post": {"id": "post1", "content": "launch", "thumbnailUrl": "https://x/t.png"},
        "meta": {"platform": "facebook", "postId": "post1"},
    }
    respx.get(f"{API}/comments").mock(return_value=httpx.Response(200, json=body))
    answer = await _call("list_post_comments", {"postId": "post1", "accountId": "a1"})
    flags = {"canReply": True, "canDelete": True, "canHide": True, "canLike": True}
    expected_reply = {
        "platformCommentId": "p2",
        "message": "comment 2",
        "createdTime": "2026-12-01T10:00:00Z",
        "from": {"id": "u1", "name": "Ana"},
        "likeCount": 0,
        "replyCount": 0,
        **flags,
    }
    first = answer["data"][0]
    assert first["replyCount"] == 5
    assert [reply["id"] for reply in first["replies"]] == ["c2", "c3", "c4"]
    assert first["repliesHasMore"] is True
    assert {k: v for k, v in first["replies"][0].items() if k != "id"} == expected_reply
    assert answer["post"] == {"id": "post1", "content": "launch"}
    assert answer["meta"] == body["meta"]


@respx.mock
async def test_commented_posts_cut_long_content_and_drop_pictures():
    row = {
        "id": "p1",
        "accountId": "a1",
        "platform": "facebook",
        "content": "x" * 400,
        "picture": "https://x/p.png",
        "commentCount": 3,
    }
    meta = {
        "accountsQueried": 2,
        "accountsFailed": 1,
        "failedAccounts": [{"accountId": "a2", "error": "Failed"}],
        "accountsSkipped": [{"accountId": "a3", "platform": "sms"}],
        "lastUpdated": "2026-12-07T12:00:00Z",
    }
    respx.get(f"{API}/comments/posts").mock(
        return_value=httpx.Response(
            200, json={"data": [row], "pagination": PAGE, "meta": meta}
        )
    )
    answer = await _call("list_commented_posts", {})
    assert answer["data"] == [
        {
            "id": "p1",
            "accountId": "a1",
            "platform": "facebook",
            "content": "x" * 280,
            "commentCount": 3,
            "contentTruncated": True,
        }
    ]
    assert answer["meta"] == {
        key: value for key, value in meta.items() if key != "lastUpdated"
    }


@respx.mock
async def test_post_metrics_drop_urls_and_sync_details_but_keep_grouping_rows():
    post_row = {
        "postId": "p1",
        "externalPostId": None,
        "accountId": "a1",
        "profileId": "pr1",
        "platform": "facebook",
        "platformPostId": "fb1",
        "platformPostUrl": "https://facebook.com/fb1",
        "publishedAt": "2026-10-09T14:21:06Z",
        "lastSyncedAt": "2026-12-06T16:48:14Z",
        "syncStatus": "synced",
        "isOwner": True,
        "metrics": {"impressions": 1800, "likes": 3},
        "post": {
            "content": "launch",
            "thumbnailUrl": "https://x/t.png",
            "mediaItems": [{"url": "https://x/1.png"}],
        },
    }
    grouped_row = {"dayOfWeek": 1, "hour": 9, "postCount": 4, "metrics": {"likes": 10}}
    respx.get(f"{API}/metrics/posts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [post_row, grouped_row],
                "pagination": PAGE,
                "meta": {"entity": "posts"},
            },
        )
    )
    answer = await _call("get_post_metrics", {"accountId": "a1", "include": "post"})
    assert answer["data"] == [
        {
            "postId": "p1",
            "accountId": "a1",
            "platform": "facebook",
            "platformPostId": "fb1",
            "publishedAt": "2026-10-09T14:21:06Z",
            "syncStatus": "synced",
            "metrics": {"impressions": 1800, "likes": 3},
            "post": {"content": "launch"},
        },
        grouped_row,
    ]
    assert answer["meta"] == {"entity": "posts"}


@respx.mock
async def test_a_slim_read_that_answers_no_data_list_is_answered_as_is():
    respx.get(f"{API}/metrics/posts").mock(
        return_value=httpx.Response(200, json={"status": "queued"})
    )
    assert await _call("get_post_metrics", {"accountId": "a1"}) == {"status": "queued"}


@respx.mock
async def test_bluesky_comments_keep_the_ids_a_like_or_reply_needs_and_flag_unread_replies():
    bluesky = {
        "id": "at://did:plc:a/app.bsky.feed.post/1",
        "message": "nice",
        "createdTime": "2026-12-01T10:00:00Z",
        "from": {"id": "did:plc:a", "username": "ana.bsky.social"},
        "likeCount": 1,
        "replyCount": 2,
        "platform": "bluesky",
        "cid": "bafy1",
        "likeUri": "at://did:plc:me/app.bsky.feed.like/9",
        "rootUri": "at://did:plc:me/app.bsky.feed.post/0",
        "rootCid": "bafy0",
        "isLiked": True,
        "replies": [
            {
                "id": "at://did:plc:b/app.bsky.feed.post/2",
                "message": "agreed",
                "replyCount": 1,
                "cid": "bafy2",
            }
        ],
    }
    respx.get(f"{API}/comments").mock(
        return_value=httpx.Response(200, json={"data": [bluesky], "pagination": PAGE})
    )
    answer = await _call("list_post_comments", {"postId": "post1", "accountId": "a1"})
    row = answer["data"][0]
    assert {key: row[key] for key in ("cid", "likeUri", "rootUri", "rootCid")} == {
        "cid": "bafy1",
        "likeUri": "at://did:plc:me/app.bsky.feed.like/9",
        "rootUri": "at://did:plc:me/app.bsky.feed.post/0",
        "rootCid": "bafy0",
    }
    assert row["isLiked"] is True
    assert row["repliesHasMore"] is True
    assert row["replies"] == [
        {
            "id": "at://did:plc:b/app.bsky.feed.post/2",
            "message": "agreed",
            "replyCount": 1,
            "cid": "bafy2",
            "repliesHasMore": True,
        }
    ]


@respx.mock
async def test_comments_whose_replies_are_all_shown_carry_no_more_flag():
    reply = _comment(2)
    respx.get(f"{API}/comments").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [_comment(1, replyCount=1, replies=[reply])],
                "pagination": PAGE,
            },
        )
    )
    answer = await _call("list_post_comments", {"postId": "post1", "accountId": "a1"})
    assert "repliesHasMore" not in answer["data"][0]
    assert [shown["id"] for shown in answer["data"][0]["replies"]] == ["c2"]


@respx.mock
async def test_a_view_other_than_slim_or_full_is_refused_and_nothing_is_sent():
    route = respx.get(f"{API}/comments/posts").mock(
        return_value=httpx.Response(200, json={"data": [], "pagination": PAGE})
    )
    async with Client(v2_mcp) as client:
        result = await client.call_tool(
            "list_commented_posts", {"view": "summary"}, raise_on_error=False
        )
    assert result.is_error
    assert 'view must be "slim" or "full"' in result.content[0].text
    assert route.call_count == 0


async def test_post_metrics_explain_all_profile_lists_before_the_first_call():
    async with Client(v2_mcp) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
    posts = tools["get_post_metrics"]
    assert "syncStatus=synced" in posts.description
    assert "sort=likes-desc" in posts.description
    assert "groupBy=dayOfWeek,hour" in posts.description
    assert "accountId or profileId" in posts.description
    assert "syncStatus=synced" not in tools["get_account_metrics"].description


async def test_post_metrics_profile_hint_does_not_promise_an_unfiltered_list():
    fields = (await _listed())["get_post_metrics"]["properties"]
    hint = fields["profileId"]["description"]
    assert "syncStatus=synced" in hint
    assert "without any other id" not in hint
    assert "default" not in fields["syncStatus"]


@pytest.mark.parametrize(
    "filters",
    [
        {"syncStatus": "synced"},
        {"sort": "likes-desc"},
        {"profileId": "p1"},
        {"accountId": "a1"},
        {"groupBy": "dayOfWeek,hour"},
    ],
)
@respx.mock
async def test_post_metrics_send_only_the_chosen_filters(filters):
    route = respx.get(f"{API}/metrics/posts").respond(200, json={"data": []})
    await _call("get_post_metrics", filters)
    assert route.call_count == 1
    assert dict(route.calls[0].request.url.params) == {**filters, "limit": "20"}


def test_post_metrics_preserve_current_profile_guidance():
    hint = "Use syncStatus=synced without any other id to list all profiles by date."
    field = {"type": "string", "description": hint}
    schema = {"properties": {"profileId": field}}
    listed = listed_with_agent_defaults("getPostMetrics", schema)
    assert listed["properties"]["profileId"]["description"] == hint


def test_post_metrics_sort_hint_preserves_every_direction_and_new_sorts():
    schema = server.Executor(SPEC).schemas.listed_schema("getPostMetrics")
    original = schema["properties"]["sort"]["description"]
    listed = listed_with_agent_defaults("getPostMetrics", schema)
    hint = listed["properties"]["sort"]["description"]
    assert len(hint) < 300
    assert "-asc" in hint and "-desc" in hint and "likes-desc" in hint
    fields = hint.split(" to ")[-1].rstrip(".").split(", ")
    assert {f"{name}-{order}" for name in fields for order in ("asc", "desc")} == set(
        original.split("Values: ")[1].rstrip(".").split(", ")
    )
    assert schema["properties"]["sort"]["description"] == original

    unpaired = {"description": original.replace("views-asc, ", "")}
    newer = {"properties": {"sort": unpaired}}
    updated = listed_with_agent_defaults("getPostMetrics", newer)
    assert updated["properties"]["sort"] == unpaired
