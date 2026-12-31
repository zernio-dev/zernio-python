from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from fastmcp.exceptions import ToolError

if TYPE_CHECKING:
    from late.mcp.v2.spec import JsonObject

LIMIT_ARGUMENT = "limit"
VIEW_ARGUMENT = "view"
SLIM_VIEW = "slim"
FULL_VIEW = "full"

Shape = Callable[[object], object]

DEFAULT_LIMITS: Mapping[str, int] = {
    "listPosts": 20,
    "listProfiles": 25,
    "listAccounts": 25,
    "listConversations": 20,
    "listConversationMessages": 25,
    "listPostComments": 25,
    "listCommentedPosts": 20,
    "getPostMetrics": 20,
    "getAccountMetrics": 25,
    "getJobResult": 25,
    "listManagedAdAccounts": 20,
    "listCreatorCampaigns": 20,
    "listEmailMessages": 20,
    "listWhatsAppTemplates": 25,
}

_VIEW_DESCRIPTION = (
    "slim (default) keeps ids, text, author, times, status and counts; "
    "full answers every field."
)


@dataclass(frozen=True)
class FirstItems:
    count: int
    total_key: str

    def shown(self, row: JsonObject, key: str) -> tuple[list[object], bool]:
        items = row.get(key)
        listed = items if isinstance(items, list) else []
        shown = listed[: self.count]
        total = row.get(self.total_key)
        more = (
            len(listed) > len(shown)
            or row.get(f"{key}HasMore") is True
            or (isinstance(total, int) and total > len(shown))
        )
        return shown, more


@dataclass(frozen=True)
class RowView:
    keep: tuple[str, ...] = ()
    drop: tuple[str, ...] = ()
    true_only: tuple[str, ...] = ()
    nested: Mapping[str, RowView] = field(default_factory=dict)
    first: Mapping[str, FirstItems] = field(default_factory=dict)
    text_caps: Mapping[str, int] = field(default_factory=dict)

    def apply(self, value: object) -> object:
        if isinstance(value, list):
            return [self.apply(item) for item in value]
        if not isinstance(value, dict):
            return value
        row = {
            key: item
            for key, item in value.items()
            if self._keeps(key) and (key not in self.true_only or item is True)
        }
        for key, first in self.first.items():
            shown, more = first.shown(value, key)
            row.pop(key, None)
            row.pop(f"{key}HasMore", None)
            if shown:
                row[key] = shown
            if more:
                row[f"{key}HasMore"] = True
        for key, view in self.nested.items():
            if key in row:
                row[key] = view.apply(row[key])
        for key, cap in self.text_caps.items():
            text = row.get(key)
            if isinstance(text, str) and len(text) > cap:
                row[key] = text[:cap]
                row[f"{key}Truncated"] = True
        return row

    def _keeps(self, key: str) -> bool:
        if key in self.drop:
            return False
        return not self.keep or key in self.keep or key in self.true_only


@dataclass(frozen=True)
class SlimView:
    rows: RowView
    others: Mapping[str, RowView] = field(default_factory=dict)

    def apply(self, body: object) -> object:
        if not isinstance(body, dict) or not isinstance(body.get("data"), list):
            return body
        answer = {**body, "data": self.rows.apply(body["data"])}
        for key, view in self.others.items():
            if key in answer:
                answer[key] = view.apply(answer[key])
        return answer


_POST_MEDIA = RowView(drop=("thumbnailUrl", "mediaUrl", "mediaItems"))

_COMMENT = RowView(
    keep=(
        "id",
        "message",
        "createdTime",
        "from",
        "likeCount",
        "replyCount",
        "parentId",
        "attachment",
        "platformCommentId",
        "cid",
        "likeUri",
        "rootUri",
        "rootCid",
    ),
    true_only=(
        "isHidden",
        "isLiked",
        "isPinned",
        "canReply",
        "canDelete",
        "canHide",
        "canLike",
        "canPin",
    ),
    nested={
        "from": RowView(keep=("id", "name", "username"), true_only=("isOwner",)),
    },
    first={"replies": FirstItems(count=0, total_key="replyCount")},
)

_COMMENT_WITH_REPLIES = RowView(
    keep=_COMMENT.keep,
    true_only=_COMMENT.true_only,
    nested={**_COMMENT.nested, "replies": _COMMENT},
    first={"replies": FirstItems(count=3, total_key="replyCount")},
)

SLIM_VIEWS: Mapping[str, SlimView] = {
    "listConversationMessages": SlimView(
        rows=RowView(
            keep=(
                "id",
                "direction",
                "senderId",
                "senderName",
                "message",
                "subject",
                "createdAt",
                "attachments",
                "deliveryStatus",
                "deliveryError",
                "storyReply",
                "editHistory",
                "metadata",
            ),
            true_only=(
                "isDeleted",
                "isEdited",
                "contentNotRetained",
                "noRenderableContent",
                "isStoryMention",
            ),
            nested={
                "attachments": RowView(
                    keep=("type", "name", "url", "refreshUrl", "payload")
                ),
                "deliveryError": RowView(keep=("code", "message")),
            },
        )
    ),
    "listPostComments": SlimView(
        rows=_COMMENT_WITH_REPLIES,
        others={"post": _POST_MEDIA, "parentComment": _COMMENT},
    ),
    "listCommentedPosts": SlimView(
        rows=RowView(drop=("picture",), text_caps={"content": 280}),
        others={"meta": RowView(drop=("lastUpdated",))},
    ),
    "getPostMetrics": SlimView(
        rows=RowView(
            drop=("profileId", "platformPostUrl", "lastSyncedAt", "isOwner"),
            nested={"post": _POST_MEDIA},
        )
    ),
}


def listed_with_agent_defaults(operation_id: str, schema: JsonObject) -> JsonObject:
    properties = dict(schema.get("properties", {}))
    limit = DEFAULT_LIMITS.get(operation_id)
    if limit is not None and isinstance(properties.get(LIMIT_ARGUMENT), dict):
        properties[LIMIT_ARGUMENT] = _limit_schema(properties[LIMIT_ARGUMENT], limit)
    if operation_id == "getPostMetrics":
        _describe_post_metrics(properties)
    if operation_id in SLIM_VIEWS:
        properties[VIEW_ARGUMENT] = {
            "type": "string",
            "enum": [SLIM_VIEW, FULL_VIEW],
            "default": SLIM_VIEW,
            "description": _VIEW_DESCRIPTION,
        }
    return {**schema, "properties": properties}


def _describe_post_metrics(properties: JsonObject) -> None:
    # The bundled snapshot predates the all-profile list restriction.
    profile = properties.get("profileId")
    if (
        isinstance(profile, dict)
        and profile.get("description")
        == "One profile id. Without it and without any other id the answer covers every profile you can read."
    ):
        properties["profileId"] = {
            **profile,
            "description": (
                "One profile id. For a list by date across all profiles, "
                "omit all ids and pass syncStatus=synced."
            ),
        }

    # Name each field once only if the catalog offers both directions for every field.
    sort = properties.get("sort")
    if not isinstance(sort, dict):
        return
    prefix, _, choices = str(sort.get("description", "")).partition("Values: ")
    if prefix != "A sort from the catalog, such as published-desc or likes-desc. ":
        return
    values = choices.removesuffix(".").split(", ")
    names = dict.fromkeys(value.rpartition("-")[0] for value in values)
    if all(names) and set(values) == {
        f"{name}-{direction}" for name in names for direction in ("asc", "desc")
    }:
        properties["sort"] = {
            **sort,
            "description": "Add -asc or -desc (e.g. likes-desc) to " + ", ".join(names),
        }


def _limit_schema(schema: JsonObject, limit: int) -> JsonObject:
    maximum = schema.get("maximum")
    bound = f"1 to {maximum}" if isinstance(maximum, int) else "at least 1"
    return {
        **schema,
        "default": limit,
        "description": f"Rows per page, {bound}. Defaults to {limit} here.",
    }


def agent_request(
    operation_id: str, arguments: JsonObject
) -> tuple[JsonObject, Shape | None]:
    sent = dict(arguments)
    limit = DEFAULT_LIMITS.get(operation_id)
    if limit is not None and sent.get(LIMIT_ARGUMENT) is None:
        sent[LIMIT_ARGUMENT] = limit
    view = SLIM_VIEWS.get(operation_id)
    if view is None:
        return sent, None
    chosen = sent.pop(VIEW_ARGUMENT, SLIM_VIEW)
    if chosen not in (SLIM_VIEW, FULL_VIEW):
        raise ToolError(
            f'view must be "{SLIM_VIEW}" or "{FULL_VIEW}", not {chosen!r}; nothing was sent.'
        )
    return sent, None if chosen == FULL_VIEW else view.apply
