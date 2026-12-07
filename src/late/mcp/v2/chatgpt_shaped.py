from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Annotated, Any

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult
from pydantic import BeforeValidator, Field

from late.client.exceptions import LateAPIError
from late.mcp.chatgpt_server import (
    _AD_PLATFORMS,
    _DAY_NAMES,
    _POSTS_PAGE_SIZE_MAX,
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
    _annotations,
    _cap_posts_limit,
    _describe_post,
    _media_items,
    _result,
    _schedule_fields,
    _shape_metrics,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from fastmcp import FastMCP
    from mcp.types import ToolAnnotations

    from late.mcp.v2.server import Executor
    from late.mcp.v2.spec import JsonObject, Operation

ACCOUNTS_PAGE_SIZE = 100
MAX_SCOPE_ACCOUNTS = 25
DAY_ROWS_LIMIT = 100
ACCOUNT_METRICS = "postCount,impressions,reach,likes,comments,shares,saves,clicks,views,engagementRate"
_UNEDITABLE_STATUSES = ("published", "publishing", "partial")
_SLOTS_SHOWN = 10

logger = logging.getLogger(__name__)

SHAPED_OPERATIONS: Mapping[str, tuple[str, ...]] = {
    "get_profile": ("verifyAuth",),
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

_READ = _annotations(
    read_only=True, destructive=False, open_world=False, idempotent=True
)

LISTINGS: Mapping[str, tuple[str, str, ToolAnnotations]] = {
    "get_profile": (
        "Get signed-in Zernio profile",
        "Use this to identify which Zernio account is connected, for example when the user has "
        "several Zernio accounts or asks who they are signed in as. Returns the stable user id "
        "plus name and email when available. Do not use it to look up other people.",
        _READ,
    ),
    "list_social_accounts": (
        "List connected social accounts",
        "Use this when the user wants to see which social media accounts are connected to Zernio, "
        "or before scheduling or publishing so you can pass the right account_ids. Returns each "
        "account's id, platform, username and connection status. Optionally filter by platform "
        "(instagram, tiktok, youtube, twitter, linkedin, facebook, threads, pinterest, reddit, "
        "bluesky, googlebusiness, telegram, snapchat, discord, slack).",
        _READ,
    ),
    "list_posts": (
        "List posts",
        "Use this when the user wants to review their scheduled, draft, published or failed posts, "
        "for example 'what is scheduled this week' or 'which posts failed'. Returns each post's id, "
        "status, text, scheduled time and per-platform status. Newest first. For one post's full "
        "details use get_post; for performance numbers use get_post_analytics.",
        _READ,
    ),
    "get_post": (
        "Get post details",
        "Use this when the user asks about one specific post: its full text, media, schedule, "
        "per-platform status, public links or failure reason. Requires the post id from list_posts "
        "or from an earlier create result.",
        _READ,
    ),
    "validate_post": (
        "Check a post against platform rules",
        "Use this whenever the user asks whether a text or media can go out, fits, or is allowed on "
        "a chosen platform, for example character limits or required media, and before scheduling "
        "when in doubt. Use it instead of answering from general knowledge: the rules are enforced "
        "by Zernio. Nothing is created. Returns valid true/false plus each error or warning with "
        "the platform it applies to.",
        _READ,
    ),
    "schedule_post": (
        "Schedule a post",
        "Use this when the user wants a post published later at a specific time on one or more of "
        "their connected accounts. The post stays editable and cancellable until that time. "
        "Requires the text, the account_ids from list_social_accounts and the time. Media is "
        "attached from public URLs. For publishing right now use publish_post_now instead; for a "
        "text-only check use validate_post.",
        _annotations(
            read_only=False, destructive=False, open_world=True, idempotent=False
        ),
    ),
    "publish_post_now": (
        "Publish a post immediately",
        "Use this only when the user explicitly wants the post live right now on one or more of "
        "their connected accounts. The content becomes public on those platforms immediately and "
        "this cannot be undone from ChatGPT, so confirm the final text and accounts with the user "
        "first. Calling it twice publishes twice. Returns the post; its public links appear once "
        "the platforms accept it (read them with get_post). To publish later use schedule_post.",
        _annotations(
            read_only=False, destructive=True, open_world=True, idempotent=False
        ),
    ),
    "update_scheduled_post": (
        "Edit a scheduled post",
        "Use this when the user wants to change the text, media, title or publish time of a post "
        "that has not been published yet (draft, scheduled or failed). Only the fields given are "
        "changed; new media_urls replace the existing media. Published posts cannot be edited here. "
        "Requires the post id from list_posts.",
        _annotations(
            read_only=False, destructive=True, open_world=False, idempotent=True
        ),
    ),
    "cancel_scheduled_post": (
        "Cancel a scheduled post",
        "Use this when the user wants to delete a draft, scheduled or failed post so it will not "
        "be published. This removes the post from Zernio and cannot be undone. Posts that are "
        "already published are left untouched and this tool reports that. Requires the post id "
        "from list_posts.",
        _annotations(
            read_only=False, destructive=True, open_world=False, idempotent=True
        ),
    ),
    "retry_failed_post": (
        "Retry a failed post",
        "Use this when a post shows status failed and the user wants Zernio to try publishing it "
        "again on the platforms that failed. This publishes the same content publicly on retry, so "
        "confirm with the user first. Requires the post id from list_posts. Read the failure reason "
        "with get_post before retrying; a reconnect or content fix may be needed first. The retry "
        "runs in the background: read the post again with get_post for its outcome.",
        _annotations(
            read_only=False, destructive=True, open_world=True, idempotent=False
        ),
    ),
    "get_post_analytics": (
        "Get analytics for one post",
        "Use this when the user asks how a specific published post performed: impressions, reach, "
        "likes, comments, shares, saves, clicks, views and engagement rate, per platform. Numbers "
        "sync from the platforms periodically, so a just-published post may report pending data. "
        "Requires the post id from list_posts.",
        _READ,
    ),
    "get_account_analytics": (
        "Get daily analytics across accounts",
        "Use this when the user asks how their accounts or platforms performed over a period, for "
        "example 'how did Instagram do last month'. Returns daily totals (impressions, reach, likes, "
        "comments, shares, saves, clicks, views) and per-platform totals for the date range, "
        "defaulting to the last 30 days. Filter by account_id or platform; without account_id it "
        f"reads up to {MAX_SCOPE_ACCOUNTS} connected accounts. For a single post use "
        "get_post_analytics.",
        _READ,
    ),
    "get_best_time_to_post": (
        "Get best times to post",
        "Use this when the user asks when they should post for the most engagement. Computed from "
        "the engagement rate of the user's own posts published in the last 90 days, as weekday and "
        "hour in UTC, best first. Filter by account_id or platform; without account_id it reads up "
        f"to {MAX_SCOPE_ACCOUNTS} connected accounts. Returns nothing useful until the account has "
        "published posts with synced analytics.",
        _READ,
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
    return bool(platform) and platform not in _AD_PLATFORMS


def shape_account(row: JsonObject) -> SocialAccount:
    return SocialAccount(
        id=str(row["id"]),
        platform=str(row.get("platform")),
        username=row.get("username") or None,
        display_name=row.get("displayName") or None,
        status="needs_reconnection"
        if row.get("status") == "disconnected"
        else "connected",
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


def summed_metrics(rows: list[JsonObject]) -> Metrics:
    totals: dict[str, float] = {}
    for row in rows:
        for name, value in (row.get("metrics") or {}).items():
            if isinstance(value, (int, float)):
                totals[name] = totals.get(name, 0) + value
    if len(rows) != 1:
        totals.pop("engagementRate", None)
    return _shape_metrics(totals)


def rows_of(body: object) -> list[JsonObject]:
    rows = body.get("data") if isinstance(body, dict) else None
    return [row for row in rows or [] if isinstance(row, dict)]


def next_cursor_of(body: object) -> str | None:
    pagination = body.get("pagination") if isinstance(body, dict) else None
    return (
        (pagination or {}).get("nextCursor") if isinstance(pagination, dict) else None
    )


def is_not_found(exc: ToolError) -> bool:
    cause = exc.__cause__
    return isinstance(cause, LateAPIError) and cause.status_code == 404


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
        if post.get("status") in _UNEDITABLE_STATUSES:
            raise ToolError(
                f"Post {post_id} is {post['status']} and cannot be {action} from ChatGPT. "
                "Only draft, scheduled and failed posts can be changed."
            )
        return post

    async def get_profile(self) -> ToolResult:
        data = await self.call("verifyAuth", {})
        user = data.get("user") or {}
        profile = Profile(
            id=str(user.get("id")),
            name=user.get("name") or None,
            email=user.get("email") or None,
        )
        return _result(
            profile,
            f"Signed in to Zernio as {profile.email or profile.name or profile.id}.",
        )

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
        listing = SocialAccountList(accounts=accounts, next_cursor=next_cursor)
        if not accounts and not next_cursor:
            return _result(
                listing,
                "No connected social accounts match. Accounts are connected at zernio.com.",
            )
        lines = [
            f"- {a.platform} @{a.username or a.display_name or a.id} ({a.status}, id {a.id})"
            for a in accounts
        ]
        more = (
            f"\nMore accounts exist: pass cursor={next_cursor}." if next_cursor else ""
        )
        return _result(
            listing,
            f"{len(accounts)} connected account(s):\n" + "\n".join(lines) + more,
        )

    async def list_posts(
        self,
        status: PostStatus | None = Field(
            default=None, description="Only posts in this status"
        ),
        account_id: str | None = Field(
            default=None, description="Only posts targeting this social account"
        ),
        limit: Annotated[int, BeforeValidator(_cap_posts_limit)] = Field(
            default=20,
            ge=1,
            le=_POSTS_PAGE_SIZE_MAX,
            description="Maximum posts to return",
        ),
    ) -> ToolResult:
        arguments = {
            "limit": limit,
            "sort": "scheduled-desc",
            "include": "total",
            "status": status,
            "accountId": account_id,
        }
        body = await self.call(
            "listPosts", {k: v for k, v in arguments.items() if v is not None}
        )
        rows = rows_of(body)
        usernames = await self._usernames(rows)
        posts = [shape_post(r, usernames) for r in rows]
        total = int((body.get("pagination") or {}).get("total") or len(posts))
        listing = PostList(posts=posts, total=total)
        if not posts:
            return _result(
                listing, f"No {status or ''} posts found.".replace("  ", " ")
            )
        lines = [
            f"- {p.id} [{p.status}] {(p.content or p.title or '')[:80]!r}"
            + (f" scheduled {p.scheduled_for}" if p.scheduled_for else "")
            + " -> "
            + ", ".join(t.platform for t in p.targets)
            for p in posts
        ]
        more = ""
        if limit == _POSTS_PAGE_SIZE_MAX and total > len(posts):
            more = (
                f"\n{_POSTS_PAGE_SIZE_MAX} is the most one call returns (larger limits are "
                "capped); these are the newest. Narrow with status or account_id to see others."
            )
        return _result(
            listing, f"{len(posts)} of {total} post(s):\n" + "\n".join(lines) + more
        )

    async def get_post(
        self, post_id: str = Field(description="Zernio post id")
    ) -> ToolResult:
        post = await self._shaped_post(await self.call("getPost", {"postId": post_id}))
        return _result(PostResult(post=post), _describe_post(post, "Found"))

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
        if media_urls:
            body["mediaItems"] = _media_items(media_urls)
        data = await self.call("validatePost", {"body": body})
        issues = [
            ValidationIssue(
                platform=i.get("platform") or None,
                severity="warning" if i.get("severity") == "warning" else "error",
                message=str(i.get("message") or i),
            )
            for i in data.get("issues") or []
        ]
        result = ValidationResult(valid=bool(data.get("valid")), issues=issues)
        if not issues:
            return _result(result, "The post passes every platform check.")
        lines = [
            f"- {i.severity}{' (' + i.platform + ')' if i.platform else ''}: {i.message}"
            for i in issues
        ]
        heading = "Valid with warnings:\n" if result.valid else "Not valid:\n"
        return _result(result, heading + "\n".join(lines))

    async def _create(self, body: JsonObject, verb: str) -> ToolResult:
        post = await self._shaped_post(await self.call("createPost", {"body": body}))
        return _result(PostResult(post=post), _describe_post(post, verb))

    async def schedule_post(
        self,
        content: str = Field(
            description="Post text. Platform limits apply, for example 280 characters on X"
        ),
        account_ids: list[str] = Field(
            description="Target social account ids from list_social_accounts"
        ),
        scheduled_for: str = Field(
            description="When to publish, ISO 8601 such as 2026-10-01T09:00:00+02:00"
        ),
        timezone: str | None = Field(
            default=None,
            description="IANA timezone, needed only when scheduled_for has no UTC offset",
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
            **_schedule_fields(scheduled_for, timezone),
        }
        return await self._create(
            with_media_and_title(body, media_urls=media_urls, title=title), "Scheduled"
        )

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
        return await self._create(
            with_media_and_title(body, media_urls=media_urls, title=title), "Published"
        )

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
        body: JsonObject = {}
        if content is not None:
            body["content"] = content
        if scheduled_for is not None:
            body.update(_schedule_fields(scheduled_for, timezone))
        if media_urls is not None:
            body["mediaItems"] = _media_items(media_urls)
        if title is not None:
            body["title"] = title
        if not body:
            raise ToolError(
                "Nothing to change: pass content, scheduled_for, media_urls or title."
            )
        post = await self._shaped_post(
            await self.call("updatePost", {"postId": post_id, "body": body})
        )
        return _result(PostResult(post=post), _describe_post(post, "Updated"))

    async def cancel_scheduled_post(
        self, post_id: str = Field(description="Zernio post id")
    ) -> ToolResult:
        post = await self._unpublished_post(post_id, "deleted")
        await self.call("deletePost", {"postId": post_id})
        result = CancelResult(
            post_id=post_id, deleted=True, previous_status=str(post.get("status"))
        )
        return _result(
            result,
            f"Deleted post {post_id} (was {result.previous_status}). It will not be published.",
        )

    async def retry_failed_post(
        self, post_id: str = Field(description="Zernio post id of a failed post")
    ) -> ToolResult:
        job = await self.call("createPostRetry", {"postId": post_id, "body": {}})
        post = await self._shaped_post(await self.call("getPost", {"postId": post_id}))
        queued = (
            f" Retry job {job['id']} is running."
            if isinstance(job, dict) and job.get("id")
            else ""
        )
        return _result(PostResult(post=post), _describe_post(post, "Retrying") + queued)

    async def get_post_analytics(
        self, post_id: str = Field(description="Zernio post id of a published post")
    ) -> ToolResult:
        rows = rows_of(
            await self.call("getPostMetrics", {"postId": post_id, "include": "post"})
        )
        analytics = post_analytics(post_id, rows)
        m = analytics.metrics
        summary = (
            f"Post {analytics.post_id}: {m.impressions} impressions, {m.likes} likes, {m.comments} comments, "
            f"{m.shares} shares, {m.views} views"
            + (
                f", engagement rate {m.engagement_rate}%"
                if m.engagement_rate is not None
                else ""
            )
            + (f". {analytics.message}" if analytics.message else ".")
        )
        return _result(analytics, summary)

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
        today = datetime.now(timezone.utc).date()
        start = from_date or (today - timedelta(days=30)).isoformat()
        end = to_date or today.isoformat()
        empty = AccountAnalytics(
            from_date=start, to_date=end, days=[], platform_totals=[]
        )
        ids = await self._scope_account_ids(account_id=account_id, platform=platform)
        if not ids:
            return _result(empty, "No connected social accounts match.")
        window = {
            "accountId": ",".join(ids),
            "fromDate": start,
            "toDate": end,
            "metrics": ACCOUNT_METRICS,
        }
        days = await self.call(
            "getAccountMetrics",
            {
                **window,
                "groupBy": "none",
                "granularity": "day",
                "limit": DAY_ROWS_LIMIT,
            },
        )
        totals = await self.call(
            "getAccountMetrics",
            {**window, "groupBy": "platform", "granularity": "total"},
        )
        analytics = empty.model_copy(
            update={
                "days": [metric_day(row) for row in rows_of(days)],
                "platform_totals": [platform_total(row) for row in rows_of(totals)],
            }
        )
        if not analytics.platform_totals:
            return _result(analytics, f"No analytics between {start} and {end}.")
        lines = [
            f"- {t.platform}: {t.post_count} posts, {t.metrics.impressions} impressions, {t.metrics.likes} likes, "
            f"{t.metrics.comments} comments"
            for t in analytics.platform_totals
        ]
        return _result(analytics, f"Totals {start} to {end}:\n" + "\n".join(lines))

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
        best = best_times(slots)
        if not best.slots:
            return _result(
                best, "Not enough published posts with analytics to suggest a time yet."
            )
        lines = [
            f"- {s.day} {s.hour_utc:02d}:00 UTC (engagement rate {s.avg_engagement}, {s.post_count} posts)"
            for s in best.slots[:5]
        ]
        return _result(best, "Best times to post (UTC):\n" + "\n".join(lines))


def with_media_and_title(
    body: JsonObject, *, media_urls: list[str] | None, title: str | None
) -> JsonObject:
    items = _media_items(media_urls)
    return {
        **body,
        **({"mediaItems": items} if items else {}),
        **({"title": title} if title else {}),
    }


def post_analytics(post_id: str, rows: list[JsonObject]) -> PostAnalytics:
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
        metrics=summed_metrics(rows),
        platforms=[
            PlatformAnalytics(
                platform=str(r.get("platform")),
                post_url=r.get("platformPostUrl") or None,
                sync_status=r.get("syncStatus") or None,
                metrics=_shape_metrics(r.get("metrics")),
            )
            for r in rows
        ],
    )


def metric_day(row: JsonObject) -> DailyMetrics:
    metrics = row.get("metrics") or {}
    return DailyMetrics(
        date=str(row.get("date")),
        post_count=int(metrics.get("postCount") or 0),
        metrics=_shape_metrics(metrics),
    )


def platform_total(row: JsonObject) -> PlatformTotals:
    metrics = row.get("metrics") or {}
    return PlatformTotals(
        platform=str(row.get("platform")),
        post_count=int(metrics.get("postCount") or 0),
        metrics=_shape_metrics(metrics),
    )


def best_times(slots: list[JsonObject]) -> BestTimes:
    def rate(slot: JsonObject) -> float:
        return float((slot.get("metrics") or {}).get("engagementRate") or 0)

    ranked = sorted(slots, key=rate, reverse=True)
    return BestTimes(
        slots=[
            BestTimeSlot(
                day=_DAY_NAMES[(int(s.get("dayOfWeek") or 1) - 1) % 7],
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
        title, description, annotations = LISTINGS[name]
        meta = meta_of(tuple(operations[op] for op in operation_ids))
        if name == "get_profile":
            meta = {**meta, "openai/profile": True}
        server.tool(
            name=name,
            title=title,
            description=description,
            annotations=annotations,
            meta=meta,
            output_schema=OUTPUT_MODELS[name].model_json_schema(),
        )(getattr(tools, name))
        registered.append(name)
    return tuple(registered)
