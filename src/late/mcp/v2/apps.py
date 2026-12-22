from __future__ import annotations

import asyncio
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult

from late.mcp.apps import add_app_resource, apps_enabled
from late.mcp.apps.views import (
    CONVERSATION_MESSAGES,
    FAILED_POSTS_ON_HOME,
    INBOX_CONVERSATIONS,
    INBOX_POSTS,
    OPEN_APP_META,
    POST_COMMENTS,
    PreviewRequest,
    ToolNames,
    ToolText,
    account_health_screen,
    ads_lines,
    analytics_screen,
    comments_screen,
    conversation_screen,
    failed_posts_screen,
    home_screen,
    inbox_screen,
    noted,
    preview_screen,
    resolved_targets,
    screen,
    shared_tool_texts,
    tool_registrars,
)
from late.mcp.media_items import media_item
from late.mcp.v2.execute import answer_text, body_of, prepare_request, send
from late.mcp.v2.input_schema import BODY_ARGUMENT, build_listed_schema
from late.mcp.v2.operation_tools import AppToolNames

if TYPE_CHECKING:
    from fastmcp import FastMCP

    from late.mcp.v2.spec import JsonObject, LoadedSpec

APP_URI = "ui://zernio/api-v2/app.html"
CONNECT_URL = "https://zernio.com/dashboard/connections"
MAX_PAGE_SIZE = 100
ANALYTICS_DAYS = 180
ANALYTICS_ACCOUNTS = 100
ACCOUNT_ID_BATCH = 25
ACCOUNT_PAGES = 5
METRIC_PAGES = 4
AD_ACCOUNTS = 25
ACCOUNT_CANDIDATES = 25
NOT_CONNECTED = "not_connected"
AMBIGUOUS = "ambiguous"
UNKNOWN_PLATFORM = "unknown_platform"
PARALLEL_CALLS = 3
ANALYTICS_METRICS = (
    "postCount,impressions,reach,likes,comments,shares,saves,clicks,views,engagement"
)
_SUMMARY_FIELDS = ("total", "healthy", "warning", "error", "needsReconnect")
_HEALTH_FIELDS = (
    "platform",
    "profileId",
    "username",
    "displayName",
    "status",
    "needsReconnect",
    "issues",
    "disconnectReason",
)
_ALERT_FIELDS = (
    "id",
    "kind",
    "severity",
    "title",
    "message",
    "platform",
    "entity",
    "fix",
)
_SEVERITY_RANK = {"error": 0, "warning": 1, "info": 2}
_NOT_PUBLISHED = ("failed", "cancelled")
_INBOX_LISTS = {
    "listConversations": "Conversations are not available for {platform}.",
    "listCommentedPosts": "Post comments are not available for {platform}.",
}
_ANALYTICS_PLATFORMS = frozenset(
    {
        "tiktok",
        "instagram",
        "facebook",
        "youtube",
        "linkedin",
        "twitter",
        "threads",
        "pinterest",
        "reddit",
        "bluesky",
        "googlebusiness",
        "telegram",
        "snapchat",
        "whatsapp",
        "discord",
        "slack",
    }
)

APP_TOOLS = [
    "zernio_open_app",
    "show_post_preview",
    "show_failed_posts",
    "show_analytics",
    "show_account_health",
    "show_ads_alerts",
    "show_inbox",
    "show_conversation",
    "show_post_comments",
    "ui_reconnect_account",
    "ui_send_message",
    "ui_dismiss_ads_alert",
    "ui_publish_post",
    "ui_retry_post",
    "ui_reply_to_comment",
]


def app_tool_names() -> AppToolNames:
    return AppToolNames(
        widgets=[name for name in APP_TOOLS if not name.startswith("ui_")],
        app_only=[name for name in APP_TOOLS if name.startswith("ui_")],
    )

_TEXTS = shared_tool_texts(
    ToolNames(
        list_conversations="list_conversations",
        list_commented_posts="list_commented_posts",
    )
)

_PREVIEW = ToolText(
    "Preview a post",
    "Show the user how a post will go out on each platform before anything is "
    "published: the account each platform resolves to, the text, the media, and "
    "validation errors and warnings. Use it when the user wants to see or review a "
    "post first. Nothing is published; the app's Save as draft button (and, in hosts "
    "that ask the user to approve app tool calls, its Publish now button) creates the "
    "post with these same arguments. In other hosts the app has no Publish now and "
    "tells the user to ask in the chat: confirm with them, then call create_post "
    "yourself. For a scheduled post, confirm in chat and call create_post.\n\n"
    "Args:\n"
    "    content: The post text (required)\n"
    "    platforms: Comma-separated platforms, e.g. 'twitter,linkedin' (required). "
    "Repeat a platform to target several of its accounts.\n"
    "    account_ids: Comma-separated account IDs parallel to platforms. Empty "
    "positions resolve automatically.\n"
    "    profile_id: Scope automatic resolution to one profile.\n"
    "    media_urls: Comma-separated media URLs to attach.",
)

_APP_ONLY_TEXTS = {
    "ui_publish_post": ToolText(
        "Publish or save a post",
        "Create the previewed post, published now or saved as a draft. Called by the "
        "Zernio app's preview buttons.",
    ),
    "ui_retry_post": ToolText(
        "Retry a failed post",
        "Retry the failed destinations of a post. Called by the Zernio app's Retry buttons.",
    ),
    "ui_reply_to_comment": ToolText(
        "Reply to a comment",
        "Reply to one comment on a published post. Called by the Zernio app's reply boxes.",
    ),
}


def _bearer() -> str:
    from late.mcp.v2.server import caller_bearer

    return caller_bearer()


@dataclass(frozen=True)
class V2Api:
    spec: LoadedSpec
    posting_platforms: frozenset[str] = frozenset()

    async def call(self, operation_id: str, arguments: JsonObject) -> Any:
        operation = self.spec.operations.get(operation_id)
        if operation is None:
            raise ToolError(
                f"{operation_id} is not in this server's copy of the v2 spec."
            )
        request = prepare_request(operation, arguments)
        response = await send(request, bearer=_bearer())
        if response.status_code >= 400:
            answer_text(response, request)
        body = body_of(response)
        return body if isinstance(body, dict) else {}


def _given(**values: Any) -> JsonObject:
    return {name: value for name, value in values.items() if value}


def _rows(body: JsonObject) -> list[JsonObject]:
    return [row for row in body.get("data") or [] if isinstance(row, dict)]


async def _health(
    api: V2Api, *, profile_id: str = "", platform: str = ""
) -> tuple[JsonObject, list[str]]:
    body = await api.call(
        "listAccountHealth",
        {
            **_given(profileId=profile_id, platform=platform),
            "include": "summary",
            "limit": MAX_PAGE_SIZE,
        },
    )
    summary = body.get("summary") or {}
    notes = (
        [
            f"Only the first {MAX_PAGE_SIZE} accounts are listed; the counts cover up to 1,000."
        ]
        if (body.get("pagination") or {}).get("hasMore")
        else []
    )
    data = {
        "summary": {name: summary.get(name, 0) for name in _SUMMARY_FIELDS},
        "accounts": [
            {
                "accountId": row.get("id"),
                **{name: row.get(name) for name in _HEALTH_FIELDS},
            }
            for row in _rows(body)
        ],
    }
    return data, notes


def _failed_post(post: JsonObject) -> JsonObject:
    targets = [t for t in post.get("platforms") or [] if isinstance(t, dict)]
    return {
        "id": post.get("id"),
        "title": post.get("title") or "",
        "content": (post.get("content") or "")[:280],
        "platforms": [t["platform"] for t in targets if t.get("platform")],
        "errors": [
            {"platform": t.get("platform"), "message": message}
            for t in targets
            if t.get("status") in _NOT_PUBLISHED
            and (message := ((t.get("error") or {}).get("message") or "").strip())
        ],
        "updatedAt": post.get("updatedAt"),
    }


async def _failed_posts(api: V2Api, limit: int) -> tuple[list[JsonObject], int]:
    body = await api.call(
        "listPosts",
        {
            "status": "failed",
            "limit": max(1, min(limit, MAX_PAGE_SIZE)),
            "include": "total",
        },
    )
    posts = [_failed_post(post) for post in _rows(body)]
    total = ((body.get("pagination") or {}).get("total") or {}).get("count")
    return posts, total if isinstance(total, int) else len(posts)


@dataclass(frozen=True)
class _Resolution:
    target: dict[str, str]
    problem: str = ""


def _posting_platforms(spec: LoadedSpec) -> frozenset[str]:
    operation = spec.operations.get("createPost")
    if operation is None:
        return frozenset()
    schema = build_listed_schema(operation, spec)
    destination = (
        schema.get("properties", {})
        .get(BODY_ARGUMENT, {})
        .get("properties", {})
        .get("platforms", {})
        .get("items", {})
    )
    return frozenset(
        destination.get("properties", {}).get("platform", {}).get("enum") or ()
    )


def _unresolved(platform: str, problem: str, error: str) -> _Resolution:
    return _Resolution({"platform": platform, "error": error}, problem)


async def _resolve_target(
    api: V2Api, *, platform: str, account_id: str, profile_id: str
) -> _Resolution:
    if account_id:
        return _Resolution(
            {"platform": platform, "accountId": account_id, "handle": ""}
        )
    if api.posting_platforms and platform not in api.posting_platforms:
        return _unresolved(
            platform,
            UNKNOWN_PLATFORM,
            f"No {platform} account found, and {platform} is not a platform posts can "
            f"target. Use one of: {', '.join(sorted(api.posting_platforms))}.",
        )
    body = await api.call(
        "listAccounts",
        {
            **_given(profileId=profile_id),
            "platform": platform,
            "limit": ACCOUNT_CANDIDATES,
        },
    )
    accounts = _rows(body)
    if not accounts:
        where = f"in profile {profile_id}" if profile_id else "connected"
        return _unresolved(
            platform,
            NOT_CONNECTED,
            f"No {platform} account {where}. Connect one at {CONNECT_URL}.",
        )
    if len(accounts) > 1:
        listing = "\n".join(
            f"  - {a.get('username') or a.get('displayName') or a.get('id')} (account_id: {a.get('id')})"
            for a in accounts
        )
        more = (
            f"\nThese are only the first {len(accounts)}. Call list_accounts with "
            f"platform={platform} and profile_id to find the right one."
            if (body.get("pagination") or {}).get("hasMore")
            else ""
        )
        return _unresolved(
            platform,
            AMBIGUOUS,
            f"Multiple {platform} accounts available. Pass account_ids "
            f"(or profile_id to scope) and preview again:\n{listing}{more}",
        )
    account = accounts[0]
    return _Resolution(
        {
            "platform": str(account.get("platform") or platform),
            "accountId": str(account.get("id")),
            "handle": account.get("username") or account.get("displayName") or "",
        }
    )


async def _resolve_all(api: V2Api, request: PreviewRequest) -> list[_Resolution]:
    return list(
        await asyncio.gather(
            *(
                _resolve_target(
                    api, platform=p, account_id=a, profile_id=request.profile_id
                )
                for p, a in request.pairs()
            )
        )
    )


async def _validation(
    api: V2Api,
    *,
    content: str,
    targets: list[dict[str, str]],
    media: list[dict[str, str]],
) -> JsonObject | None:
    resolved = resolved_targets(targets)
    if not resolved:
        return None
    try:
        body = await api.call(
            "validatePost",
            {
                "body": {
                    "content": content,
                    "platforms": resolved,
                    **_given(mediaItems=media),
                }
            },
        )
    except ToolError as exc:
        return {"warnings": [{"warning": f"Validation unavailable: {exc}"}]}
    issues = [i for i in body.get("issues") or [] if isinstance(i, dict)]
    return {
        "valid": body.get("valid"),
        "errors": [
            {"platform": i.get("platform"), "error": i.get("message")}
            for i in issues
            if i.get("severity") == "error"
        ],
        "warnings": [
            {"platform": i.get("platform"), "warning": i.get("message")}
            for i in issues
            if i.get("severity") != "error"
        ],
    }


def _publish_hint(targets: list[dict[str, str]]) -> str:
    return (
        "To publish it as previewed, call create_post with body.platforms "
        f"{json.dumps(resolved_targets(targets))}."
    )


def _analytics_window(from_date: str, to_date: str) -> JsonObject:
    today = date.today()
    return {
        "fromDate": from_date[:10]
        or (today - timedelta(days=ANALYTICS_DAYS - 1)).isoformat(),
        "toDate": to_date[:10] or today.isoformat(),
    }


@dataclass(frozen=True)
class _MetricAccounts:
    ids: list[str]
    listed: int
    more: bool


async def _metric_accounts(api: V2Api, *, platform: str) -> _MetricAccounts:
    with_metrics = (
        _platform_enum(api.spec, "getAccountMetrics") or _ANALYTICS_PLATFORMS
    )
    ids: list[str] = []
    listed = 0
    cursor = None
    for _ in range(ACCOUNT_PAGES):
        body = await api.call(
            "listAccounts",
            {**_given(platform=platform, cursor=cursor), "limit": MAX_PAGE_SIZE},
        )
        rows = _rows(body)
        listed += len(rows)
        ids += [
            str(row["id"])
            for row in rows
            if row.get("id")
            and (not with_metrics or row.get("platform") in with_metrics)
        ]
        cursor = (body.get("pagination") or {}).get("nextCursor")
        if not cursor:
            return _MetricAccounts(ids=ids, listed=listed, more=False)
        if len(ids) >= ANALYTICS_ACCOUNTS:
            break
    return _MetricAccounts(ids=ids[:ANALYTICS_ACCOUNTS], listed=listed, more=True)


async def _analytics_scopes(
    api: V2Api, *, platform: str, profile_id: str, account_id: str
) -> tuple[list[JsonObject], list[str]]:
    if account_id:
        return [{"accountId": account_id}], []
    if profile_id:
        return [{"profileId": profile_id, **_given(platform=platform)}], []
    accounts = await _metric_accounts(api, platform=platform)
    ids = accounts.ids
    scopes = [
        {"accountId": ",".join(ids[start : start + ACCOUNT_ID_BATCH])}
        for start in range(0, len(ids), ACCOUNT_ID_BATCH)
    ]
    notes = (
        [
            f"Analytics of the first {len(ids)} accounts that have metrics among "
            f"the first {accounts.listed} accounts listed; "
            "pass profile_id or account_id to see the others."
        ]
        if accounts.more
        else []
    )
    return scopes, notes


def _summed(rows: list[JsonObject]) -> dict[str, float]:
    totals: Counter[str] = Counter()
    for row in rows:
        for name, value in (row.get("metrics") or {}).items():
            if isinstance(value, int | float):
                totals[name] += value
    return dict(totals)


def _grouped(rows: list[JsonObject], key: str) -> dict[str, list[JsonObject]]:
    groups: dict[str, list[JsonObject]] = {}
    for row in rows:
        groups.setdefault(str(row.get(key)), []).append(row)
    return groups


async def _metric_rows(api: V2Api, arguments: JsonObject) -> list[JsonObject]:
    rows: list[JsonObject] = []
    cursor = None
    for _ in range(METRIC_PAGES):
        body = await api.call(
            "getAccountMetrics",
            {**arguments, "limit": MAX_PAGE_SIZE, **_given(cursor=cursor)},
        )
        rows += _rows(body)
        cursor = (body.get("pagination") or {}).get("nextCursor")
        if not cursor:
            break
    return rows


async def _metric_rows_of_scopes(
    api: V2Api,
    *,
    scopes: list[JsonObject],
    query: JsonObject,
    gate: asyncio.Semaphore,
) -> list[JsonObject]:
    async def rows_of(scope: JsonObject) -> list[JsonObject]:
        async with gate:
            return await _metric_rows(api, {**scope, **query})

    parts = await asyncio.gather(*(rows_of(scope) for scope in scopes))
    return [row for part in parts for row in part]


async def _analytics(
    api: V2Api, scopes: list[JsonObject], window: JsonObject
) -> JsonObject:
    query = {**window, "metrics": ANALYTICS_METRICS}
    gate = asyncio.Semaphore(PARALLEL_CALLS)
    daily, by_platform = await asyncio.gather(
        _metric_rows_of_scopes(
            api,
            scopes=scopes,
            query={**query, "groupBy": "none", "granularity": "day"},
            gate=gate,
        ),
        _metric_rows_of_scopes(
            api,
            scopes=scopes,
            query={**query, "groupBy": "platform", "granularity": "total"},
            gate=gate,
        ),
    )
    days = [
        {"date": day[:10], "postCount": metrics.get("postCount", 0), "metrics": metrics}
        for day, rows in sorted(_grouped(daily, "date").items())
        if (metrics := _summed(rows)).get("postCount")
    ]
    platforms = [
        {"platform": platform, **_summed(rows)}
        for platform, rows in _grouped(by_platform, "platform").items()
    ]
    return {"dailyData": days, "platformBreakdown": platforms, "totals": _summed(daily)}


async def _alerts_of(
    api: V2Api, ad_account: JsonObject, *, connection_id: str, gate: asyncio.Semaphore
) -> list[JsonObject] | None:
    async with gate:
        try:
            body = await api.call(
                "listAdAccountAlerts",
                {"adAccountId": ad_account["id"], **_given(connectionId=connection_id)},
            )
        except ToolError:
            return None
    return [
        {
            **{name: alert.get(name) for name in _ALERT_FIELDS},
            "adAccountId": ad_account["id"],
            **_given(connectionId=connection_id),
        }
        for alert in _rows(body)
    ]


async def _ads_alerts(
    api: V2Api, *, account_id: str, profile_id: str
) -> tuple[JsonObject, list[str]]:
    body = await api.call(
        "listAdAccounts",
        {**_given(connectionId=account_id, profileId=profile_id), "limit": AD_ACCOUNTS},
    )
    ad_accounts = [row for row in _rows(body) if row.get("id")]
    gate = asyncio.Semaphore(PARALLEL_CALLS)
    answers = await asyncio.gather(
        *(
            _alerts_of(api, row, connection_id=account_id, gate=gate)
            for row in ad_accounts
        )
    )
    alerts = sorted(
        (alert for answer in answers if answer for alert in answer),
        key=lambda alert: _SEVERITY_RANK.get(
            str(alert.get("severity")), len(_SEVERITY_RANK)
        ),
    )
    counts = Counter(str(alert.get("severity")) for alert in alerts)
    notes = []
    unread = sum(answer is None for answer in answers)
    if unread:
        notes.append(f"{unread} ad account(s) could not be read.")
    if (body.get("pagination") or {}).get("hasMore"):
        notes.append(
            f"Only the first {AD_ACCOUNTS} ad accounts were checked; pass profile_id or "
            "account_id to see the others."
        )
    data = {
        "alerts": alerts,
        "counts": {severity: counts.get(severity, 0) for severity in _SEVERITY_RANK},
    }
    return data, notes


def _platform_enum(spec: LoadedSpec, operation_id: str) -> frozenset[str]:
    operation = spec.operations.get(operation_id)
    for parameter in operation.parameters if operation else ():
        if parameter["name"] == "platform":
            return frozenset((parameter.get("schema") or {}).get("enum") or ())
    return frozenset()


def _takes_platform(spec: LoadedSpec, operation_id: str, platform: str) -> bool:
    accepted = _platform_enum(spec, operation_id)
    return not accepted or platform in accepted


@dataclass(frozen=True)
class _PostPlan:
    body: JsonObject
    left_off: list[str]


def _post_plan(
    request: PreviewRequest,
    *,
    resolutions: list[_Resolution],
    is_draft: bool,
) -> _PostPlan:
    blocking = [
        r
        for r in resolutions
        if r.problem and not (is_draft and r.problem == NOT_CONNECTED)
    ]
    if blocking:
        raise ToolError(
            "Could not resolve account(s):\n"
            + "\n".join(
                f"{r.target['platform']}: {r.target['error']}" for r in blocking
            )
        )
    platforms = resolved_targets([r.target for r in resolutions])
    left_off = [r.target["platform"] for r in resolutions if r.problem]
    if not platforms and not request.profile_id:
        raise ToolError(
            f"No account is connected for {', '.join(left_off)}, and the v2 API saves a "
            "draft with no platform only under a profile. Pass profile_id, or connect "
            f"one at {CONNECT_URL}."
        )
    media = [media_item(url) for url in request.media_urls_list()]
    destinations: JsonObject = (
        {"platforms": platforms} if platforms else {"profileId": request.profile_id}
    )
    return _PostPlan(
        body={"content": request.content, **destinations, **_given(mediaItems=media)},
        left_off=left_off,
    )


def _draft_text(post: JsonObject, plan: _PostPlan) -> str:
    platforms = [p["platform"] for p in plan.body.get("platforms") or []]
    saved_for = f" for: {', '.join(platforms)}" if platforms else ""
    text = f"Post {post.get('id')} saved as a draft{saved_for} (status {post.get('status')})."
    if not plan.left_off:
        return text
    return (
        f"{text}\nNot on the draft yet: {', '.join(dict.fromkeys(plan.left_off))} "
        f"(no account connected). Connect them at {CONNECT_URL}, then add them to "
        "this draft in the dashboard."
    )


def register_v2_apps(mcp: FastMCP, spec: LoadedSpec) -> None:
    if not apps_enabled():
        return
    add_app_resource(mcp, uri=APP_URI, bundle="bundle-v2")
    api = V2Api(spec, _posting_platforms(spec))
    show, app_only = tool_registrars(mcp, APP_URI)

    @show(_TEXTS["zernio_open_app"], name="zernio_open_app", meta=OPEN_APP_META)
    async def zernio_open_app() -> ToolResult:
        (health, notes), (failed, failed_total) = await asyncio.gather(
            _health(api), _failed_posts(api, FAILED_POSTS_ON_HOME)
        )
        return noted(
            home_screen(health, failed=failed, failed_total=failed_total), notes
        )

    @show(_PREVIEW, name="show_post_preview")
    async def show_post_preview(
        content: str,
        platforms: str,
        account_ids: str = "",
        profile_id: str = "",
        media_urls: str = "",
    ) -> ToolResult:
        request = PreviewRequest(
            content=content,
            platforms=platforms,
            account_ids=account_ids,
            profile_id=profile_id,
            media_urls=media_urls,
        )
        targets = [r.target for r in await _resolve_all(api, request)]
        media = [media_item(url) for url in request.media_urls_list()]
        validation = await _validation(
            api, content=content, targets=targets, media=media
        )
        return preview_screen(
            request,
            targets=targets,
            media=media,
            validation=validation,
            publish_hint=_publish_hint,
        )

    @show(_TEXTS["show_failed_posts"], name="show_failed_posts")
    async def show_failed_posts(limit: int = 20) -> ToolResult:
        posts, total = await _failed_posts(api, limit)
        return failed_posts_screen(posts, total=total, limit=limit)

    @show(_TEXTS["show_analytics"], name="show_analytics")
    async def show_analytics(
        platform: str = "",
        profile_id: str = "",
        account_id: str = "",
        from_date: str = "",
        to_date: str = "",
    ) -> ToolResult:
        scopes, notes = await _analytics_scopes(
            api, platform=platform, profile_id=profile_id, account_id=account_id
        )
        data = await _analytics(api, scopes, _analytics_window(from_date, to_date))
        args = {
            "platform": platform,
            "profile_id": profile_id,
            "account_id": account_id,
            "from_date": from_date,
            "to_date": to_date,
        }
        return noted(analytics_screen(data, args), notes)

    @show(_TEXTS["show_account_health"], name="show_account_health")
    async def show_account_health(
        profile_id: str = "", platform: str = ""
    ) -> ToolResult:
        health, notes = await _health(api, profile_id=profile_id, platform=platform)
        return noted(
            account_health_screen(
                health, {"profile_id": profile_id, "platform": platform}
            ),
            notes,
        )

    @show(_TEXTS["show_ads_alerts"], name="show_ads_alerts")
    async def show_ads_alerts(account_id: str = "", profile_id: str = "") -> ToolResult:
        data, notes = await _ads_alerts(
            api, account_id=account_id, profile_id=profile_id
        )
        return noted(
            screen(
                "ads",
                data,
                text="\n".join(ads_lines(data["alerts"])),
                args={"account_id": account_id, "profile_id": profile_id},
            ),
            notes,
        )

    @show(_TEXTS["show_inbox"], name="show_inbox")
    async def show_inbox(
        profile_id: str = "", platform: str = "", account_id: str = ""
    ) -> ToolResult:
        platform = platform.strip().lower()
        scope = _given(profileId=profile_id, platform=platform, accountId=account_id)
        skipped = [
            operation_id
            for operation_id in _INBOX_LISTS
            if platform and not _takes_platform(spec, operation_id, platform)
        ]

        async def listed(operation_id: str, arguments: JsonObject) -> list[JsonObject]:
            if operation_id in skipped:
                return []
            return _rows(await api.call(operation_id, {**scope, **arguments}))

        conversations, posts = await asyncio.gather(
            listed(
                "listConversations",
                {"limit": INBOX_CONVERSATIONS, "include": "unreadCount"},
            ),
            listed("listCommentedPosts", {"limit": INBOX_POSTS, "minComments": 1}),
        )
        notes = [
            _INBOX_LISTS[operation_id].format(platform=platform)
            for operation_id in skipped
        ]
        return noted(
            inbox_screen(
                conversations,
                posts=posts,
                args={
                    "profile_id": profile_id,
                    "platform": platform,
                    "account_id": account_id,
                },
            ),
            notes,
        )

    @show(_TEXTS["show_conversation"], name="show_conversation")
    async def show_conversation(conversation_id: str, account_id: str) -> ToolResult:
        body = await api.call(
            "listConversationMessages",
            {
                "conversationId": conversation_id,
                "limit": CONVERSATION_MESSAGES,
                "sort": "sent-desc",
            },
        )
        rows = _rows(body)
        return conversation_screen(
            conversation_id=conversation_id,
            account_id=account_id,
            newest_first=rows[::-1] if body.get("sortApplied") == "sent-asc" else rows,
        )

    @show(_TEXTS["show_post_comments"], name="show_post_comments")
    async def show_post_comments(post_id: str, account_id: str) -> ToolResult:
        body = await api.call(
            "listPostComments",
            {"postId": post_id, "accountId": account_id, "limit": POST_COMMENTS},
        )
        post = body.get("post")
        return comments_screen(
            post_id=post_id,
            account_id=account_id,
            post=post if isinstance(post, dict) else {},
            rows=_rows(body),
        )

    @app_only(_TEXTS["ui_send_message"], name="ui_send_message")
    async def ui_send_message(
        conversation_id: str, account_id: str, message: str
    ) -> dict[str, Any]:
        return await api.call(
            "sendMessage",
            {
                "body": {
                    "conversationId": conversation_id,
                    "accountId": account_id,
                    "message": message,
                }
            },
        )

    @app_only(_TEXTS["ui_reconnect_account"], name="ui_reconnect_account")
    async def ui_reconnect_account(
        account_id: str, platform: str, profile_id: str
    ) -> dict[str, Any]:
        return await api.call(
            "createConnection",
            {
                "body": {
                    "platform": platform,
                    "profileId": profile_id,
                    "reconnectAccountId": account_id,
                    "redirectUrl": CONNECT_URL,
                }
            },
        )

    @app_only(_TEXTS["ui_dismiss_ads_alert"], name="ui_dismiss_ads_alert")
    async def ui_dismiss_ads_alert(
        alert_id: str, ad_account_id: str, connection_id: str = ""
    ) -> dict[str, Any]:
        return await api.call(
            "dismissAdAccountAlert",
            {
                "adAccountId": ad_account_id,
                "alertId": alert_id,
                **_given(connectionId=connection_id),
            },
        )

    @app_only(_APP_ONLY_TEXTS["ui_publish_post"], name="ui_publish_post")
    async def ui_publish_post(
        content: str,
        platforms: str,
        account_ids: str = "",
        profile_id: str = "",
        media_urls: str = "",
        publish_now: bool = False,
        is_draft: bool = False,
    ) -> ToolResult:
        request = PreviewRequest(
            content=content,
            platforms=platforms,
            account_ids=account_ids,
            profile_id=profile_id,
            media_urls=media_urls,
        )
        if publish_now == is_draft:
            raise ToolError("Send exactly one of publish_now or is_draft.")
        plan = _post_plan(
            request, resolutions=await _resolve_all(api, request), is_draft=is_draft
        )
        mode = {"isDraft": True} if is_draft else {"publishNow": True}
        post = await api.call("createPost", {"body": {**plan.body, **mode}})
        if is_draft:
            return ToolResult(content=_draft_text(post, plan))
        return ToolResult(
            content=f"Post {post.get('id')} sent to publish (status {post.get('status')})."
        )

    @app_only(_APP_ONLY_TEXTS["ui_retry_post"], name="ui_retry_post")
    async def ui_retry_post(post_id: str) -> ToolResult:
        await api.call("createPostRetry", {"postId": post_id})
        return ToolResult(content=f"✅ Post {post_id} has been queued for retry")

    @app_only(_APP_ONLY_TEXTS["ui_reply_to_comment"], name="ui_reply_to_comment")
    async def ui_reply_to_comment(comment_id: str, message: str) -> dict[str, Any]:
        return await api.call(
            "createCommentReply", {"commentId": comment_id, "body": {"text": message}}
        )
