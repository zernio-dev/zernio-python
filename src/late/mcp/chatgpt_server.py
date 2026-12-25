"""ChatGPT plugin surface of the Zernio MCP server.

A second FastMCP instance served at /chatgpt next to the full server at /mcp.
OpenAI reviews every tool it can see (hints, justification, response contents),
so this surface is a small, hand-shaped set of publishing and analytics tools
that call the REST API directly and return only the fields a user asked for.
Everything else (inbox, ads, queue, media upload) is added tool by tool after
the listing is approved: OpenAI's continuous review picks up new tools without
a resubmission.
"""

from __future__ import annotations

import os
import time
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from typing import Annotated, Any, Literal

import httpx
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_access_token
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from fastmcp.tools import ToolResult
from mcp.types import CallToolRequestParams
from pydantic import BeforeValidator, Field

from late.client.base import _retry_after_seconds
from late.mcp.auth import build_auth_provider, forget_rejected_token
from late.mcp.chatgpt_shapes import (
    AD_PLATFORMS,
    DAY_NAMES,
    POSTS_PAGE_SIZE_MAX,
    AccountAnalytics,
    BestTimes,
    BestTimeSlot,
    CancelResult,
    DailyMetrics,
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
    media_items_of,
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
from late.mcp.chatgpt_tools import (
    CHATGPT_GENERATED_TOOLS,
    oauth_scopes_of,
    register_chatgpt_generated_tools,
)
from late.mcp.generated_tools import TOOL_OAUTH_SCOPES
from late.mcp.hubspot import RefuseHubSpotMiddleware
from late.mcp.middleware import (
    ArgumentNamesMiddleware,
    MissingScopeMiddleware,
    PaymentRequiredGuidanceMiddleware,
    RateLimitGuidanceMiddleware,
    WellFormedOutputMiddleware,
    WellFormedOutputTransform,
)
from late.mcp.middleware.rate_limit import wait_hint
from late.mcp.server import _get_client
from late.mcp.user_agent import mcp_user_agent

API_BASE = (
    os.getenv("ZERNIO_BASE_URL")
    or os.getenv("LATE_BASE_URL")
    or "https://zernio.com/api"
).rstrip("/")
# ChatGPT hangs up on a tool call after 60 s, so an answer has to leave before that.
_CALL_BUDGET = 55.0
_FIND_CREATED_BUDGET = 5.0
_CONNECT_TIMEOUT = 5.0
_MIN_TIMEOUT = 1.0
_call_deadline: ContextVar[float | None] = ContextVar(
    "chatgpt_call_deadline", default=None
)
_FIND_CREATED_WITHIN = timedelta(seconds=70)
_NEVER_SENT_ERRORS = (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout)
_NOT_SENT = "Zernio could not be reached, so nothing was sent. Try again in a moment."
_READ_AGAIN = "Zernio did not answer in time. Try again in a moment."
_CHECK_FIRST = (
    "The change was sent to Zernio but its answer did not arrive, so it may have been "
    "applied. Read the post with get_post before sending it again."
)
_STILL_PUBLISHING = (
    "The post is still being published, which is normal for videos. Do not publish it "
    "again, that can post it twice. Read its result in a minute with get_post and this "
    "post id."
)
_RETRY_STILL_RUNNING = (
    "The retry was sent and is probably still being published, which is normal for "
    "videos. Do not retry it again, that can post it twice. Read its result in a minute "
    "with get_post."
)
_CREATED_NOT_FOUND = (
    "The post was sent to Zernio but its answer did not arrive, so it may have been saved "
    "or published. Do not send it again before checking: call list_posts with one of its "
    "account ids and status published, then scheduled, then failed. A post that is still "
    "being published is in none of them yet, so check again after a few minutes."
)


class LostAnswerError(ToolError):
    """The request was sent but its answer never arrived, so it may have been applied."""


_ACCOUNTS_PAGE_SIZE = 100
_ACCOUNT_LOOKUP_LIMIT = 25
_USERNAMES_PAGE_SIZE = 500
# The hand-shaped tools need the first four; the generated ones add theirs.
# ChatGPT asks the user to grant every scope the discovery document advertises,
# so a scope no listed tool needs must not be here.
CHATGPT_SCOPES = list(
    dict.fromkeys(
        ["posts:read", "posts:write", "accounts:read", "analytics:read"]
        + oauth_scopes_of(CHATGPT_GENERATED_TOOLS)
    )
)


def _bearer() -> str:
    try:
        token = get_access_token()
    except Exception:
        token = None
    if token is not None and token.token:
        return token.token
    env = os.getenv("ZERNIO_API_KEY") or os.getenv("LATE_API_KEY")
    if env:
        return env
    raise ToolError("Sign in to Zernio to use this tool.")


def _json_object(response: httpx.Response) -> dict[str, Any]:
    try:
        body = response.json()
    except ValueError:
        return {}
    return body if isinstance(body, dict) else {}


def _error_message(response: httpx.Response) -> str:
    body = _json_object(response)
    error = body.get("error") if isinstance(body, dict) else None
    if isinstance(error, dict):
        message = error.get("message") or error.get("code")
    else:
        message = error or (body.get("message") if isinstance(body, dict) else None)
    if not message:
        message = f"Zernio API returned HTTP {response.status_code}"
    return str(message)[:500]


class CallDeadlineMiddleware(Middleware):
    """One time budget for a whole tool call, whatever number of requests it makes."""

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        token = _call_deadline.set(time.monotonic() + _CALL_BUDGET)
        try:
            return await call_next(context)
        finally:
            _call_deadline.reset(token)


def _request_timeout(keep_free: float) -> httpx.Timeout:
    deadline = _call_deadline.get()
    remaining = _CALL_BUDGET if deadline is None else deadline - time.monotonic()
    seconds = max(_MIN_TIMEOUT, remaining - keep_free)
    return httpx.Timeout(seconds, connect=min(seconds, _CONNECT_TIMEOUT))


def _no_answer(
    exc: httpx.TransportError, method: str, if_lost: str | None
) -> ToolError:
    if isinstance(exc, _NEVER_SENT_ERRORS):
        return ToolError(_NOT_SENT)
    if method == "GET":
        return ToolError(_READ_AGAIN)
    return LostAnswerError(if_lost or _CHECK_FIRST)


async def _api_with_status(
    method: str,
    path: str,
    *,
    params: dict[str, Any] | None = None,
    json: Any = None,
    if_lost: str | None = None,
    keep_free: float = 0.0,
) -> tuple[int, Any]:
    bearer = _bearer()
    headers = {
        "Authorization": f"Bearer {bearer}",
        "Accept": "application/json",
        "User-Agent": mcp_user_agent(),
    }
    async with httpx.AsyncClient(
        base_url=API_BASE, timeout=_request_timeout(keep_free)
    ) as client:
        try:
            response = await client.request(
                method, path, params=params, json=json, headers=headers
            )
        except httpx.TransportError as exc:
            raise _no_answer(exc, method, if_lost) from exc
    if response.status_code == 401:
        forget_rejected_token(bearer)
    if response.status_code == 429:
        body = _json_object(response)
        details = body.get("details")
        hint = wait_hint(
            _retry_after_seconds(response.headers.get("Retry-After")),
            platform=body.get("platform"),
            resets_at=details.get("resetsAt") if isinstance(details, dict) else None,
        )
        raise ToolError(f"{_error_message(response).rstrip('.')}. {hint}")
    if response.status_code >= 400:
        raise ToolError(_error_message(response))
    return response.status_code, (response.json() if response.content else {})


async def _api(
    method: str,
    path: str,
    *,
    params: dict[str, Any] | None = None,
    json: Any = None,
    if_lost: str | None = None,
    keep_free: float = 0.0,
) -> Any:
    _, data = await _api_with_status(
        method, path, params=params, json=json, if_lost=if_lost, keep_free=keep_free
    )
    return data


def _meta(*scopes: str, **extra: Any) -> dict[str, Any]:
    return {"securitySchemes": [{"type": "oauth2", "scopes": list(scopes)}], **extra}


def _is_posting_account(account: dict[str, Any]) -> bool:
    platform = str(account.get("platform") or "")
    return (
        bool(platform)
        and platform not in AD_PLATFORMS
        and account.get("enabled") is not False
    )


def _account_status(
    account: dict[str, Any],
) -> Literal["connected", "needs_reconnection", "disconnected"]:
    if account.get("needsReconnection"):
        return "needs_reconnection"
    return "connected" if account.get("isActive", True) else "disconnected"


def _shape_account(account: dict[str, Any]) -> SocialAccount:
    return SocialAccount(
        id=str(account["_id"]),
        platform=str(account.get("platform")),
        username=account.get("username") or None,
        display_name=account.get("displayName") or None,
        status=_account_status(account),
        profile_url=account.get("profileUrl") or None,
    )


async def _posting_accounts_page(
    *,
    platform: str | None = None,
    cursor: str | None = None,
    limit: int = _ACCOUNTS_PAGE_SIZE,
) -> tuple[list[dict[str, Any]], str | None]:
    params = {"limit": limit, "platform": platform, "cursor": cursor}
    data = await _api(
        "GET",
        "/v1/accounts",
        params={key: value for key, value in params.items() if value is not None},
    )
    accounts = [a for a in data.get("accounts", []) if _is_posting_account(a)]
    return accounts, (data.get("pagination") or {}).get("nextCursor")


async def _find_posting_account(account_id: str) -> dict[str, Any] | None:
    data = await _api(
        "GET",
        "/v1/accounts",
        params={"search": account_id, "limit": _ACCOUNT_LOOKUP_LIMIT},
    )
    return next(
        (
            a
            for a in data.get("accounts", [])
            if str(a["_id"]) == account_id and _is_posting_account(a)
        ),
        None,
    )


async def _resolve_targets(account_ids: list[str]) -> list[dict[str, str]]:
    """Map the user's chosen account ids to API platform targets, rejecting unknown ids."""
    if not account_ids:
        raise ToolError(
            "account_ids is required. Call list_social_accounts and pass the ids the user chose."
        )
    by_id = {}
    for account_id in dict.fromkeys(account_ids):
        account = await _find_posting_account(account_id)
        if account:
            by_id[account_id] = account
    unknown = [i for i in account_ids if i not in by_id]
    if unknown:
        raise ToolError(
            f"Unknown account id(s): {', '.join(unknown)}. Call list_social_accounts for the current ids."
        )
    return [
        {"platform": str(by_id[i]["platform"]), "accountId": i} for i in account_ids
    ]


def _shape_post(post: dict[str, Any], usernames: dict[str, str]) -> Post:
    targets = []
    published_at: str | None = None
    for target in post.get("platforms") or []:
        # accountId comes back populated (a full account document) on some
        # reads and as a plain id on others.
        raw_account = target.get("accountId")
        account_id = (
            str(raw_account.get("_id"))
            if isinstance(raw_account, dict)
            else (str(raw_account) if raw_account else None)
        )
        username = usernames.get(account_id or "") or (
            raw_account.get("username") if isinstance(raw_account, dict) else None
        )
        targets.append(
            PostTarget(
                platform=str(target.get("platform")),
                account_id=account_id,
                username=username or None,
                status=target.get("status") or None,
                post_url=target.get("platformPostUrl") or None,
                error=target.get("errorMessage") or None,
            )
        )
        if target.get("publishedAt") and (
            published_at is None or target["publishedAt"] > published_at
        ):
            published_at = target["publishedAt"]
    return Post(
        id=str(post["_id"]),
        status=str(post.get("status") or "unknown"),
        content=post.get("content") or None,
        title=post.get("title") or None,
        scheduled_for=post.get("scheduledFor") or None,
        timezone=post.get("timezone") or None,
        published_at=published_at,
        media_urls=[m["url"] for m in post.get("mediaItems") or [] if m.get("url")],
        targets=targets,
    )


async def _usernames(posts: list[dict[str, Any]]) -> dict[str, str]:
    has_unpopulated_target = any(
        isinstance(target.get("accountId"), str)
        for post in posts
        for target in post.get("platforms") or []
    )
    if not has_unpopulated_target:
        return {}
    try:
        accounts, _ = await _posting_accounts_page(limit=_USERNAMES_PAGE_SIZE)
    except (ToolError, httpx.HTTPError):
        return {}
    return {
        str(a["_id"]): a.get("username") or a.get("displayName") or "" for a in accounts
    }


# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------

INSTRUCTIONS = (
    "Zernio schedules and publishes posts to the user's own connected social media accounts and "
    "reports how those posts perform. Every tool acts only inside the signed-in user's Zernio "
    "workspace. Before creating a post, call list_social_accounts and pass the exact account_ids "
    "the user chose; if it is unclear which account they mean, ask. publish_post_now makes content "
    "public right away, so confirm the final text with the user before calling it. Times are ISO "
    "8601; when a time has no UTC offset, pass the user's IANA timezone. When the user asks whether "
    "a text or media can go out on a platform, or whether it fits, call validate_post and report "
    "its result rather than answering from general knowledge: platform rules (required media, "
    "titles, character limits) are enforced by Zernio, not guessed."
)

chatgpt_mcp = FastMCP(
    "Zernio",
    instructions=INSTRUCTIONS,
    version="1.0.0",
    website_url="https://zernio.com",
    auth=build_auth_provider(scopes=CHATGPT_SCOPES),
)
chatgpt_mcp.add_middleware(CallDeadlineMiddleware())
chatgpt_mcp.add_middleware(RefuseHubSpotMiddleware())
chatgpt_mcp.add_middleware(WellFormedOutputMiddleware())
chatgpt_mcp.add_middleware(RateLimitGuidanceMiddleware())
chatgpt_mcp.add_middleware(PaymentRequiredGuidanceMiddleware())
chatgpt_mcp.add_middleware(
    MissingScopeMiddleware(scopes_by_tool=TOOL_OAUTH_SCOPES, offered_scopes=CHATGPT_SCOPES)
)
chatgpt_mcp.add_middleware(ArgumentNamesMiddleware())
chatgpt_mcp.add_transform(WellFormedOutputTransform())


@chatgpt_mcp.tool(
    name="get_profile",
    **listing("get_profile"),
    meta=_meta("accounts:read", **{"openai/profile": True}),
    output_schema=Profile.model_json_schema(),
)
async def get_profile() -> ToolResult:
    return profile_result(await _api("GET", "/v1/auth/verify"))


@chatgpt_mcp.tool(
    name="list_social_accounts",
    **listing("list_social_accounts"),
    meta=_meta("accounts:read"),
    output_schema=SocialAccountList.model_json_schema(),
)
async def list_social_accounts(
    platform: str | None = Field(
        default=None, description="Only return accounts on this platform"
    ),
    cursor: str | None = Field(
        default=None,
        description="next_cursor of the previous page. Keep the same platform.",
    ),
) -> ToolResult:
    rows, next_cursor = await _posting_accounts_page(
        platform=platform.lower() if platform else None, cursor=cursor
    )
    accounts = [_shape_account(a) for a in rows]
    return accounts_result(SocialAccountList(accounts=accounts, next_cursor=next_cursor))


@chatgpt_mcp.tool(
    name="list_posts",
    **listing("list_posts"),
    meta=_meta("posts:read"),
    output_schema=PostList.model_json_schema(),
)
async def list_posts(
    status: PostStatus | None = Field(
        default=None, description="Only posts in this status"
    ),
    account_id: str | None = Field(
        default=None, description="Only posts targeting this social account"
    ),
    limit: Annotated[int, BeforeValidator(cap_posts_limit)] = Field(
        default=20, ge=1, le=POSTS_PAGE_SIZE_MAX, description="Maximum posts to return"
    ),
) -> ToolResult:
    params: dict[str, Any] = {"limit": limit, "page": 1, "sortBy": "scheduled-desc"}
    if status:
        params["status"] = status
    if account_id:
        params["accountId"] = account_id
    data = await _api("GET", "/v1/posts", params=params)
    usernames = await _usernames(data.get("posts", []))
    posts = [_shape_post(p, usernames) for p in data.get("posts", [])]
    total = int((data.get("pagination") or {}).get("total") or len(posts))
    return posts_result(PostList(posts=posts, total=total), status=status, limit=limit)


@chatgpt_mcp.tool(
    name="get_post",
    **listing("get_post"),
    meta=_meta("posts:read"),
    output_schema=PostResult.model_json_schema(),
)
async def get_post(post_id: str = Field(description="Zernio post id")) -> ToolResult:
    data = await _api("GET", f"/v1/posts/{post_id}")
    return post_result(_shape_post(data["post"], await _usernames([data["post"]])), "Found")


@chatgpt_mcp.tool(
    name="validate_post",
    **listing("validate_post"),
    meta=_meta("posts:read", "accounts:read"),
    output_schema=ValidationResult.model_json_schema(),
)
async def validate_post(
    content: str = Field(description="Post text to check"),
    account_ids: list[str] = Field(
        description="Target social account ids from list_social_accounts"
    ),
    media_urls: list[str] | None = Field(
        default=None, description="Public image, video or PDF URLs to attach"
    ),
) -> ToolResult:
    body: dict[str, Any] = {
        "content": content,
        "platforms": await _resolve_targets(account_ids),
    }
    items = media_items_of(media_urls)
    if items:
        body["mediaItems"] = items
    data = await _api("POST", "/v1/tools/validate/post", json=body, if_lost=_READ_AGAIN)
    issues = [
        ValidationIssue(
            platform=e.get("platform"),
            severity="error",
            message=str(e.get("error") or e),
        )
        for e in data.get("errors") or []
    ] + [
        ValidationIssue(
            platform=w.get("platform"),
            severity="warning",
            message=str(w.get("warning") or w),
        )
        for w in data.get("warnings") or []
    ]
    return validation_result(ValidationResult(valid=bool(data.get("valid")), issues=issues))


@chatgpt_mcp.tool(
    name="schedule_post",
    **listing("schedule_post"),
    meta=_meta("posts:write", "accounts:read"),
    output_schema=PostResult.model_json_schema(),
)
async def schedule_post(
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
    # Validate the time before resolving accounts so an ambiguous or missing
    # timezone is rejected before making any API request.
    schedule = schedule_fields(scheduled_for, timezone)
    body: dict[str, Any] = {
        "content": content,
        "platforms": await _resolve_targets(account_ids),
        **schedule,
    }
    return await _create(body, media_urls=media_urls, title=title)


@chatgpt_mcp.tool(
    name="publish_post_now",
    **listing("publish_post_now"),
    meta=_meta("posts:write", "accounts:read"),
    output_schema=PostResult.model_json_schema(),
)
async def publish_post_now(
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
    body: dict[str, Any] = {
        "content": content,
        "platforms": await _resolve_targets(account_ids),
        "publishNow": True,
    }
    return await _create(body, media_urls=media_urls, title=title)


async def _create(
    body: dict[str, Any], *, media_urls: list[str] | None, title: str | None
) -> ToolResult:
    try:
        data = await _api(
            "POST",
            "/v1/posts",
            json=with_media_and_title(body, media_urls=media_urls, title=title),
            if_lost=_CREATED_NOT_FOUND,
            keep_free=_FIND_CREATED_BUDGET,
        )
    except LostAnswerError:
        created = await _find_just_created(body)
        if created is None:
            raise
        post = _shape_post(created, {})
        note = _STILL_PUBLISHING if post.status == "publishing" else None
        return post_result(post, created_post_verb(post.status), note=note)
    post = _shape_post(data["post"], await _usernames([data["post"]]))
    return post_result(post, created_post_verb(post.status))


async def _find_just_created(body: dict[str, Any]) -> dict[str, Any] | None:
    params = {
        "accountId": body["platforms"][0]["accountId"],
        "sortBy": "created-desc",
        "page": 1,
        "limit": 10,
    }
    try:
        data = await _api("GET", "/v1/posts", params=params)
    except ToolError:
        return None
    since = datetime.now(timezone.utc) - _FIND_CREATED_WITHIN
    return next(
        (
            post
            for post in data.get("posts", [])
            if (post.get("content") or "").strip() == body["content"].strip()
            and _created_after(post, since)
        ),
        None,
    )


def _created_after(post: dict[str, Any], since: datetime) -> bool:
    try:
        created = datetime.fromisoformat(
            str(post.get("createdAt")).replace("Z", "+00:00")
        )
        return created >= since
    except (TypeError, ValueError):
        return False


async def _unpublished_post(post_id: str, action: str) -> dict[str, Any]:
    data = await _api("GET", f"/v1/posts/{post_id}")
    post = data["post"]
    unpublished_or_refuse(post_id, post.get("status"), action)
    return post


@chatgpt_mcp.tool(
    name="update_scheduled_post",
    **listing("update_scheduled_post"),
    meta=_meta("posts:write"),
    output_schema=PostResult.model_json_schema(),
)
async def update_scheduled_post(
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
        default=None, description="Replacement media URLs; an empty list removes media"
    ),
    title: str | None = Field(
        default=None, description="New title for YouTube or Pinterest"
    ),
) -> ToolResult:
    await _unpublished_post(post_id, "edited")
    body = update_body(
        content=content,
        scheduled_for=scheduled_for,
        tz=timezone,
        media_urls=media_urls,
        title=title,
    )
    data = await _api("PUT", f"/v1/posts/{post_id}", json=body)
    return post_result(_shape_post(data["post"], await _usernames([data["post"]])), "Updated")


@chatgpt_mcp.tool(
    name="cancel_scheduled_post",
    **listing("cancel_scheduled_post"),
    meta=_meta("posts:write"),
    output_schema=CancelResult.model_json_schema(),
)
async def cancel_scheduled_post(
    post_id: str = Field(description="Zernio post id"),
) -> ToolResult:
    post = await _unpublished_post(post_id, "deleted")
    await _api("DELETE", f"/v1/posts/{post_id}")
    return cancel_result(post_id, post.get("status"))


@chatgpt_mcp.tool(
    name="retry_failed_post",
    **listing("retry_failed_post"),
    meta=_meta("posts:write"),
    output_schema=PostResult.model_json_schema(),
)
async def retry_failed_post(
    post_id: str = Field(description="Zernio post id of a failed post"),
) -> ToolResult:
    status_code, data = await _api_with_status(
        "POST", f"/v1/posts/{post_id}/retry", if_lost=_RETRY_STILL_RUNNING
    )
    post = _shape_post(data["post"], await _usernames([data["post"]]))
    message = data.get("message")
    message_text = str(message).strip() if message else ""
    error = data.get("error")
    error_text = ""
    if isinstance(error, dict):
        raw_error = error.get("message") or error.get("code")
        error_text = str(raw_error).strip() if raw_error else ""
        if not error_text and error:
            error_text = str(error)
    elif error:
        error_text = str(error).strip()

    is_partial = status_code == 207 or bool(error_text)
    if is_partial:
        details: list[str] = []
        if message_text:
            details.append(message_text)
        if error_text:
            details.append(f"API error: {error_text}")
        if details:
            joined = " ".join(details)
            suffix = "" if joined.endswith((".", "!", "?")) else "."
            note: str | None = f"Retry returned a partial result: {joined}{suffix}"
        else:
            note = "Retry returned a partial result."
    elif message_text:
        suffix = "" if message_text.endswith((".", "!", "?")) else "."
        note = f"{message_text}{suffix}"
    else:
        note = None
    return post_result(post, "Retried", note=note)


@chatgpt_mcp.tool(
    name="get_post_analytics",
    **listing("get_post_analytics"),
    meta=_meta("analytics:read"),
    output_schema=PostAnalytics.model_json_schema(),
)
async def get_post_analytics(
    post_id: str = Field(description="Zernio post id of a published post"),
) -> ToolResult:
    data = await _api("GET", "/v1/analytics", params={"postId": post_id})
    platforms = [
        PlatformAnalytics(
            platform=str(p.get("platform")),
            username=p.get("accountUsername") or None,
            status=p.get("status") or None,
            post_url=p.get("platformPostUrl") or None,
            sync_status=p.get("syncStatus") or None,
            metrics=shape_metrics(p.get("analytics")) if p.get("analytics") else None,
        )
        for p in data.get("platformAnalytics") or []
    ]
    return post_analytics_result(
        PostAnalytics(
            post_id=str(data.get("latePostId") or data.get("postId") or post_id),
            content=data.get("content") or None,
            status=data.get("status") or None,
            published_at=data.get("publishedAt") or None,
            sync_status=data.get("syncStatus") or None,
            message=data.get("message") or None,
            metrics=shape_metrics(data.get("analytics")),
            platforms=platforms,
        )
    )


@chatgpt_mcp.tool(
    name="get_account_analytics",
    **listing("get_account_analytics"),
    meta=_meta("analytics:read"),
    output_schema=AccountAnalytics.model_json_schema(),
)
async def get_account_analytics(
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
    start, end = analytics_window(from_date, to_date)
    params: dict[str, Any] = {"fromDate": start, "toDate": end}
    if account_id:
        params["accountId"] = account_id
    if platform:
        params["platform"] = platform.lower()
    data = await _api("GET", "/v1/analytics/daily-metrics", params=params)
    days = [
        DailyMetrics(
            date=str(d.get("date")),
            post_count=int(d.get("postCount") or 0),
            metrics=shape_metrics(d.get("metrics")),
        )
        for d in data.get("dailyData") or []
    ]
    totals = [
        PlatformTotals(
            platform=str(p.get("platform")),
            post_count=int(p.get("postCount") or 0),
            metrics=shape_metrics(p),
        )
        for p in data.get("platformBreakdown") or []
    ]
    return account_analytics_result(
        AccountAnalytics(from_date=start, to_date=end, days=days, platform_totals=totals)
    )


@chatgpt_mcp.tool(
    name="get_best_time_to_post",
    **listing("get_best_time_to_post"),
    meta=_meta("analytics:read"),
    output_schema=BestTimes.model_json_schema(),
)
async def get_best_time_to_post(
    account_id: str | None = Field(
        default=None, description="Only this social account"
    ),
    platform: str | None = Field(
        default=None, description="Only this platform, for example instagram"
    ),
) -> ToolResult:
    params: dict[str, Any] = {}
    if account_id:
        params["accountId"] = account_id
    if platform:
        params["platform"] = platform.lower()
    data = await _api("GET", "/v1/analytics/best-time", params=params)
    raw_slots = sorted(
        data.get("slots") or [],
        key=lambda s: float(s.get("avg_engagement") or 0),
        reverse=True,
    )
    slots = [
        BestTimeSlot(
            day=DAY_NAMES[int(s.get("day_of_week") or 0) % 7],
            hour_utc=int(s.get("hour") or 0),
            avg_engagement=round(float(s.get("avg_engagement") or 0), 2),
            post_count=int(s.get("post_count") or 0),
        )
        for s in raw_slots[:10]
    ]
    best = BestTimes(
        slots=slots,
        based_on_posts=sum(int(s.get("post_count") or 0) for s in raw_slots),
    )
    return best_times_result(best, measure="avg engagement")

register_chatgpt_generated_tools(chatgpt_mcp, _get_client)
