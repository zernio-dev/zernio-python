"""The tools that open the Zernio app, one per screen, always listed.

A view binds to the tool the host called, and most tools are reached through
call_tool, so these are the app's listed entry points. Each returns a text
summary for the model and clients without MCP Apps, and structured_content
`{view, data, args}`: the screen to show, its data, and the arguments that
produced it, so the app can refresh the screen or switch to another by
calling these same tools.

The ui_* tools are app-only: the app's buttons call them, the model never
sees them.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult

from late.client.exceptions import LateError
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
    preview_screen,
    resolved_targets,
    screen,
    shared_tool_texts,
    tool_registrars,
)
from late.mcp.media_items import media_item

if TYPE_CHECKING:
    from fastmcp import FastMCP

_TEXTS = shared_tool_texts(
    ToolNames(
        list_conversations="messages_list_inbox_conversations",
        list_commented_posts="comments_list_inbox_comments",
    )
)

_PREVIEW = ToolText(
    "Preview a post",
    "Show the user how a post will go out on each platform before anything is "
    "published: the account each platform resolves to, the text, the media, and "
    "validation errors and warnings. Use it when the user wants to see or review a "
    "post first. Nothing is published; the app's Save as draft button (and, in hosts "
    "that ask the user to approve app tool calls, its Publish now button) calls "
    "posts_cross_post with these same arguments. In other hosts the app has no "
    "Publish now and tells the user to ask in the chat: confirm with them, then call "
    "posts_cross_post yourself. For a scheduled post, "
    "confirm in chat and call posts_create or posts_cross_post.\n\n"
    "Args:\n"
    "    content: The post text (required)\n"
    "    platforms: Comma-separated platforms, e.g. 'twitter,linkedin' (required). "
    "Repeat a platform to target several of its accounts.\n"
    "    account_ids: Comma-separated account IDs parallel to platforms. Empty "
    "positions resolve automatically.\n"
    "    profile_id: Scope automatic resolution to one profile.\n"
    "    media_urls: Comma-separated media URLs to attach.",
)


def _server() -> Any:
    # Imported at call time: server.py registers these tools while it is
    # still loading.
    from late.mcp import server

    return server


def _api(call: Any) -> Any:
    try:
        return call()
    except LateError as e:
        raise ToolError(f"Error: {e}") from e


def _failed_posts(limit: int) -> tuple[list[dict[str, Any]], int]:
    server = _server()
    client = server._get_client()
    response = _api(lambda: client.posts.list(status="failed", limit=limit))
    posts = [
        {
            "id": post.field_id,
            "title": post.title or "",
            "content": (post.content or "")[:280],
            "platforms": [t.platform for t in post.platforms or [] if t.platform],
            "errors": [
                {"platform": platform, "message": message}
                for platform, message in server._failed_targets(post)
            ],
            "updatedAt": post.updatedAt.isoformat() if post.updatedAt else None,
        }
        for post in response.posts or []
    ]
    total = getattr(getattr(response, "pagination", None), "total", None)
    return posts, total if total is not None else len(posts)


def _health(profile_id: str = "", platform: str = "") -> dict[str, Any]:
    client = _server()._get_client()
    return _api(
        lambda: client.accounts.get_all_accounts_health(
            profile_id=profile_id or None, platform=platform or None
        )
    )


def _publish_hint(targets: list[dict[str, str]]) -> str:
    return (
        "To publish it as previewed, call posts_cross_post with platforms="
        f"'{','.join(t['platform'] for t in targets)}' and account_ids="
        f"'{','.join(t['accountId'] for t in targets)}'."
    )


def register_tools(mcp: FastMCP, app_uri: str) -> None:
    show, app_only = tool_registrars(mcp, app_uri)

    @show(_TEXTS["zernio_open_app"], name="zernio_open_app", meta=OPEN_APP_META)
    def zernio_open_app() -> ToolResult:
        health = _health()
        failed, failed_total = _failed_posts(FAILED_POSTS_ON_HOME)
        return home_screen(health, failed=failed, failed_total=failed_total)

    @show(_PREVIEW, name="show_post_preview")
    def show_post_preview(
        content: str,
        platforms: str,
        account_ids: str = "",
        profile_id: str = "",
        media_urls: str = "",
    ) -> ToolResult:
        server = _server()
        client = server._get_client()
        request = PreviewRequest(
            content=content,
            platforms=platforms,
            account_ids=account_ids,
            profile_id=profile_id,
            media_urls=media_urls,
        )

        # Resolved the way posts_cross_post resolves them, so the preview names
        # the accounts a publish would reach and shows the same ambiguity errors.
        targets: list[dict[str, str]] = []
        for plat, acc_id in request.pairs():
            try:
                acc = server._resolve_account(client, plat, acc_id, profile_id)
            except ValueError as e:
                targets.append({"platform": plat, "error": str(e)})
                continue
            targets.append(
                {
                    "platform": server._platform_str(acc.platform),
                    "accountId": acc.field_id,
                    "handle": acc.username or acc.displayName or "",
                }
            )

        media = [media_item(u) for u in request.media_urls_list()]
        resolved = resolved_targets(targets)
        validation: dict[str, Any] | None = None
        if resolved:
            try:
                validation = client.validate.validate_post(
                    platforms=resolved, content=content, media_items=media or None
                )
            except LateError as e:
                validation = {"warnings": [{"warning": f"Validation unavailable: {e}"}]}

        return preview_screen(
            request,
            targets=targets,
            media=media,
            validation=validation,
            publish_hint=_publish_hint,
        )

    @show(_TEXTS["show_failed_posts"], name="show_failed_posts")
    def show_failed_posts(limit: int = 20) -> ToolResult:
        posts, total = _failed_posts(limit)
        return failed_posts_screen(posts, total=total, limit=limit)

    @show(_TEXTS["show_analytics"], name="show_analytics")
    def show_analytics(
        platform: str = "",
        profile_id: str = "",
        account_id: str = "",
        from_date: str = "",
        to_date: str = "",
    ) -> ToolResult:
        client = _server()._get_client()
        data = _api(
            lambda: client.analytics.get_daily_metrics(
                platform=platform or None,
                profile_id=profile_id or None,
                account_id=account_id or None,
                from_date=from_date or None,
                to_date=to_date or None,
            )
        )
        args = {
            "platform": platform,
            "profile_id": profile_id,
            "account_id": account_id,
            "from_date": from_date,
            "to_date": to_date,
        }
        return analytics_screen(data, args)

    @show(_TEXTS["show_account_health"], name="show_account_health")
    def show_account_health(profile_id: str = "", platform: str = "") -> ToolResult:
        return account_health_screen(
            _health(profile_id, platform), {"profile_id": profile_id, "platform": platform}
        )

    @show(_TEXTS["show_ads_alerts"], name="show_ads_alerts")
    def show_ads_alerts(account_id: str = "", profile_id: str = "") -> ToolResult:
        client = _server()._get_client()
        data = _api(
            lambda: client.ad_campaigns.list_ads_alerts(
                account_id=account_id or None, profile_id=profile_id or None
            )
        )
        return screen(
            "ads",
            data,
            text="\n".join(ads_lines(data.get("alerts") or [])),
            args={"account_id": account_id, "profile_id": profile_id},
        )

    @show(_TEXTS["show_inbox"], name="show_inbox")
    def show_inbox(profile_id: str = "", platform: str = "", account_id: str = "") -> ToolResult:
        client = _server()._get_client()
        scope = {
            "profile_id": profile_id or None,
            "platform": platform or None,
            "account_id": account_id or None,
        }
        conversations = _api(
            lambda: client.messages.list_inbox_conversations(limit=INBOX_CONVERSATIONS, **scope)
        )
        posts = _api(
            lambda: client.comments.list_inbox_comments(
                limit=INBOX_POSTS, min_comments=1, view="summary", **scope
            )
        )
        return inbox_screen(
            conversations.get("data") or [],
            posts=posts.get("data") or [],
            args={"profile_id": profile_id, "platform": platform, "account_id": account_id},
        )

    @show(_TEXTS["show_conversation"], name="show_conversation")
    def show_conversation(conversation_id: str, account_id: str) -> ToolResult:
        client = _server()._get_client()
        result = _api(
            lambda: client.messages.get_inbox_conversation_messages(
                conversation_id,
                account_id=account_id,
                limit=CONVERSATION_MESSAGES,
                sort_order="desc",
            )
        )
        return conversation_screen(
            conversation_id=conversation_id,
            account_id=account_id,
            newest_first=result.get("messages") or [],
        )

    @show(_TEXTS["show_post_comments"], name="show_post_comments")
    def show_post_comments(post_id: str, account_id: str) -> ToolResult:
        client = _server()._get_client()
        result = _api(
            lambda: client.comments.get_inbox_post_comments(
                post_id, account_id=account_id, limit=POST_COMMENTS
            )
        )
        return comments_screen(
            post_id=post_id,
            account_id=account_id,
            post=result.get("post") or {},
            rows=result.get("comments") or [],
        )

    @app_only(_TEXTS["ui_send_message"], name="ui_send_message")
    def ui_send_message(conversation_id: str, account_id: str, message: str) -> dict[str, Any]:
        client = _server()._get_client()
        return _api(
            lambda: client.messages.send_inbox_message(
                conversation_id, account_id=account_id, message=message
            )
        )

    @app_only(_TEXTS["ui_reconnect_account"], name="ui_reconnect_account")
    def ui_reconnect_account(account_id: str, platform: str, profile_id: str) -> dict[str, Any]:
        client = _server()._get_client()
        return _api(
            lambda: client.connect.get_connect_url(
                platform, profile_id=profile_id, reconnect_account_id=account_id
            )
        )

    @app_only(_TEXTS["ui_dismiss_ads_alert"], name="ui_dismiss_ads_alert")
    def ui_dismiss_ads_alert(alert_id: str) -> dict[str, Any]:
        client = _server()._get_client()
        return _api(lambda: client.ad_campaigns.dismiss_ads_alert(alert_id))
