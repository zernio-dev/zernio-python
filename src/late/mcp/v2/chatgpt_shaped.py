from __future__ import annotations

import logging
from datetime import date, datetime, timedelta, timezone
from typing import TYPE_CHECKING, Annotated, Any

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult
from pydantic import BeforeValidator, Field

from late.client.exceptions import LateAPIError
from late.mcp.chatgpt_server import API_BASE
from late.mcp.chatgpt_shapes import (
    AD_PLATFORMS,
    DAY_NAMES,
    POSTS_PAGE_SIZE_MAX,
    AccountAnalytics,
    BestTimes,
    BestTimeSlot,
    CancelResult,
    DailyMetrics,
    Metrics,
    PlatformAnalytics,
    PlatformTotals,
    Post,
    PostAnalytics,
    PostList,
    PostResult,
    PostStatus,
    PostTarget,
    Profile,
    SocialAccount,
    SocialAccountList,
    ValidationIssue,
    ValidationResult,
    account_analytics_result,
    accounts_result,
    analytics_window,
    best_times_result,
    cancel_result,
    cap_posts_limit,
    created_post_verb,
    listing,
    post_analytics_result,
    post_result,
    posts_result,
    profile_result,
    schedule_fields,
    shape_metrics,
    unpublished_or_refuse,
    update_body,
    validation_result,
    with_media_and_title,
)
from late.mcp.v2 import server as v2_server
from late.mcp.v2.execute import PreparedRequest, answer_text, body_of, send

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from fastmcp import FastMCP

    from late.mcp.v2.server import Executor
    from late.mcp.v2.spec import JsonObject, Operation

ACCOUNTS_PAGE_SIZE = 100
MAX_SCOPE_ACCOUNTS = 25
RANGE_MAX_DAYS = 366
STATUS_WINDOW_DAYS = 31
ACCOUNT_METRICS = "postCount,impressions,reach,likes,comments,shares,saves,clicks,views"
V1_VERIFY_PATH = "/v1/auth/verify"
_SLOTS_SHOWN = 10

logger = logging.getLogger(__name__)

SHAPED_OPERATIONS: Mapping[str, tuple[str, ...]] = {
    "get_profile": (),
    "list_social_accounts": ("listAccounts",),
    "list_posts": ("listPosts",),
    "get_post": ("getPost",),
    "validate_post": ("validatePost", "getAccount"),
    "schedule_post": ("createPost", "getAccount"),
    "publish_post_now": ("createPost", "getAccount"),
    "update_scheduled_post": ("getPost", "updatePost"),
    "cancel_scheduled_post": ("getPost", "deletePost"),
    "retry_failed_post": ("createPostRetry", "getPost"),
    "get_post_analytics": ("getPostMetrics",),
    "get_account_analytics": ("getAccountMetrics", "listAccounts"),
    "get_best_time_to_post": ("getPostMetrics", "listAccounts"),
}

V2_NOTES: Mapping[str, str] = {
    "list_posts": (
        f"With both status and account_id it reads the next {STATUS_WINDOW_DAYS} days for "
        f"scheduled posts and the last {STATUS_WINDOW_DAYS} days for the others, by "
        "scheduled time, so a draft with no time or a time outside that window is "
        "missing; leave account_id out to list every draft."
    ),
    "publish_post_now": (
        "Right after the call the links may still be empty while the platforms accept the "
        "post; read them with get_post."
    ),
    "retry_failed_post": (
        "The retry runs in the background: read the post again with get_post for its outcome."
    ),
    "get_account_analytics": (
        f"Without account_id it reads up to {MAX_SCOPE_ACCOUNTS} connected accounts, and a "
        f"range covers at most {RANGE_MAX_DAYS} days."
    ),
    "get_best_time_to_post": (
        "Ranked by engagement rate over posts published in the last 90 days. Without "
        f"account_id it reads up to {MAX_SCOPE_ACCOUNTS} connected accounts."
    ),
}

OUTPUT_MODELS = {
    "get_profile": Profile,
    "list_social_accounts": SocialAccountList,
    "list_posts": PostList,
    "get_post": PostResult,
    "validate_post": ValidationResult,
    "schedule_post": PostResult,
    "publish_post_now": PostResult,
    "update_scheduled_post": PostResult,
    "cancel_scheduled_post": CancelResult,
    "retry_failed_post": PostResult,
    "get_post_analytics": PostAnalytics,
    "get_account_analytics": AccountAnalytics,
    "get_best_time_to_post": BestTimes,
}


def is_posting_account(row: JsonObject) -> bool:
    platform = str(row.get("platform") or "")
    return bool(platform) and platform not in AD_PLATFORMS


def shape_account(row: JsonObject) -> SocialAccount:
    disconnected = row.get("status") == "disconnected"
    return SocialAccount(
        id=str(row["id"]),
        platform=str(row.get("platform")),
        username=row.get("username") or None,
        display_name=row.get("displayName") or None,
        status="needs_reconnection" if disconnected else "connected",
        profile_url=row.get("profileUrl") or None,
    )


def shape_post(row: JsonObject, usernames: Mapping[str, str]) -> Post:
    legs = [leg for leg in row.get("platforms") or [] if isinstance(leg, dict)]
    targets = [
        PostTarget(
            platform=str(leg.get("platform")),
            account_id=leg.get("accountId") or None,
            username=usernames.get(str(leg.get("accountId"))) or None,
            status=leg.get("status") or None,
            post_url=leg.get("platformPostUrl") or None,
            error=(leg.get("error") or {}).get("message") or None,
        )
        for leg in legs
    ]
    return Post(
        id=str(row["id"]),
        status=str(row.get("status") or "unknown"),
        content=row.get("content") or None,
        title=row.get("title") or None,
        scheduled_for=row.get("scheduledFor") or None,
        timezone=row.get("timezone") or None,
        published_at=max(
            (leg["publishedAt"] for leg in legs if leg.get("publishedAt")), default=None
        ),
        media_urls=[m["url"] for m in row.get("mediaItems") or [] if m.get("url")],
        targets=targets,
    )


def summed_metrics(rows: list[JsonObject], *, engagement_rate: object) -> Metrics:
    totals: dict[str, float] = {}
    for row in rows:
        for name, value in (row.get("metrics") or {}).items():
            if isinstance(value, (int, float)):
                totals[name] = totals.get(name, 0) + value
    totals.pop("engagementRate", None)
    if isinstance(engagement_rate, (int, float)):
        totals["engagementRate"] = engagement_rate
    return shape_metrics(totals)


def rows_of(body: object) -> list[JsonObject]:
    rows = body.get("data") if isinstance(body, dict) else None
    return [row for row in rows or [] if isinstance(row, dict)]


def next_cursor_of(body: object) -> str | None:
    pagination = body.get("pagination") if isinstance(body, dict) else None
    cursor = pagination.get("nextCursor") if isinstance(pagination, dict) else None
    return cursor if isinstance(cursor, str) else None


def is_not_found(exc: ToolError) -> bool:
    cause = exc.__cause__
    return isinstance(cause, LateAPIError) and cause.status_code == 404


def date_argument(value: str, name: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as exc:
        raise ToolError(f"{name} must be a date as YYYY-MM-DD, got {value!r}.") from exc


def refuse_range_over_max(start: str, end: str) -> None:
    days = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
    if days > RANGE_MAX_DAYS:
        raise ToolError(
            f"from_date to to_date covers {days} days; account analytics read at most "
            f"{RANGE_MAX_DAYS}. Ask for a shorter range."
        )


def status_window(status: str, *, now: datetime) -> JsonObject:
    span = timedelta(days=STATUS_WINDOW_DAYS)
    start, end = (now, now + span) if status == "scheduled" else (now - span, now)
    return {"fromDate": iso_instant(start), "toDate": iso_instant(end)}


def iso_instant(moment: datetime) -> str:
    return (
        moment.astimezone(timezone.utc)
        .isoformat(timespec="seconds")
        .replace("+00:00", "Z")
    )


class ShapedTools:
    def __init__(self, executor: Executor) -> None:
        self._executor = executor

    async def call(self, operation_id: str, arguments: JsonObject) -> Any:
        operation = self._executor.spec.operations[operation_id]
        return await self._executor.read(operation, arguments)

    async def _posting_accounts(
        self, *, platform: str | None = None, cursor: str | None = None
    ) -> tuple[list[JsonObject], str | None]:
        arguments = {
            "limit": ACCOUNTS_PAGE_SIZE,
            "platform": platform,
            "cursor": cursor,
        }
        body = await self.call(
            "listAccounts", {k: v for k, v in arguments.items() if v is not None}
        )
        return [r for r in rows_of(body) if is_posting_account(r)], next_cursor_of(body)

    async def _usernames(self, rows: list[JsonObject]) -> dict[str, str]:
        if not any(leg for row in rows for leg in row.get("platforms") or []):
            return {}
        try:
            accounts, _ = await self._posting_accounts()
        except ToolError:
            return {}
        return {
            str(a["id"]): a.get("username") or a.get("displayName") or ""
            for a in accounts
        }

    async def _shaped_post(self, row: JsonObject) -> Post:
        return shape_post(row, await self._usernames([row]))

    async def _targets(self, account_ids: list[str]) -> list[dict[str, str]]:
        if not account_ids:
            raise ToolError(
                "account_ids is required. Call list_social_accounts and pass the ids the user chose."
            )
        platforms: dict[str, str] = {}
        for account_id in dict.fromkeys(account_ids):
            try:
                account = await self.call("getAccount", {"accountId": account_id})
            except ToolError as exc:
                if not is_not_found(exc):
                    raise
                continue
            if isinstance(account, dict) and is_posting_account(account):
                platforms[account_id] = str(account["platform"])
        unknown = [i for i in account_ids if i not in platforms]
        if unknown:
            raise ToolError(
                f"Unknown account id(s): {', '.join(unknown)}. Call list_social_accounts for the current ids."
            )
        return [{"platform": platforms[i], "accountId": i} for i in account_ids]

    async def _scope_account_ids(
        self, *, account_id: str | None, platform: str | None
    ) -> list[str]:
        if account_id:
            return [account_id]
        accounts, _ = await self._posting_accounts(
            platform=platform.lower() if platform else None
        )
        return [str(a["id"]) for a in accounts][:MAX_SCOPE_ACCOUNTS]

    async def _unpublished_post(self, post_id: str, action: str) -> JsonObject:
        post = await self.call("getPost", {"postId": post_id})
        unpublished_or_refuse(post_id, post.get("status"), action)
        return post

    async def get_profile(self) -> ToolResult:
        request = PreparedRequest(method="GET", path=f"{API_BASE}{V1_VERIFY_PATH}")
        response = await send(request, bearer=v2_server.caller_bearer())
        answer_text(response, request)
        verified = body_of(response)
        if not isinstance(verified, dict):
            raise ToolError(
                "Zernio did not answer who is signed in. Try again in a moment."
            )
        return profile_result(verified)

    async def list_social_accounts(
        self,
        platform: str | None = Field(
            default=None, description="Only return accounts on this platform"
        ),
        cursor: str | None = Field(
            default=None,
            description="next_cursor of the previous page. Keep the same platform.",
        ),
    ) -> ToolResult:
        rows, next_cursor = await self._posting_accounts(
            platform=platform.lower() if platform else None, cursor=cursor
        )
        accounts = [shape_account(r) for r in rows]
        return accounts_result(
            SocialAccountList(accounts=accounts, next_cursor=next_cursor),
            platform=platform,
            cursor=cursor,
        )

    async def list_posts(
        self,
        status: PostStatus | None = Field(
            default=None, description="Only posts in this status"
        ),
        account_id: str | None = Field(
            default=None, description="Only posts targeting this social account"
        ),
        limit: Annotated[int, BeforeValidator(cap_posts_limit)] = Field(
            default=20,
            ge=1,
            le=POSTS_PAGE_SIZE_MAX,
            description="Maximum posts to return",
        ),
    ) -> ToolResult:
        arguments: JsonObject = {
            "limit": limit,
            "sort": "scheduled-desc",
            "include": "total",
        }
        if status:
            arguments["status"] = status
        if account_id:
            arguments["accountId"] = account_id
        if status and account_id:
            arguments.update(status_window(status, now=datetime.now(timezone.utc)))
        body = await self.call("listPosts", arguments)
        rows = rows_of(body)
        usernames = await self._usernames(rows)
        posts = [shape_post(r, usernames) for r in rows]
        total = total_count(body, fallback=len(posts))
        return posts_result(
            PostList(posts=posts, total=total), status=status, limit=limit
        )

    async def get_post(
        self, post_id: str = Field(description="Zernio post id")
    ) -> ToolResult:
        post = await self._shaped_post(await self.call("getPost", {"postId": post_id}))
        return post_result(post, "Found")

    async def validate_post(
        self,
        content: str = Field(description="Post text to check"),
        account_ids: list[str] = Field(
            description="Target social account ids from list_social_accounts"
        ),
        media_urls: list[str] | None = Field(
            default=None, description="Public image, video or PDF URLs to attach"
        ),
    ) -> ToolResult:
        body: JsonObject = {
            "content": content,
            "platforms": await self._targets(account_ids),
        }
        data = await self.call(
            "validatePost",
            {"body": with_media_and_title(body, media_urls=media_urls, title=None)},
        )
        issues = [
            ValidationIssue(
                platform=i.get("platform") or None,
                severity="warning" if i.get("severity") == "warning" else "error",
                message=str(i.get("message") or i),
            )
            for i in data.get("issues") or []
        ]
        return validation_result(
            ValidationResult(valid=bool(data.get("valid")), issues=issues)
        )

    async def _create(
        self,
        body: JsonObject,
        *,
        media_urls: list[str] | None,
        title: str | None,
    ) -> ToolResult:
        sent = with_media_and_title(body, media_urls=media_urls, title=title)
        post = await self._shaped_post(await self.call("createPost", {"body": sent}))
        return post_result(post, created_post_verb(post.status))

    async def schedule_post(
        self,
        content: str = Field(
            description="Post text. Platform limits apply, for example 280 characters on X"
        ),
        account_ids: list[str] = Field(
            description=(
                "Exact account ids the user selected after confirming the account names and "
                "platforms from list_social_accounts"
            )
        ),
        scheduled_for: str = Field(
            description=(
                "Confirmed date and time to publish, in ISO 8601 with a timezone offset such "
                "as 2026-10-01T09:00:00+02:00 or 2026-10-01T07:00:00Z"
            )
        ),
        timezone: str | None = Field(
            default=None,
            description=(
                "Required IANA timezone when scheduled_for has no UTC offset. A timezone is "
                "required to schedule."
            ),
        ),
        media_urls: list[str] | None = Field(
            default=None, description="Public image, video or PDF URLs to attach"
        ),
        title: str | None = Field(
            default=None, description="Title for YouTube or Pinterest"
        ),
    ) -> ToolResult:
        schedule = schedule_fields(scheduled_for, timezone)
        body: JsonObject = {
            "content": content,
            "platforms": await self._targets(account_ids),
            **schedule,
        }
        return await self._create(body, media_urls=media_urls, title=title)

    async def publish_post_now(
        self,
        content: str = Field(
            description="Post text. Platform limits apply, for example 280 characters on X"
        ),
        account_ids: list[str] = Field(
            description="Target social account ids from list_social_accounts"
        ),
        media_urls: list[str] | None = Field(
            default=None, description="Public image, video or PDF URLs to attach"
        ),
        title: str | None = Field(
            default=None, description="Title for YouTube or Pinterest"
        ),
    ) -> ToolResult:
        body: JsonObject = {
            "content": content,
            "platforms": await self._targets(account_ids),
            "publishNow": True,
        }
        return await self._create(body, media_urls=media_urls, title=title)

    async def update_scheduled_post(
        self,
        post_id: str = Field(description="Zernio post id"),
        content: str | None = Field(default=None, description="New post text"),
        scheduled_for: str | None = Field(
            default=None, description="New publish time, ISO 8601"
        ),
        timezone: str | None = Field(
            default=None,
            description="IANA timezone, needed only when scheduled_for has no UTC offset",
        ),
        media_urls: list[str] | None = Field(
            default=None,
            description="Replacement media URLs; an empty list removes media",
        ),
        title: str | None = Field(
            default=None, description="New title for YouTube or Pinterest"
        ),
    ) -> ToolResult:
        await self._unpublished_post(post_id, "edited")
        body = update_body(
            content=content,
            scheduled_for=scheduled_for,
            tz=timezone,
            media_urls=media_urls,
            title=title,
        )
        row = await self.call("updatePost", {"postId": post_id, "body": body})
        return post_result(await self._shaped_post(row), "Updated")

    async def cancel_scheduled_post(
        self, post_id: str = Field(description="Zernio post id")
    ) -> ToolResult:
        post = await self._unpublished_post(post_id, "deleted")
        await self.call("deletePost", {"postId": post_id})
        return cancel_result(post_id, post.get("status"))

    async def retry_failed_post(
        self, post_id: str = Field(description="Zernio post id of a failed post")
    ) -> ToolResult:
        job = await self.call("createPostRetry", {"postId": post_id, "body": {}})
        post = await self._shaped_post(await self.call("getPost", {"postId": post_id}))
        result = post_result(post, "Retrying")
        if isinstance(job, dict) and job.get("id"):
            result.content[0].text += f" Retry job {job['id']} is running."
        return result

    async def get_post_analytics(
        self, post_id: str = Field(description="Zernio post id of a published post")
    ) -> ToolResult:
        rows = rows_of(
            await self.call("getPostMetrics", {"postId": post_id, "include": "post"})
        )
        engagement_rate = (
            rows[0].get("metrics", {}).get("engagementRate") if len(rows) == 1 else None
        )
        if len(rows) > 1:
            pooled = rows_of(
                await self.call(
                    "getPostMetrics",
                    {"postId": post_id, "groupBy": "post", "metrics": "engagementRate"},
                )
            )
            engagement_rate = (
                pooled[0].get("metrics", {}).get("engagementRate") if pooled else None
            )
        return post_analytics_result(
            post_analytics(post_id, rows, engagement_rate=engagement_rate)
        )

    async def get_account_analytics(
        self,
        account_id: str | None = Field(
            default=None, description="Only this social account"
        ),
        platform: str | None = Field(
            default=None, description="Only this platform, for example instagram"
        ),
        from_date: str | None = Field(
            default=None, description="Start date YYYY-MM-DD, default 30 days ago"
        ),
        to_date: str | None = Field(
            default=None, description="End date YYYY-MM-DD, default today"
        ),
    ) -> ToolResult:
        start, end = analytics_window(
            from_date and date_argument(from_date, "from_date"),
            to_date and date_argument(to_date, "to_date"),
        )
        refuse_range_over_max(start, end)
        analytics = AccountAnalytics(
            from_date=start, to_date=end, days=[], platform_totals=[]
        )
        ids = await self._scope_account_ids(account_id=account_id, platform=platform)
        if not ids:
            return account_analytics_result(analytics)
        window = {
            "accountId": ",".join(ids),
            "fromDate": start,
            "toDate": end,
            "metrics": ACCOUNT_METRICS,
            "attribution": "publish",
        }
        days = rows_of(
            await self.call(
                "getAccountMetrics",
                {**window, "groupBy": "none", "granularity": "day"},
            )
        )
        totals = rows_of(
            await self.call(
                "getAccountMetrics",
                {**window, "groupBy": "platform", "granularity": "total"},
            )
        )
        return account_analytics_result(
            analytics.model_copy(
                update={
                    "days": [metric_day(row) for row in days],
                    "platform_totals": [platform_total(row) for row in totals],
                }
            )
        )

    async def get_best_time_to_post(
        self,
        account_id: str | None = Field(
            default=None, description="Only this social account"
        ),
        platform: str | None = Field(
            default=None, description="Only this platform, for example instagram"
        ),
    ) -> ToolResult:
        ids = await self._scope_account_ids(account_id=account_id, platform=platform)
        slots: list[JsonObject] = []
        if ids:
            arguments = {
                "accountId": ",".join(ids),
                "groupBy": "dayOfWeek,hour",
                "metrics": "engagementRate",
            }
            slots = rows_of(await self.call("getPostMetrics", arguments))
        return best_times_result(best_times(slots), measure="engagement rate")


def post_analytics(
    post_id: str, rows: list[JsonObject], *, engagement_rate: object
) -> PostAnalytics:
    content = next(
        ((r.get("post") or {}).get("content") for r in rows if r.get("post")), None
    )
    statuses = {str(r.get("syncStatus")) for r in rows}
    sync_status = (
        "synced"
        if statuses == {"synced"}
        else ("pending" if "pending" in statuses else None)
    )
    message = None
    if not rows:
        message = "No published publication of this post has metrics yet."
    elif sync_status == "pending":
        message = "Some platforms have not synced this post's numbers yet."
    return PostAnalytics(
        post_id=post_id,
        content=content or None,
        published_at=max(
            (r["publishedAt"] for r in rows if r.get("publishedAt")), default=None
        ),
        sync_status=sync_status,
        message=message,
        metrics=summed_metrics(rows, engagement_rate=engagement_rate),
        platforms=[
            PlatformAnalytics(
                platform=str(r.get("platform")),
                post_url=r.get("platformPostUrl") or None,
                sync_status=r.get("syncStatus") or None,
                metrics=shape_metrics(r.get("metrics")),
            )
            for r in rows
        ],
    )


def metric_day(row: JsonObject) -> DailyMetrics:
    metrics = row.get("metrics") or {}
    return DailyMetrics(
        date=str(row.get("date")),
        post_count=int(metrics.get("postCount") or 0),
        metrics=shape_metrics(metrics),
    )


def total_count(body: JsonObject, *, fallback: int) -> int:
    total = (body.get("pagination") or {}).get("total")
    count = total.get("count") if isinstance(total, dict) else None
    return count if isinstance(count, int) else fallback


def platform_total(row: JsonObject) -> PlatformTotals:
    metrics = row.get("metrics") or {}
    return PlatformTotals(
        platform=str(row.get("platform")),
        post_count=int(metrics.get("postCount") or 0),
        metrics=shape_metrics(metrics),
    )


def best_times(slots: list[JsonObject]) -> BestTimes:
    def rate(slot: JsonObject) -> float:
        return float((slot.get("metrics") or {}).get("engagementRate") or 0)

    ranked = sorted(slots, key=rate, reverse=True)
    return BestTimes(
        slots=[
            BestTimeSlot(
                day=DAY_NAMES[(int(s.get("dayOfWeek") or 1) - 1) % 7],
                hour_utc=int(s.get("hour") or 0),
                avg_engagement=round(rate(s), 2),
                post_count=int(s.get("postCount") or 0),
            )
            for s in ranked[:_SLOTS_SHOWN]
        ],
        based_on_posts=sum(int(s.get("postCount") or 0) for s in slots),
    )


def register_shaped_tools(
    server: FastMCP,
    *,
    executor: Executor,
    meta_of: Callable[[tuple[Operation, ...]], JsonObject],
) -> tuple[str, ...]:
    tools = ShapedTools(executor)
    operations = executor.spec.operations
    registered = []
    for name, operation_ids in SHAPED_OPERATIONS.items():
        missing = [op for op in operation_ids if op not in operations]
        if missing:
            logger.warning(
                "ChatGPT v2 tool %s needs %s, not in the spec; not listed",
                name,
                missing,
            )
            continue
        meta = meta_of(tuple(operations[op] for op in operation_ids))
        if name == "get_profile":
            meta = {**meta, "openai/profile": True}
        server.tool(
            name=name,
            **listing(name, note=V2_NOTES.get(name, "")),
            meta=meta,
            output_schema=OUTPUT_MODELS[name].model_json_schema(),
        )(getattr(tools, name))
        registered.append(name)
    return tuple(registered)
