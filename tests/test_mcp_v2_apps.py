from __future__ import annotations

import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp import hubspot
from late.mcp.v2 import execute, operation_tools, server
from late.mcp.v2.apps import APP_TOOLS, APP_URI, CONNECT_URL
from late.mcp.v2.server import build_v2_server
from late.mcp.v2.spec import index_spec, read_snapshot

API = execute.DEFAULT_API_URL
SPEC = index_spec(read_snapshot(), source="snapshot")
WIDGETS = [
    "zernio_open_app",
    "show_post_preview",
    "show_failed_posts",
    "show_analytics",
    "show_account_health",
    "show_ads_alerts",
    "show_inbox",
    "show_conversation",
    "show_post_comments",
]
V1_APP_ONLY = ["ui_reconnect_account", "ui_send_message", "ui_dismiss_ads_alert"]


@pytest.fixture(scope="module")
def app_server():
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("ZERNIO_MCP_APPS", "1")
        yield build_v2_server(SPEC)


@pytest.fixture(autouse=True)
def _signed_in(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "sk_test")


async def _call(app_server, name: str, arguments: dict):
    async with Client(app_server) as client:
        return await client.call_tool(name, arguments, raise_on_error=False)


def _sent(route) -> dict:
    return json.loads(route.calls.last.request.content)


def _params(route) -> dict:
    return dict(route.calls.last.request.url.params)


def _page(rows: list[dict], **extra) -> dict:
    return {"data": rows, "pagination": {"nextCursor": None, "hasMore": False}, **extra}


async def test_the_v2_server_has_no_app_unless_the_trial_is_on():
    async with Client(server.v2_mcp) as client:
        names = {tool.name for tool in await client.list_tools()}
        resources = {str(r.uri) for r in await client.list_resources()}
    assert not names & set(APP_TOOLS)
    assert APP_URI not in resources


async def test_tools_list_shows_the_twelve_app_tools_with_the_v2_app_meta(app_server):
    async with Client(app_server) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
        resources = {str(r.uri): r for r in await client.list_resources()}
        html = (await client.read_resource(APP_URI))[0].text
    assert set(WIDGETS + V1_APP_ONLY) <= set(APP_TOOLS) <= set(tools)
    for name in WIDGETS:
        assert tools[name].meta["ui"]["resourceUri"] == APP_URI
    for name in [n for n in APP_TOOLS if n.startswith("ui_")]:
        assert tools[name].meta["ui"]["visibility"] == ["app"]
    assert tools["zernio_open_app"].meta["openai/ui"] == {
        "entrypoints": [{"type": "global"}]
    }
    assert APP_URI in resources
    assert "ui_publish_post" in html and "posts_cross_post" not in html
    assert "__ZERNIO_ORIGIN__" not in html


async def test_tools_query_can_name_a_widget(app_server, monkeypatch):
    monkeypatch.setattr(
        operation_tools, "requested_tools", lambda: ["show_analytics", "listPosts"]
    )
    async with Client(app_server) as client:
        names = [tool.name for tool in await client.list_tools()]
    options = app_server._mcp_server.create_initialization_options()
    assert names == [
        "show_analytics",
        "list_posts",
        "search_operations",
        "call_operation",
        *(name for name in APP_TOOLS if name.startswith("ui_")),
    ]
    assert options.instructions == server.INSTRUCTIONS


async def test_naming_a_widget_also_lists_the_app_only_tools_behind_its_buttons(
    app_server, monkeypatch
):
    monkeypatch.setattr(
        operation_tools, "requested_tools", lambda: ["show_post_preview"]
    )
    async with Client(app_server) as client:
        names = [tool.name for tool in await client.list_tools()]
    assert names[0] == "show_post_preview"
    assert set(names[1:]) == {
        "search_operations",
        "call_operation",
        *(name for name in APP_TOOLS if name.startswith("ui_")),
    }


async def test_naming_only_operations_lists_no_app_tool(app_server, monkeypatch):
    monkeypatch.setattr(operation_tools, "requested_tools", lambda: ["listPosts"])
    async with Client(app_server) as client:
        names = [tool.name for tool in await client.list_tools()]
    assert names == ["list_posts", "search_operations", "call_operation"]


async def test_unknown_tool_hints_never_suggest_an_app_only_tool(app_server):
    async with Client(app_server) as client:
        result = await client.call_tool(
            "publish_post", {"content": "Hi"}, raise_on_error=False
        )
    assert result.is_error
    assert "ui_" not in result.content[0].text


async def test_hubspot_sees_no_app_tool_or_resource(app_server, monkeypatch):
    monkeypatch.setattr(hubspot, "is_hubspot_client", lambda: True)
    async with Client(app_server) as client:
        names = {tool.name for tool in await client.list_tools()}
        resources = {str(r.uri) for r in await client.list_resources()}
        refused = await client.call_tool("show_inbox", {}, raise_on_error=False)
    assert not names & set(APP_TOOLS)
    assert APP_URI not in resources
    assert refused.is_error


@respx.mock
async def test_a_failed_retry_answers_the_error_envelope_with_no_output_schema(
    app_server,
):
    respx.post(f"{API}/posts/post_1/retries").mock(
        return_value=httpx.Response(
            409,
            json={
                "error": {
                    "code": "conflict",
                    "type": "invalid_request_error",
                    "message": "Not failed.",
                }
            },
        )
    )
    async with Client(app_server) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
        result = await client.call_tool(
            "ui_retry_post", {"post_id": "post_1"}, raise_on_error=False
        )
    assert tools["ui_retry_post"].outputSchema is None
    assert tools["ui_publish_post"].outputSchema is None
    assert result.is_error
    assert result.structured_content["status"] == 409


@respx.mock
async def test_zernio_open_app_reads_account_health_and_failed_posts(app_server):
    health = respx.get(f"{API}/account-health").mock(
        return_value=httpx.Response(
            200,
            json=_page(
                [
                    {
                        "id": "acc_1",
                        "platform": "instagram",
                        "username": "shop",
                        "status": "error",
                        "needsReconnect": True,
                        "issues": ["Token expired"],
                        "profileId": "prof_1",
                        "displayName": None,
                        "disconnectReason": None,
                    }
                ],
                summary={
                    "total": 1,
                    "healthy": 0,
                    "warning": 0,
                    "error": 1,
                    "needsReconnect": 1,
                    "precision": "exact",
                },
            ),
        )
    )
    posts = respx.get(f"{API}/posts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": "post_1",
                        "title": None,
                        "content": "Hello",
                        "updatedAt": "2026-12-01T00:00:00Z",
                        "platforms": [
                            {
                                "platform": "twitter",
                                "status": "failed",
                                "error": {"message": "Duplicate"},
                            },
                            {
                                "platform": "linkedin",
                                "status": "published",
                                "error": {"message": "stale"},
                            },
                        ],
                    }
                ],
                "pagination": {
                    "nextCursor": None,
                    "hasMore": True,
                    "total": {"count": 7, "precision": "exact"},
                },
            },
        )
    )
    result = await _call(app_server, "zernio_open_app", {})
    assert not result.is_error
    assert _params(health) == {"include": "summary", "limit": "100"}
    assert _params(posts) == {"status": "failed", "limit": "3", "include": "total"}
    content = result.structured_content
    assert content["view"] == "home"
    account = content["data"]["health"]["accounts"][0]
    assert account["accountId"] == "acc_1"
    assert account["needsReconnect"] is True
    assert content["data"]["health"]["summary"]["error"] == 1
    assert content["data"]["failedTotal"] == 7
    assert content["data"]["failedPosts"][0]["errors"] == [
        {"platform": "twitter", "message": "Duplicate"}
    ]
    assert "7 failed post(s)." in result.content[0].text


@respx.mock
async def test_show_post_preview_resolves_accounts_and_validates_with_v2(app_server):
    accounts = respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(
            200,
            json=_page(
                [
                    {
                        "id": "acc_tw",
                        "platform": "twitter",
                        "username": "brand",
                        "displayName": None,
                    }
                ]
            ),
        )
    )
    validation = respx.post(f"{API}/posts/validations").mock(
        return_value=httpx.Response(
            200,
            json={
                "valid": False,
                "issues": [
                    {
                        "severity": "error",
                        "platform": "twitter",
                        "code": "too_long",
                        "message": "Too long",
                    },
                    {
                        "severity": "warning",
                        "platform": "linkedin",
                        "code": None,
                        "message": "No image",
                    },
                ],
                "destinations": [],
            },
        )
    )
    result = await _call(
        app_server,
        "show_post_preview",
        {
            "content": "Hi",
            "platforms": "twitter,linkedin",
            "account_ids": ",acc_li",
            "media_urls": "https://x.test/a.png",
        },
    )
    assert not result.is_error
    assert _params(accounts) == {"platform": "twitter", "limit": "25"}
    assert _sent(validation) == {
        "content": "Hi",
        "platforms": [
            {"platform": "twitter", "accountId": "acc_tw"},
            {"platform": "linkedin", "accountId": "acc_li"},
        ],
        "mediaItems": [{"type": "image", "url": "https://x.test/a.png"}],
    }
    data = result.structured_content["data"]
    assert data["targets"][0] == {
        "platform": "twitter",
        "accountId": "acc_tw",
        "handle": "brand",
    }
    assert data["validation"]["errors"] == [
        {"platform": "twitter", "error": "Too long"}
    ]
    assert data["validation"]["warnings"] == [
        {"platform": "linkedin", "warning": "No image"}
    ]
    assert data["request"]["account_ids"] == "acc_tw,acc_li"
    assert "create_post" in result.content[0].text


@respx.mock
async def test_show_post_preview_names_a_platform_without_an_account(app_server):
    respx.get(f"{API}/accounts").mock(return_value=httpx.Response(200, json=_page([])))
    result = await _call(
        app_server, "show_post_preview", {"content": "Hi", "platforms": "tiktok"}
    )
    target = result.structured_content["data"]["targets"][0]
    assert target["error"].startswith("No tiktok account connected")
    assert result.structured_content["data"]["validation"] is None


@respx.mock
async def test_show_failed_posts_caps_the_page_at_the_v2_maximum(app_server):
    posts = respx.get(f"{API}/posts").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    result = await _call(app_server, "show_failed_posts", {"limit": 500})
    assert _params(posts)["limit"] == "100"
    assert result.structured_content["data"] == {"posts": [], "total": 0}


@respx.mock
async def test_show_analytics_sums_account_metrics_by_day_and_platform(app_server):
    respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(
            200,
            json=_page(
                [
                    {"id": "a1", "platform": "instagram"},
                    {"id": "a2", "platform": "linkedin"},
                    {"id": "ads_1", "platform": "metaads"},
                ]
            ),
        )
    )
    metrics = respx.get(f"{API}/metrics/accounts").mock(
        side_effect=lambda request: httpx.Response(
            200,
            json=_page(
                [
                    {
                        "date": "2026-11-02",
                        "metrics": {"postCount": 2, "impressions": 30, "likes": 4},
                    },
                    {
                        "date": "2026-11-01",
                        "metrics": {"postCount": 1, "impressions": 10, "likes": 1},
                    },
                    {
                        "date": "2026-11-03",
                        "metrics": {"postCount": 0, "impressions": 0},
                    },
                ]
                if request.url.params["groupBy"] == "none"
                else [
                    {
                        "date": "2026-06-01",
                        "platform": "instagram",
                        "metrics": {"postCount": 3, "impressions": 40},
                    }
                ],
            ),
        )
    )
    result = await _call(
        app_server,
        "show_analytics",
        {"from_date": "2026-11-01T00:00:00Z", "to_date": "2026-11-30"},
    )
    assert not result.is_error
    sent = [dict(call.request.url.params) for call in metrics.calls]
    assert {p["groupBy"] for p in sent} == {"none", "platform"}
    assert all(
        p["accountId"] == "a1,a2" and p["fromDate"] == "2026-11-01" for p in sent
    )
    data = result.structured_content["data"]
    assert [d["date"] for d in data["dailyData"]] == ["2026-11-01", "2026-11-02"]
    assert data["totals"] == {"postCount": 3, "impressions": 40, "likes": 5}
    assert len(metrics.calls) == 2
    assert data["platformBreakdown"] == [
        {"platform": "instagram", "postCount": 3, "impressions": 40}
    ]


@respx.mock
async def test_show_analytics_scopes_a_profile_with_its_platform(app_server):
    metrics = respx.get(f"{API}/metrics/accounts").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    await _call(
        app_server, "show_analytics", {"profile_id": "prof_1", "platform": "instagram"}
    )
    params = _params(metrics)
    assert params["profileId"] == "prof_1"
    assert params["platform"] == "instagram"
    assert "accountId" not in params


@respx.mock
async def test_show_account_health_filters_by_profile_and_platform(app_server):
    route = respx.get(f"{API}/account-health").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    result = await _call(
        app_server, "show_account_health", {"profile_id": "p1", "platform": "x"}
    )
    assert _params(route) == {
        "profileId": "p1",
        "platform": "x",
        "include": "summary",
        "limit": "100",
    }
    assert result.structured_content["view"] == "accounts"


@respx.mock
async def test_show_ads_alerts_fans_out_over_ad_accounts_most_severe_first(app_server):
    respx.get(f"{API}/ad-accounts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [{"id": "ad_1"}, {"id": "ad_2"}, {"id": "ad_3"}],
                "pagination": {"nextCursor": "c", "hasMore": True},
            },
        )
    )
    respx.get(f"{API}/ad-accounts/ad_1/alerts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": "al_w",
                        "severity": "warning",
                        "title": "Capped",
                        "message": "m",
                        "dismissed": False,
                    },
                ],
                "meta": {"counts": {"error": 0, "warning": 1, "info": 0}},
            },
        )
    )
    respx.get(f"{API}/ad-accounts/ad_2/alerts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": "al_e",
                        "severity": "error",
                        "title": "Rejected",
                        "message": "m",
                        "dismissed": False,
                    },
                ],
                "meta": {"counts": {"error": 1, "warning": 0, "info": 0}},
            },
        )
    )
    respx.get(f"{API}/ad-accounts/ad_3/alerts").mock(
        return_value=httpx.Response(
            500, json={"error": {"code": "internal", "message": "boom"}}
        )
    )
    result = await _call(app_server, "show_ads_alerts", {})
    assert not result.is_error
    data = result.structured_content["data"]
    assert [(a["id"], a["adAccountId"]) for a in data["alerts"]] == [
        ("al_e", "ad_2"),
        ("al_w", "ad_1"),
    ]
    assert data["counts"] == {"error": 1, "warning": 1, "info": 0}
    text = result.content[0].text
    assert "1 ad account(s) could not be read." in text
    assert "Only the first 25 ad accounts" in text


@respx.mock
async def test_show_inbox_lists_conversations_and_commented_posts(app_server):
    conversations = respx.get(f"{API}/conversations").mock(
        return_value=httpx.Response(
            200,
            json=_page(
                [
                    {
                        "id": "c1",
                        "platform": "instagram",
                        "accountId": "a1",
                        "participantName": "Ana",
                        "lastMessage": "Hi",
                        "unreadCount": 2,
                        "platformConversationId": "pc",
                    },
                ]
            ),
        )
    )
    posts = respx.get(f"{API}/comments/posts").mock(
        return_value=httpx.Response(
            200,
            json=_page(
                [
                    {
                        "id": "p1",
                        "platform": "instagram",
                        "accountId": "a1",
                        "commentCount": 3,
                        "likeCount": 9,
                    },
                ]
            ),
        )
    )
    result = await _call(app_server, "show_inbox", {"account_id": "a1"})
    assert _params(conversations) == {
        "accountId": "a1",
        "limit": "15",
        "include": "unreadCount",
    }
    assert _params(posts) == {"accountId": "a1", "limit": "10", "minComments": "1"}
    data = result.structured_content["data"]
    assert data["conversations"][0]["participantName"] == "Ana"
    assert "platformConversationId" not in data["conversations"][0]
    assert data["posts"][0]["commentCount"] == 3
    assert "likeCount" not in data["posts"][0]


@respx.mock
async def test_show_conversation_shows_the_newest_messages_oldest_first(app_server):
    route = respx.get(f"{API}/conversations/c1/messages").mock(
        return_value=httpx.Response(
            200,
            json={
                **_page(
                    [
                        {
                            "id": "m2",
                            "message": "second",
                            "direction": "outgoing",
                            "attachments": [{"type": "image"}],
                        },
                        {"id": "m1", "message": "first", "direction": "incoming"},
                    ]
                ),
                "sortApplied": "sent-desc",
            },
        )
    )
    result = await _call(
        app_server, "show_conversation", {"conversation_id": "c1", "account_id": "a1"}
    )
    assert _params(route) == {"limit": "30", "sort": "sent-desc"}
    data = result.structured_content["data"]
    assert [m["id"] for m in data["messages"]] == ["m1", "m2"]
    assert data["messages"][1]["attachments"] == 1
    assert data["accountId"] == "a1"


@respx.mock
async def test_show_post_comments_lists_the_post_comments(app_server):
    route = respx.get(f"{API}/comments").mock(
        return_value=httpx.Response(
            200,
            json={
                **_page(
                    [
                        {
                            "id": "a1:p1:c1",
                            "message": "Nice",
                            "from": {"name": "Bo", "picture": "x"},
                            "canReply": True,
                            "likeCount": 1,
                            "replies": [],
                        },
                    ]
                ),
                "post": {"text": "Launch", "permalink": "https://ig/p1", "extra": 1},
                "meta": {"platform": "instagram"},
            },
        )
    )
    result = await _call(
        app_server, "show_post_comments", {"post_id": "p1", "account_id": "a1"}
    )
    assert _params(route) == {"postId": "p1", "accountId": "a1", "limit": "25"}
    data = result.structured_content["data"]
    assert data["post"] == {
        "text": "Launch",
        "permalink": "https://ig/p1",
        "createdAt": None,
    }
    assert data["comments"][0]["from"] == {
        "name": "Bo",
        "username": None,
        "isOwner": None,
    }
    assert "comment_id a1:p1:c1" in result.content[0].text


@respx.mock
async def test_ui_send_message_sends_with_an_idempotency_key(app_server):
    route = respx.post(f"{API}/messages").mock(
        return_value=httpx.Response(
            200, json={"conversationId": "c1", "messageId": "m9"}
        )
    )
    result = await _call(
        app_server,
        "ui_send_message",
        {"conversation_id": "c1", "account_id": "a1", "message": "Hey"},
    )
    assert not result.is_error
    assert _sent(route) == {"conversationId": "c1", "accountId": "a1", "message": "Hey"}
    assert route.calls.last.request.headers["Idempotency-Key"]
    assert result.structured_content["messageId"] == "m9"


@respx.mock
async def test_ui_reconnect_account_answers_the_auth_url(app_server):
    route = respx.post(f"{API}/connections").mock(
        return_value=httpx.Response(
            201,
            json={
                "id": "conn_1",
                "status": "awaiting_authorization",
                "authUrl": "https://auth.test/x",
            },
        )
    )
    result = await _call(
        app_server,
        "ui_reconnect_account",
        {"account_id": "acc_1", "platform": "linkedin", "profile_id": "prof_1"},
    )
    assert _sent(route) == {
        "platform": "linkedin",
        "profileId": "prof_1",
        "reconnectAccountId": "acc_1",
        "redirectUrl": CONNECT_URL,
    }
    assert result.structured_content["authUrl"] == "https://auth.test/x"


@respx.mock
async def test_ui_dismiss_ads_alert_dismisses_on_its_ad_account(app_server):
    route = respx.post(f"{API}/ad-accounts/ad_1/alerts/al_1/dismissals").mock(
        return_value=httpx.Response(
            200, json={"id": "al_1", "dismissed": True, "dismissedUntil": "x"}
        )
    )
    result = await _call(
        app_server,
        "ui_dismiss_ads_alert",
        {"alert_id": "al_1", "ad_account_id": "ad_1"},
    )
    assert not result.is_error
    assert route.called


def _accounts_by_platform(**accounts: list[str]):
    def respond(request: httpx.Request) -> httpx.Response:
        ids = accounts.get(request.url.params["platform"], [])
        return httpx.Response(
            200,
            json=_page(
                [{"id": i, "platform": request.url.params["platform"]} for i in ids]
            ),
        )

    return respond


async def _publish(app_server, **arguments):
    return await _call(app_server, "ui_publish_post", {"content": "Hi", **arguments})


@respx.mock
async def test_ui_publish_post_draft_keeps_connected_platforms_and_names_the_rest(
    app_server,
):
    respx.get(f"{API}/accounts").mock(
        side_effect=_accounts_by_platform(twitter=["acc_tw"])
    )
    create = respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(201, json={"id": "post_9", "status": "draft"})
    )
    result = await _publish(
        app_server,
        platforms="twitter,linkedin,bluesky",
        profile_id="prof_9",
        is_draft=True,
    )
    assert _sent(create) == {
        "content": "Hi",
        "platforms": [{"platform": "twitter", "accountId": "acc_tw"}],
        "isDraft": True,
    }
    text = result.content[0].text
    assert text.startswith("Post post_9 saved as a draft for: twitter (status draft).")
    assert "Not on the draft yet: linkedin, bluesky (no account connected)." in text
    assert CONNECT_URL in text


@respx.mock
async def test_ui_publish_post_draft_with_nothing_connected_files_it_under_the_profile(
    app_server,
):
    respx.get(f"{API}/accounts").mock(side_effect=_accounts_by_platform())
    create = respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(201, json={"id": "post_9", "status": "draft"})
    )
    result = await _publish(
        app_server, platforms="twitter,linkedin", profile_id="prof_9", is_draft=True
    )
    assert _sent(create) == {"content": "Hi", "profileId": "prof_9", "isDraft": True}
    text = result.content[0].text
    assert text.startswith("Post post_9 saved as a draft (status draft).")
    assert "Not on the draft yet: twitter, linkedin" in text


@respx.mock
async def test_ui_publish_post_draft_with_nothing_connected_and_no_profile_is_refused(
    app_server,
):
    respx.get(f"{API}/accounts").mock(side_effect=_accounts_by_platform())
    create = respx.post(f"{API}/posts")
    result = await _publish(app_server, platforms="linkedin", is_draft=True)
    assert result.is_error
    assert not create.called
    assert "Pass profile_id" in result.content[0].text


@respx.mock
async def test_ui_publish_post_draft_still_stops_on_an_ambiguous_account(app_server):
    respx.get(f"{API}/accounts").mock(
        side_effect=_accounts_by_platform(twitter=["acc_a", "acc_b"])
    )
    create = respx.post(f"{API}/posts")
    result = await _publish(
        app_server, platforms="twitter,linkedin", profile_id="prof_9", is_draft=True
    )
    assert result.is_error
    assert not create.called
    text = result.content[0].text
    assert "twitter: Multiple twitter accounts available" in text
    assert "linkedin" not in text


@respx.mock
async def test_ui_publish_post_draft_refuses_an_unknown_platform(app_server):
    accounts = respx.get(f"{API}/accounts")
    create = respx.post(f"{API}/posts")
    result = await _publish(
        app_server, platforms="x", profile_id="prof_9", is_draft=True
    )
    assert result.is_error
    assert not accounts.called
    assert not create.called
    text = result.content[0].text
    assert "No x account found, and x is not a platform posts can target." in text
    assert "twitter" in text


@respx.mock
async def test_ui_publish_post_refuses_to_publish_with_an_unconnected_platform(
    app_server,
):
    respx.get(f"{API}/accounts").mock(side_effect=_accounts_by_platform())
    create = respx.post(f"{API}/posts")
    result = await _publish(
        app_server, platforms="twitter,tiktok", account_ids="acc_tw,", publish_now=True
    )
    assert result.is_error
    assert not create.called
    assert "tiktok: No tiktok account connected." in result.content[0].text


@respx.mock
async def test_ui_publish_post_publishes_the_resolved_accounts(app_server):
    create = respx.post(f"{API}/posts").mock(
        return_value=httpx.Response(201, json={"id": "post_9", "status": "publishing"})
    )
    result = await _publish(
        app_server, platforms="twitter", account_ids="acc_tw", publish_now=True
    )
    assert _sent(create) == {
        "content": "Hi",
        "platforms": [{"platform": "twitter", "accountId": "acc_tw"}],
        "publishNow": True,
    }
    assert result.content[0].text == "Post post_9 sent to publish (status publishing)."


@respx.mock
async def test_show_post_preview_says_when_more_candidates_exist(app_server):
    respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [
                    {"id": "a1", "platform": "twitter"},
                    {"id": "a2", "platform": "twitter"},
                ],
                "pagination": {"nextCursor": "c", "hasMore": True},
            },
        )
    )
    result = await _call(
        app_server, "show_post_preview", {"content": "Hi", "platforms": "twitter"}
    )
    error = result.structured_content["data"]["targets"][0]["error"]
    assert "These are only the first 2." in error


@respx.mock
async def test_show_inbox_checks_the_platform_case_insensitively(app_server):
    respx.get(f"{API}/conversations").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    posts = respx.get(f"{API}/comments/posts")
    result = await _call(app_server, "show_inbox", {"platform": "WhatsApp"})
    assert not result.is_error
    assert not posts.called
    assert "Post comments are not available for whatsapp." in result.content[0].text


@respx.mock
async def test_ui_retry_post_queues_the_retry(app_server):
    route = respx.post(f"{API}/posts/post_1/retries").mock(
        return_value=httpx.Response(
            202, json={"id": "job_post_post_1", "status": "running", "progress": {}}
        )
    )
    result = await _call(app_server, "ui_retry_post", {"post_id": "post_1"})
    assert route.called
    assert result.content[0].text.startswith("✅")


@respx.mock
async def test_ui_reply_to_comment_replies_on_the_listed_comment_id(app_server):
    route = respx.post(f"{API}/comments/a1%3Ap1%3Ac1/replies").mock(
        return_value=httpx.Response(201, json={"id": "a1:p1:r1", "isReply": True})
    )
    result = await _call(
        app_server,
        "ui_reply_to_comment",
        {"comment_id": "a1:p1:c1", "message": "Thanks"},
    )
    assert not result.is_error
    assert _sent(route) == {"text": "Thanks"}


@respx.mock
async def test_an_api_error_answers_the_v2_error_envelope(app_server):
    respx.get(f"{API}/account-health").mock(
        return_value=httpx.Response(
            403, json={"error": {"code": "forbidden", "message": "No access"}}
        )
    )
    result = await _call(app_server, "show_account_health", {})
    assert result.is_error
    assert "No access" in result.content[0].text


@respx.mock
async def test_show_analytics_follows_the_daily_pages(app_server):
    pages = [
        {
            "data": [{"date": "2026-01-01", "metrics": {"postCount": 1}}],
            "pagination": {"nextCursor": "next", "hasMore": True},
        },
        _page([{"date": "2026-05-01", "metrics": {"postCount": 2}}]),
    ]
    respx.get(f"{API}/metrics/accounts", params={"groupBy": "none"}).mock(
        side_effect=[httpx.Response(200, json=page) for page in pages]
    )
    respx.get(f"{API}/metrics/accounts", params={"groupBy": "platform"}).mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    result = await _call(app_server, "show_analytics", {"account_id": "a1"})
    assert [d["date"] for d in result.structured_content["data"]["dailyData"]] == [
        "2026-01-01",
        "2026-05-01",
    ]


def _accounts_page(
    start: int, count: int, *, more: bool, platform: str = "instagram"
) -> dict:
    return {
        "data": [
            {"id": f"a{n}", "platform": platform} for n in range(start, start + count)
        ],
        "pagination": {
            "nextCursor": f"c{start + count}" if more else None,
            "hasMore": more,
        },
    }


@respx.mock
async def test_show_analytics_reads_100_accounts_in_metric_batches_of_25(app_server):
    accounts = respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(200, json=_accounts_page(0, 100, more=True))
    )
    metrics = respx.get(f"{API}/metrics/accounts").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    result = await _call(app_server, "show_analytics", {})
    assert accounts.call_count == 1
    assert accounts.calls[0].request.url.params["limit"] == "100"
    batches = {call.request.url.params["accountId"] for call in metrics.calls}
    assert len(batches) == 4
    assert all(len(batch.split(",")) == 25 for batch in batches)
    assert metrics.call_count == 8
    assert (
        "Analytics of the first 100 accounts that have metrics among the first 100 "
        "accounts listed" in result.content[0].text
    )


@respx.mock
async def test_show_analytics_with_exactly_100_accounts_has_no_note(app_server):
    respx.get(f"{API}/accounts").mock(
        return_value=httpx.Response(200, json=_accounts_page(0, 100, more=False))
    )
    respx.get(f"{API}/metrics/accounts").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    result = await _call(app_server, "show_analytics", {})
    assert "Analytics of the first" not in result.content[0].text


@respx.mock
async def test_show_analytics_stops_listing_accounts_after_5_pages(app_server):
    pages = [
        {
            "data": [
                {"id": f"m{n}", "platform": "instagram"},
                *_accounts_page(n * 100, 99, more=True, platform="metaads")["data"],
            ],
            "pagination": {"nextCursor": f"c{n}", "hasMore": True},
        }
        for n in range(6)
    ]
    accounts = respx.get(f"{API}/accounts").mock(
        side_effect=[httpx.Response(200, json=page) for page in pages]
    )
    metrics = respx.get(f"{API}/metrics/accounts").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    result = await _call(app_server, "show_analytics", {})
    assert accounts.call_count == 5
    assert {call.request.url.params["accountId"] for call in metrics.calls} == {
        "m0,m1,m2,m3,m4"
    }
    assert (
        "Analytics of the first 5 accounts that have metrics among the first 500 "
        "accounts listed" in result.content[0].text
    )


@respx.mock
async def test_show_account_health_says_when_more_accounts_exist(app_server):
    respx.get(f"{API}/account-health").mock(
        return_value=httpx.Response(
            200, json={"data": [], "pagination": {"nextCursor": "c", "hasMore": True}}
        )
    )
    result = await _call(app_server, "show_account_health", {})
    assert "Only the first 100 accounts are listed" in result.content[0].text
    assert result.structured_content["view"] == "accounts"


@respx.mock
async def test_show_inbox_skips_the_list_that_does_not_take_the_platform(app_server):
    conversations = respx.get(f"{API}/conversations")
    posts = respx.get(f"{API}/comments/posts").mock(
        return_value=httpx.Response(200, json=_page([]))
    )
    result = await _call(app_server, "show_inbox", {"platform": "youtube"})
    assert not result.is_error
    assert not conversations.called
    assert _params(posts)["platform"] == "youtube"
    assert "Conversations are not available for youtube." in result.content[0].text


@respx.mock
async def test_show_ads_alerts_keeps_the_connection_for_dismissal(app_server):
    ad_accounts = respx.get(f"{API}/ad-accounts").mock(
        return_value=httpx.Response(200, json=_page([{"id": "ad_1"}]))
    )
    alerts = respx.get(f"{API}/ad-accounts/ad_1/alerts").mock(
        return_value=httpx.Response(
            200, json={"data": [{"id": "al_1", "severity": "info", "title": "t"}]}
        )
    )
    dismissal = respx.post(f"{API}/ad-accounts/ad_1/alerts/al_1/dismissals").mock(
        return_value=httpx.Response(200, json={"id": "al_1", "dismissed": True})
    )
    result = await _call(app_server, "show_ads_alerts", {"account_id": "conn_1"})
    assert _params(ad_accounts)["connectionId"] == "conn_1"
    assert _params(alerts) == {"connectionId": "conn_1"}
    alert = result.structured_content["data"]["alerts"][0]
    assert alert["connectionId"] == "conn_1"
    await _call(
        app_server,
        "ui_dismiss_ads_alert",
        {"alert_id": "al_1", "ad_account_id": "ad_1", "connection_id": "conn_1"},
    )
    assert _params(dismissal) == {"connectionId": "conn_1"}
