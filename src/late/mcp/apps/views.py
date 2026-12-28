from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Any

from fastmcp.apps import AppConfig
from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult
from mcp.types import TextContent, ToolAnnotations

from late.mcp.middleware.well_formed_output import well_formed_value

if TYPE_CHECKING:
    from collections.abc import Callable

    from fastmcp import FastMCP

DISPLAY = (
    "UI display tool: opens the Zernio app on this screen in clients that support "
    "MCP Apps, with a text summary for those that do not. The user sees it and can "
    "act there; do not repeat its contents as text."
)

READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)

OPEN_APP_META = {"openai/ui": {"entrypoints": [{"type": "global"}]}}

INBOX_CONVERSATIONS = 15
INBOX_POSTS = 10
CONVERSATION_MESSAGES = 30
POST_COMMENTS = 25
FAILED_POSTS_ON_HOME = 3

_CONVERSATION_FIELDS = (
    "id",
    "platform",
    "accountId",
    "accountUsername",
    "participantName",
    "lastMessage",
    "updatedTime",
    "unreadCount",
    "isGroup",
)
_COMMENTED_POST_FIELDS = (
    "id",
    "platform",
    "accountId",
    "accountUsername",
    "content",
    "createdTime",
    "commentCount",
)
_MESSAGE_FIELDS = (
    "id",
    "message",
    "senderName",
    "direction",
    "createdAt",
    "platform",
    "isDeleted",
)
_COMMENT_FIELDS = (
    "id",
    "message",
    "createdTime",
    "likeCount",
    "replyCount",
    "platform",
    "canReply",
    "isHidden",
)
_COMMENTER_FIELDS = ("name", "username", "isOwner")
_POST_FIELDS = ("text", "permalink", "createdAt")


@dataclass(frozen=True)
class ToolText:
    title: str
    description: str


@dataclass(frozen=True)
class ToolNames:
    list_conversations: str
    list_commented_posts: str


def shared_tool_texts(names: ToolNames) -> dict[str, ToolText]:
    return {
        "zernio_open_app": ToolText(
            "Open Zernio",
            "Open the Zernio app: the workspace at a glance (connected accounts, the ones "
            "that need attention, failed posts), with tabs for posts, analytics, accounts "
            "and ads. Use it when the user wants to see their Zernio workspace.",
        ),
        "show_failed_posts": ToolText(
            "Show failed posts",
            "Show the posts that failed to publish, each platform's error, and a Retry button "
            "per post. Use it when the user wants to see what failed or fix it.\n\n"
            "Args:\n"
            "    limit: Maximum number of posts to show. Default: 20.",
        ),
        "show_analytics": ToolText(
            "Show analytics",
            "Show daily post analytics: totals for impressions, engagement, views and posts, "
            "a per-day chart of the one picked, and the breakdown per platform. Use it when "
            "the user wants to see how their posts perform. Defaults to the last 180 days.\n\n"
            "Args:\n"
            "    platform: Only this platform, e.g. 'instagram'.\n"
            "    profile_id: Only this profile.\n"
            "    account_id: Only this account.\n"
            "    from_date: Inclusive start date (ISO 8601).\n"
            "    to_date: Inclusive end date (ISO 8601).",
        ),
        "show_account_health": ToolText(
            "Show account health",
            "Show connected social accounts by health state, the ones that need attention "
            "and why, with Reconnect where it fixes them. Use it when the user asks whether "
            "their accounts work or why posting fails for one.\n\n"
            "Args:\n"
            "    profile_id: Only this profile.\n"
            "    platform: Only this platform.",
        ),
        "show_ads_alerts": ToolText(
            "Show ads that need attention",
            "Show what needs attention across the user's ads, most severe first: rejected ads, "
            "delivery issues, payment problems, campaigns spending without results, capped "
            "budgets, lost connections and failing syncs, each with its fix. Use it when the "
            "user asks how their ads are doing or what is wrong with them.\n\n"
            "Args:\n"
            "    account_id: Only alerts of this ads connection.\n"
            "    profile_id: Only alerts of the ads connections on this profile.",
        ),
        "show_inbox": ToolText(
            "Show the inbox",
            "Show the latest conversations (DMs on Instagram, Facebook, WhatsApp, Telegram, X "
            "and more) and the latest posts with comments, each opening its thread with a "
            "reply box. Use it when the user wants to see or answer messages or comments.\n\n"
            "Args:\n"
            "    profile_id: Only this profile.\n"
            "    platform: Only this platform, e.g. 'instagram'.\n"
            "    account_id: Only this account.",
        ),
        "show_conversation": ToolText(
            "Show a conversation",
            "Show one inbox conversation as a thread, newest at the bottom, with a reply box. "
            "Use it when the user wants to read or answer a DM. Find the ids with show_inbox "
            f"or {names.list_conversations}.\n\n"
            "Args:\n"
            "    conversation_id: The conversation (required)\n"
            "    account_id: The account it belongs to (required)",
        ),
        "show_post_comments": ToolText(
            "Show a post's comments",
            "Show the comments on one published post, with a reply box per comment. Use it "
            "when the user wants to read or answer comments. Find the ids with show_inbox or "
            f"{names.list_commented_posts}.\n\n"
            "Args:\n"
            "    post_id: The post (required)\n"
            "    account_id: The account that published it (required)",
        ),
        "ui_send_message": ToolText(
            "Send a message",
            "Send a text reply in an inbox conversation. Called by the Zernio app's reply box.",
        ),
        "ui_reconnect_account": ToolText(
            "Reconnect an account",
            "The sign-in link that reconnects one connected account in place, keeping its "
            "account ID and history. Called by the Zernio app's Reconnect buttons.",
        ),
        "ui_dismiss_ads_alert": ToolText(
            "Dismiss an ads alert",
            "Hide an ads alert for 30 days. Called by the Zernio app.",
        ),
    }


def tool_registrars(
    mcp: FastMCP, app_uri: str
) -> tuple[Callable[..., Any], Callable[..., Any]]:
    def show(text: ToolText, *, name: str, meta: dict[str, Any] | None = None) -> Any:
        return mcp.tool(
            name=name,
            title=text.title,
            description=f"{text.description}\n\n{DISPLAY}",
            annotations=READ.model_copy(update={"title": text.title}),
            app=AppConfig(resource_uri=app_uri),
            meta=meta,
        )

    def app_only(text: ToolText, *, name: str) -> Any:
        return mcp.tool(
            name=name,
            description=text.description,
            annotations=ToolAnnotations(
                title=text.title,
                readOnlyHint=False,
                destructiveHint=True,
                openWorldHint=True,
            ),
            app=AppConfig(visibility=["app"]),
        )

    return show, app_only


def screen(view: str, data: Any, *, text: str, args: dict[str, Any]) -> ToolResult:
    return ToolResult(
        content=text,
        structured_content=well_formed_value(
            {"view": view, "data": data, "args": args}
        ),
    )


def noted(result: ToolResult, notes: list[str]) -> ToolResult:
    if not notes:
        return result
    text = "".join(
        block.text for block in result.content if isinstance(block, TextContent)
    )
    return ToolResult(
        content="\n".join([text, *notes]),
        structured_content=result.structured_content,
    )


def health_text(data: dict[str, Any]) -> str:
    summary = data.get("summary") or {}
    unhealthy = [a for a in data.get("accounts") or [] if a.get("status") != "healthy"]
    lines = [
        f"{summary.get('total', 0)} account(s): {summary.get('healthy', 0)} healthy, "
        f"{summary.get('warning', 0)} warning, {summary.get('error', 0)} error, "
        f"{summary.get('needsReconnect', 0)} need reconnecting."
    ]
    for a in unhealthy[:25]:
        reason = (a.get("issues") or [a.get("disconnectReason")])[0]
        lines.append(
            f"- {a.get('platform')} @{a.get('username') or a.get('accountId')}: {a.get('status')}"
            + (f" ({reason})" if reason else "")
        )
    return "\n".join(lines)


def home_screen(
    health: dict[str, Any], *, failed: list[dict[str, Any]], failed_total: int
) -> ToolResult:
    return screen(
        "home",
        {"health": health, "failedPosts": failed, "failedTotal": failed_total},
        text=health_text(health) + f"\n{failed_total} failed post(s).",
        args={},
    )


def failed_posts_screen(
    posts: list[dict[str, Any]], *, total: int, limit: int
) -> ToolResult:
    lines = [f"{total} failed post(s)."] + [
        f"- {p['id']} ({', '.join(p['platforms'])}): "
        + (
            "; ".join(f"{e['platform']}: {e['message']}" for e in p["errors"])
            or "Unknown error"
        )
        for p in posts
    ]
    return screen(
        "posts",
        {"posts": posts, "total": total},
        text="\n".join(lines),
        args={"limit": limit},
    )


def analytics_screen(data: dict[str, Any], args: dict[str, Any]) -> ToolResult:
    totals = data.get("totals") or {}
    days = data.get("dailyData") or []
    text = (
        f"{len(days)} day(s) with posts. Totals: {totals.get('postCount', 0)} posts, "
        f"{totals.get('impressions', 0)} impressions, {totals.get('engagement', 0)} "
        f"engagements, {totals.get('views', 0)} views."
    )
    return screen("analytics", data, text=text, args=args)


def account_health_screen(data: dict[str, Any], args: dict[str, Any]) -> ToolResult:
    return screen("accounts", data, text=health_text(data), args=args)


def ads_lines(alerts: list[dict[str, Any]]) -> list[str]:
    return [f"{len(alerts)} ads alert(s)."] + [
        f"- [{a.get('severity')}] {a.get('title')}: {a.get('message')} (id: {a.get('id')})"
        for a in alerts[:25]
    ]


def inbox_screen(
    conversations: list[dict[str, Any]],
    *,
    posts: list[dict[str, Any]],
    args: dict[str, Any],
) -> ToolResult:
    data = {
        "conversations": [
            {k: c.get(k) for k in _CONVERSATION_FIELDS} for c in conversations
        ],
        "posts": [{k: p.get(k) for k in _COMMENTED_POST_FIELDS} for p in posts],
    }
    unread = sum(c.get("unreadCount") or 0 for c in data["conversations"])
    lines = [
        f"{len(data['conversations'])} conversation(s), {unread} unread message(s)."
    ]
    lines += [
        f"- {c['platform']} {c.get('participantName') or '?'}: {(c.get('lastMessage') or '')[:80]}"
        f" (conversation_id {c['id']}, account_id {c['accountId']})"
        for c in data["conversations"][:10]
    ]
    lines.append(f"{len(data['posts'])} post(s) with comments.")
    lines += [
        f"- {p['platform']} post {p['id']}: {p.get('commentCount') or 0} comment(s)"
        f" (account_id {p['accountId']})"
        for p in data["posts"][:10]
    ]
    return screen("inbox", data, text="\n".join(lines), args=args)


def conversation_screen(
    *, conversation_id: str, account_id: str, newest_first: list[dict[str, Any]]
) -> ToolResult:
    messages = [
        {
            **{k: m.get(k) for k in _MESSAGE_FIELDS},
            "attachments": len(m.get("attachments") or []),
        }
        for m in reversed(newest_first)
    ]
    lines = [f"{len(messages)} message(s), oldest first."] + [
        f"- [{m.get('direction')}] {m.get('senderName') or '?'}: {(m.get('message') or '')[:120]}"
        for m in messages[-15:]
    ]
    return screen(
        "conversation",
        {
            "conversationId": conversation_id,
            "accountId": account_id,
            "messages": messages,
        },
        text="\n".join(lines),
        args={"conversation_id": conversation_id, "account_id": account_id},
    )


def comments_screen(
    *, post_id: str, account_id: str, post: dict[str, Any], rows: list[dict[str, Any]]
) -> ToolResult:
    comments = [
        {
            **{k: c.get(k) for k in _COMMENT_FIELDS},
            "from": {k: (c.get("from") or {}).get(k) for k in _COMMENTER_FIELDS},
        }
        for c in rows
    ]
    lines = [f"{len(comments)} comment(s)."] + [
        f"- {(c['from'].get('name') or c['from'].get('username') or '?')}: {(c.get('message') or '')[:120]}"
        f" (comment_id {c['id']})"
        for c in comments[:15]
    ]
    return screen(
        "comments",
        {
            "postId": post_id,
            "accountId": account_id,
            "post": {k: post.get(k) for k in _POST_FIELDS},
            "comments": comments,
        },
        text="\n".join(lines),
        args={"post_id": post_id, "account_id": account_id},
    )


@dataclass(frozen=True)
class PreviewRequest:
    content: str
    platforms: str
    account_ids: str = ""
    profile_id: str = ""
    media_urls: str = ""

    def pairs(self) -> list[tuple[str, str]]:
        platforms = [p.strip().lower() for p in self.platforms.split(",") if p.strip()]
        if not platforms:
            raise ToolError("No platforms specified.")
        ids = (
            [i.strip() for i in self.account_ids.split(",")] if self.account_ids else []
        )
        ids += [""] * max(0, len(platforms) - len(ids))
        return list(zip(platforms, ids[: len(platforms)], strict=True))

    def media_urls_list(self) -> list[str]:
        return [u.strip() for u in self.media_urls.split(",") if u.strip()]


def resolved_targets(targets: list[dict[str, str]]) -> list[dict[str, str]]:
    return [
        {"platform": t["platform"], "accountId": t["accountId"]}
        for t in targets
        if "accountId" in t
    ]


def preview_screen(
    request: PreviewRequest,
    *,
    targets: list[dict[str, str]],
    media: list[dict[str, str]],
    validation: dict[str, Any] | None,
    publish_hint: Callable[[list[dict[str, str]]], str],
) -> ToolResult:
    content = request.content
    lines = [
        "Preview only, nothing was published.",
        "Targets: "
        + ", ".join(
            f"{t['platform']} (@{t['handle']})" if t.get("handle") else t["platform"]
            for t in targets
        ),
        f"Length: {len(content)} characters"
        + (f", {len(media)} media file(s)" if media else ""),
    ]
    lines += [
        f"Account ({t['platform']}): {t['error']}" for t in targets if "error" in t
    ]
    for issue in (validation or {}).get("errors") or []:
        lines.append(f"Error ({issue.get('platform') or 'all'}): {issue.get('error')}")
    for issue in (validation or {}).get("warnings") or []:
        lines.append(
            f"Warning ({issue.get('platform') or 'all'}): {issue.get('warning')}"
        )
    if len(resolved_targets(targets)) == len(targets):
        lines.append(publish_hint(targets))

    return screen(
        "preview",
        {
            "content": content,
            "media": media,
            "targets": targets,
            "validation": validation,
            "request": {
                **asdict(request),
                "platforms": ",".join(t["platform"] for t in targets),
                "account_ids": ",".join(t.get("accountId", "") for t in targets),
            },
        },
        text="\n".join(lines),
        args=asdict(request),
    )
