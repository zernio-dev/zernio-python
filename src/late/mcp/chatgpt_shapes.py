from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Literal, NamedTuple
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult
from mcp.types import TextContent, ToolAnnotations
from pydantic import BaseModel, Field

from late.mcp.media_items import media_item
from late.mcp.middleware.well_formed_output import well_formed_value

POSTS_PAGE_SIZE_MAX = 50
DAY_NAMES = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]
AD_PLATFORMS = frozenset(
    {
        "metaads",
        "tiktokads",
        "googleads",
        "linkedinads",
        "pinterestads",
        "xads",
        "openaiads",
        "redditads",
        "whopads",
    }
)

PostStatus = Literal["draft", "scheduled", "published", "failed"]


class Profile(BaseModel):
    id: str = Field(description="Stable Zernio user id for the signed-in account")
    name: str | None = None
    email: str | None = None


class SocialAccount(BaseModel):
    id: str = Field(description="Account id to pass as account_id / account_ids")
    platform: str
    username: str | None = None
    display_name: str | None = None
    status: Literal["connected", "needs_reconnection", "disconnected"]
    profile_url: str | None = None


class SocialAccountList(BaseModel):
    accounts: list[SocialAccount]
    next_cursor: str | None = None


class PostTarget(BaseModel):
    platform: str
    account_id: str | None = None
    username: str | None = None
    status: str | None = Field(
        default=None, description="pending, publishing, published or failed"
    )
    post_url: str | None = Field(default=None, description="Public URL once published")
    error: str | None = None


class Post(BaseModel):
    id: str
    status: str = Field(
        description="draft, scheduled, publishing, published, failed or partial"
    )
    content: str | None = None
    title: str | None = None
    scheduled_for: str | None = Field(default=None, description="ISO 8601, UTC")
    timezone: str | None = None
    published_at: str | None = None
    media_urls: list[str] = Field(default_factory=list)
    targets: list[PostTarget]


class PostList(BaseModel):
    posts: list[Post]
    total: int


class PostResult(BaseModel):
    post: Post


class CancelResult(BaseModel):
    post_id: str
    deleted: bool
    previous_status: str


class ValidationIssue(BaseModel):
    platform: str | None = None
    severity: Literal["error", "warning"]
    message: str


class ValidationResult(BaseModel):
    valid: bool
    issues: list[ValidationIssue]


class Metrics(BaseModel):
    impressions: int = 0
    reach: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    clicks: int = 0
    views: int = 0
    engagement_rate: float | None = None


class PlatformAnalytics(BaseModel):
    platform: str
    username: str | None = None
    status: str | None = None
    post_url: str | None = None
    sync_status: str | None = Field(
        default=None, description="synced, pending or unavailable"
    )
    metrics: Metrics | None = None


class PostAnalytics(BaseModel):
    post_id: str
    content: str | None = None
    status: str | None = None
    published_at: str | None = None
    sync_status: str | None = None
    message: str | None = Field(
        default=None, description="Explains pending or unavailable data"
    )
    metrics: Metrics
    platforms: list[PlatformAnalytics]


class DailyMetrics(BaseModel):
    date: str
    post_count: int
    metrics: Metrics


class PlatformTotals(BaseModel):
    platform: str
    post_count: int
    metrics: Metrics


class AccountAnalytics(BaseModel):
    from_date: str
    to_date: str
    days: list[DailyMetrics]
    platform_totals: list[PlatformTotals]


class BestTimeSlot(BaseModel):
    day: str
    hour_utc: int
    avg_engagement: float
    post_count: int


class BestTimes(BaseModel):
    slots: list[BestTimeSlot] = Field(description="Best slots first")
    based_on_posts: int


def tool_result(model: BaseModel, summary: str) -> ToolResult:
    return ToolResult(
        content=[TextContent(type="text", text=summary)],
        structured_content=well_formed_value(
            model.model_dump(mode="json", exclude_none=True)
        ),
    )


def tool_annotations(
    *, read_only: bool, destructive: bool, open_world: bool, idempotent: bool
) -> ToolAnnotations:
    return ToolAnnotations(
        readOnlyHint=read_only,
        destructiveHint=destructive,
        openWorldHint=open_world,
        idempotentHint=idempotent,
    )


def cap_posts_limit(value: Any) -> Any:
    is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
    if is_number and value > POSTS_PAGE_SIZE_MAX:
        return POSTS_PAGE_SIZE_MAX
    return value


def media_items_of(media_urls: list[str] | None) -> list[dict[str, str]]:
    return [media_item(url) for url in media_urls or []]


def schedule_fields(scheduled_for: str, tz: str | None) -> dict[str, str]:
    raw = scheduled_for.strip()
    try:
        parsed = datetime.fromisoformat(
            raw[:-1] + "+00:00" if raw.endswith(("Z", "z")) else raw
        )
    except ValueError as exc:
        raise ToolError(
            f"scheduled_for must be ISO 8601, for example 2026-10-01T09:00:00+02:00: {exc}"
        ) from exc
    if parsed.tzinfo is not None:
        parsed_utc = parsed.astimezone(timezone.utc)
        if parsed_utc <= datetime.now(timezone.utc):
            raise ToolError(
                "scheduled_for is in the past. Use publish_post_now to publish immediately."
            )
        return {
            "scheduledFor": parsed_utc.isoformat().replace("+00:00", "Z"),
            "timezone": "UTC",
        }
    cleaned_tz = tz.strip() if tz else ""
    if not cleaned_tz:
        raise ToolError(
            "scheduled_for has no UTC offset. Add the offset (2026-10-01T09:00:00+02:00) or pass the "
            "user's IANA timezone, for example Europe/Madrid."
        )
    try:
        zone: ZoneInfo | None = ZoneInfo(cleaned_tz)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        if available_timezones() or isinstance(exc, ValueError):
            raise ToolError(
                f"Invalid timezone {cleaned_tz!r}. Pass a valid IANA timezone, for example Europe/Madrid."
            ) from exc
        zone = None
    if (
        zone is not None
        and parsed.replace(tzinfo=zone).astimezone(timezone.utc)
        <= datetime.now(timezone.utc)
    ):
        raise ToolError(
            "scheduled_for is in the past. Use publish_post_now to publish immediately."
        )
    return {"scheduledFor": parsed.isoformat(), "timezone": cleaned_tz}


def shape_metrics(raw: dict[str, Any] | None) -> Metrics:
    raw = raw or {}
    return Metrics(
        impressions=int(raw.get("impressions") or 0),
        reach=int(raw.get("reach") or 0),
        likes=int(raw.get("likes") or 0),
        comments=int(raw.get("comments") or 0),
        shares=int(raw.get("shares") or 0),
        saves=int(raw.get("saves") or 0),
        clicks=int(raw.get("clicks") or 0),
        views=int(raw.get("views") or 0),
        engagement_rate=raw.get("engagementRate"),
    )


def describe_post(post: Post, verb: str) -> str:
    where = ", ".join(
        f"{t.platform}{' @' + t.username if t.username else ''}" for t in post.targets
    )
    when = (
        f" for {post.scheduled_for}"
        if post.scheduled_for and post.status == "scheduled"
        else ""
    )
    urls = [t.post_url for t in post.targets if t.post_url]
    tail = f" Links: {', '.join(urls)}" if urls else ""
    return f"{verb} post {post.id} ({post.status}) to {where}{when}.{tail}"


class ShapedListing(NamedTuple):
    title: str
    description: str
    annotations: ToolAnnotations


_READ = tool_annotations(
    read_only=True, destructive=False, open_world=False, idempotent=True
)

SHAPED_LISTINGS: dict[str, ShapedListing] = {
    "get_profile": ShapedListing(
        "Get signed-in Zernio profile",
        "Use this to identify which Zernio account is connected, for example when the user has "
        "several Zernio accounts or asks who they are signed in as. Returns the stable account id "
        "plus name and email when available. Do not use it to look up other people.",
        _READ,
    ),
    "list_social_accounts": ShapedListing(
        "List connected social accounts",
        "Use this when the user wants to see which social media accounts are connected to Zernio, "
        "or before scheduling or publishing so you can pass the right account_ids. Returns each "
        "account's id, platform, username and connection status. Optionally filter by platform "
        "(instagram, tiktok, youtube, twitter, linkedin, facebook, threads, pinterest, reddit, "
        "bluesky, googlebusiness, telegram, snapchat, discord, slack).",
        _READ,
    ),
    "list_posts": ShapedListing(
        "List posts",
        "Use this when the user wants to review their scheduled, draft, published or failed posts, "
        "for example 'what is scheduled this week' or 'which posts failed'. Returns each post's id, "
        "status, text, scheduled time and per-platform status. Newest first. For one post's full "
        "details use get_post; for performance numbers use get_post_analytics.",
        _READ,
    ),
    "get_post": ShapedListing(
        "Get post details",
        "Use this when the user asks about one specific post: its full text, media, schedule, "
        "per-platform status, public links or failure reason. Requires the post id from list_posts "
        "or from an earlier create result.",
        _READ,
    ),
    "validate_post": ShapedListing(
        "Check a post against platform rules",
        "Use this whenever the user asks whether a text or media can go out, fits, or is allowed on "
        "a chosen platform, for example character limits or required media, and before scheduling "
        "when in doubt. Use it instead of answering from general knowledge: the rules are enforced "
        "by Zernio. Nothing is created. Returns valid true/false plus each error or warning with "
        "the platform it applies to.",
        _READ,
    ),
    "schedule_post": ShapedListing(
        "Schedule a post",
        "Use this when the user wants a post published later at a specific time on one or more of "
        "their connected accounts. Before calling it, use list_social_accounts, show the user the "
        "exact post text, the selected account names and platforms, and the date, time, and "
        "timezone (plus any media URLs or title if present), and wait for the user's explicit "
        "approval. Pass account_ids for the accounts the user selected. A timezone (IANA name or "
        "UTC offset) is required; if it is missing or unclear, ask the user and do not schedule. "
        "The post stays editable and cancellable until that time. Media is attached from public "
        "URLs. For publishing right now use publish_post_now instead; for a text-only check use "
        "validate_post.",
        tool_annotations(
            read_only=False, destructive=False, open_world=True, idempotent=False
        ),
    ),
    "publish_post_now": ShapedListing(
        "Publish a post immediately",
        "Use this only when the user explicitly wants the post live right now on one or more of "
        "their connected accounts. The content becomes public on those platforms immediately and "
        "this cannot be undone from ChatGPT, so confirm the final text and accounts with the user "
        "first. Calling it twice publishes twice. Returns the post with its public links. To "
        "publish later use schedule_post.",
        tool_annotations(
            read_only=False, destructive=True, open_world=True, idempotent=False
        ),
    ),
    "update_scheduled_post": ShapedListing(
        "Edit a scheduled post",
        "Use this when the user wants to change the text, media, title or publish time of a post "
        "that has not been published yet (draft, scheduled or failed). Only the fields given are "
        "changed; new media_urls replace the existing media. Published posts cannot be edited here. "
        "Requires the post id from list_posts.",
        tool_annotations(
            read_only=False, destructive=True, open_world=False, idempotent=True
        ),
    ),
    "cancel_scheduled_post": ShapedListing(
        "Cancel a scheduled post",
        "Use this when the user wants to delete a draft, scheduled or failed post so it will not "
        "be published. This removes the post from Zernio and cannot be undone. Posts that are "
        "already published are left untouched and this tool reports that. Requires the post id "
        "from list_posts.",
        tool_annotations(
            read_only=False, destructive=True, open_world=False, idempotent=True
        ),
    ),
    "retry_failed_post": ShapedListing(
        "Retry a failed post",
        "Use this when a post shows status failed and the user wants Zernio to try publishing it "
        "again on the platforms that failed. This publishes the same content publicly on retry, so "
        "confirm with the user first. Requires the post id from list_posts. Read the failure reason "
        "with get_post before retrying; a reconnect or content fix may be needed first.",
        tool_annotations(
            read_only=False, destructive=True, open_world=True, idempotent=False
        ),
    ),
    "get_post_analytics": ShapedListing(
        "Get analytics for one post",
        "Use this when the user asks how a specific published post performed: impressions, reach, "
        "likes, comments, shares, saves, clicks, views and engagement rate, per platform. Numbers "
        "sync from the platforms periodically, so a just-published post may report pending data. "
        "Requires the post id from list_posts.",
        _READ,
    ),
    "get_account_analytics": ShapedListing(
        "Get daily analytics across accounts",
        "Use this when the user asks how their accounts or platforms performed over a period, for "
        "example 'how did Instagram do last month'. Returns daily totals (impressions, reach, likes, "
        "comments, shares, saves, clicks, views) and per-platform totals for the date range, "
        "defaulting to the last 30 days. Filter by account_id or platform. For a single post use "
        "get_post_analytics.",
        _READ,
    ),
    "get_best_time_to_post": ShapedListing(
        "Get best times to post",
        "Use this when the user asks when they should post for the most engagement. Computed from "
        "the engagement history of the user's own published posts, as weekday and hour in UTC, best "
        "first. Filter by account_id or platform. Returns nothing useful until the account has "
        "published posts with synced analytics.",
        _READ,
    ),
}


def listing(name: str, *, note: str = "") -> dict[str, Any]:
    shaped = SHAPED_LISTINGS[name]
    description = f"{shaped.description} {note}" if note else shaped.description
    return {
        "title": shaped.title,
        "description": description,
        "annotations": shaped.annotations,
    }


def profile_result(verified: dict[str, Any]) -> ToolResult:
    profile = Profile(
        id=str(verified["userId"]),
        name=verified.get("name") or None,
        email=verified.get("email") or None,
    )
    who = profile.email or profile.name or profile.id
    return tool_result(profile, f"Signed in to Zernio as {who}.")


def accounts_result(
    listing: SocialAccountList, *, platform: str | None, cursor: str | None
) -> ToolResult:
    accounts, next_cursor = listing.accounts, listing.next_cursor
    connections = "https://zernio.com/dashboard/connections"
    verify = "Then run list_social_accounts again to check the account."
    if not accounts:
        if next_cursor:
            return tool_result(
                listing,
                "No social accounts on this page. Continue with the same filters "
                f"and cursor={next_cursor}.",
            )
        if cursor:
            return tool_result(listing, "No more matching social accounts.")
        if platform:
            return tool_result(
                listing,
                "No matches for this platform. To see other networks, run "
                "list_social_accounts without the platform filter. "
                f"To add an account, sign in at {connections}. {verify}",
            )
        return tool_result(
            listing,
            f"No social accounts found. Choose a network and sign in at {connections}. {verify}",
        )
    connected = sum(a.status == "connected" for a in accounts)
    lines = [f"Social accounts on this page ({connected} of {len(accounts)} connected)"]
    lines.extend(
        f"- {a.platform} @{a.username or a.display_name or a.id} ({a.status.replace('_', ' ')}, id {a.id})"
        for a in accounts
    )
    if connected < len(accounts):
        lines.append(
            f"Reconnect accounts that need attention at {connections}. {verify}"
        )
    if next_cursor:
        lines.append(f"More accounts exist: pass cursor={next_cursor}.")
    return tool_result(listing, "\n".join(lines))


def posts_result(listing: PostList, *, status: str | None, limit: int) -> ToolResult:
    posts, total = listing.posts, listing.total
    if not posts:
        return tool_result(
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
    if limit == POSTS_PAGE_SIZE_MAX and total > len(posts):
        more = (
            f"\n{POSTS_PAGE_SIZE_MAX} is the most one call returns (larger limits are "
            "capped); these are the newest. Narrow with status or account_id to see others."
        )
    return tool_result(
        listing, f"{len(posts)} of {total} post(s):\n" + "\n".join(lines) + more
    )


_CREATE_VERBS: dict[str, str] = {
    "scheduled": "Scheduled",
    "published": "Published",
    "publishing": "Submitted",
    "partial": "Partially published",
    "draft": "Saved",
    "failed": "Created",
}


def created_post_verb(status: str) -> str:
    """Choose a create summary verb strictly from the API-confirmed post status."""
    return _CREATE_VERBS.get(status, "Created")


def post_result(post: Post, verb: str, *, note: str | None = None) -> ToolResult:
    summary = describe_post(post, verb)
    if note:
        summary = f"{note} {summary}"
    return tool_result(PostResult(post=post), summary)


def validation_result(result: ValidationResult) -> ToolResult:
    if not result.issues:
        return tool_result(result, "The post passes every platform check.")
    lines = [
        f"- {i.severity}{' (' + i.platform + ')' if i.platform else ''}: {i.message}"
        for i in result.issues
    ]
    return tool_result(
        result,
        ("Valid with warnings:\n" if result.valid else "Not valid:\n")
        + "\n".join(lines),
    )


def unpublished_or_refuse(post_id: str, status: object, action: str) -> None:
    if status in ("published", "publishing", "partial"):
        raise ToolError(
            f"Post {post_id} is {status} and cannot be {action} from ChatGPT. "
            "Only draft, scheduled and failed posts can be changed."
        )


def update_body(
    *,
    content: str | None,
    scheduled_for: str | None,
    tz: str | None,
    media_urls: list[str] | None,
    title: str | None,
) -> dict[str, Any]:
    body: dict[str, Any] = {}
    if content is not None:
        body["content"] = content
    if scheduled_for is not None:
        body.update(schedule_fields(scheduled_for, tz))
    if media_urls is not None:
        body["mediaItems"] = media_items_of(media_urls)
    if title is not None:
        body["title"] = title
    if not body:
        raise ToolError(
            "Nothing to change: pass content, scheduled_for, media_urls or title."
        )
    return body


def cancel_result(post_id: str, previous_status: object) -> ToolResult:
    result = CancelResult(
        post_id=post_id, deleted=True, previous_status=str(previous_status)
    )
    return tool_result(
        result,
        f"Deleted post {post_id} (was {result.previous_status}). It will not be published.",
    )


def post_analytics_result(analytics: PostAnalytics) -> ToolResult:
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
    return tool_result(analytics, summary)


def account_analytics_result(analytics: AccountAnalytics) -> ToolResult:
    start, end = analytics.from_date, analytics.to_date
    if not analytics.platform_totals:
        return tool_result(analytics, f"No analytics between {start} and {end}.")
    lines = [
        f"- {t.platform}: {t.post_count} posts, {t.metrics.impressions} impressions, {t.metrics.likes} likes, "
        f"{t.metrics.comments} comments"
        for t in analytics.platform_totals
    ]
    return tool_result(analytics, f"Totals {start} to {end}:\n" + "\n".join(lines))


def best_times_result(best: BestTimes, *, measure: str) -> ToolResult:
    if not best.slots:
        return tool_result(
            best, "Not enough published posts with analytics to suggest a time yet."
        )
    lines = [
        f"- {s.day} {s.hour_utc:02d}:00 UTC ({measure} {s.avg_engagement}, {s.post_count} posts)"
        for s in best.slots[:5]
    ]
    return tool_result(best, "Best times to post (UTC):\n" + "\n".join(lines))


def with_media_and_title(
    body: dict[str, Any], *, media_urls: list[str] | None, title: str | None
) -> dict[str, Any]:
    items = media_items_of(media_urls)
    return {
        **body,
        **({"mediaItems": items} if items else {}),
        **({"title": title} if title else {}),
    }


def analytics_window(from_date: str | None, to_date: str | None) -> tuple[str, str]:
    today = datetime.now(timezone.utc).date()
    start = from_date or (today - timedelta(days=30)).isoformat()
    return start, to_date or today.isoformat()
