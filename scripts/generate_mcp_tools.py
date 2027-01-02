#!/usr/bin/env python3
"""
Auto-generates MCP tool handlers from OpenAPI spec.

This script parses the OpenAPI spec and generates complete MCP tool handlers
that wrap the SDK resources. The generated code can be imported directly
into server.py.

Usage:
    python scripts/generate_mcp_tools.py
    # or
    uv run python scripts/generate_mcp_tools.py
"""

from __future__ import annotations

import ast
import keyword
import re
import sys
from pathlib import Path
from typing import Any

import yaml
from openapi_body import flatten_request_body_schema, merge_parameters

# Imported by file, not as late.mcp.api_reads: the late.mcp package pulls in the server.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "late" / "mcp"))
from api_reads import api_reads  # noqa: E402

# Map OpenAPI tags to SDK resource names
TAG_TO_RESOURCE: dict[str, str] = {
    "Posts": "posts",
    "Accounts": "accounts",
    "Profiles": "profiles",
    "Analytics": "analytics",
    "Account Groups": "account_groups",
    "Queue": "queue",
    "Webhooks": "webhooks",
    "API Keys": "api_keys",
    "Media": "media",
    "Tools": "tools",
    "Users": "users",
    "Usage": "usage",
    "Logs": "logs",
    "Connect": "connect",
    "Reddit Search": "reddit",
    "Invites": "invites",
    "GMB Reviews": "accounts",
    "GMB Food Menus": "accounts",
    "GMB Location Details": "accounts",
    "GMB Media": "accounts",
    "GMB Attributes": "accounts",
    "GMB Place Actions": "accounts",
    "LinkedIn Mentions": "accounts",
    "Validate": "validate",
}

BOUNDED_LISTING_LIMITS = {
    "listAccounts": "limit if limit is not None or sort is not None or per_profile is not None else 100",
    "listProfiles": "limit if limit is not None else 100",
}

LISTING_PAGE_SIZES = {
    "listAds": (10, 20),
    "listAdSets": (20, 40),
    "getAdTree": (10, 20),
    "listPosts": (10, 40),
    "getAnalytics": (20, 40),
}

# How many posts to return. Agents ask for more than the maximum even when the
# description states it, so these are lowered to it instead of failing the call.
CAPPED_COUNTS = {
    "getAnalyticsDashboard": ("top_posts", "recent_posts"),
}

AGENT_VIEWS = {
    "getAnalytics": "summary",
    "listAds": "summary",
    "listAdSets": "summary",
    "listPosts": "summary",
    "getInboxPostComments": "summary",
    "listInboxComments": "summary",
}

AGENT_DEPTHS = {
    "getAdTree": "campaign",
}

SAME_ARGUMENTS_IDEMPOTENT_OPERATIONS = {
    "createCallAd",
    "createCtwaAd",
    "createMessagingAd",
    "createStandaloneAd",
}

SAME_ARGUMENTS_IDEMPOTENT_NOTE = (
    "Safe to retry: an identical call within 24 hours returns the first result instead of "
    "creating a second one, and answers 409 while the first is still running. To create "
    "another on purpose, or if that 409 does not clear, change an argument such as the name."
)

IDEMPOTENCY_KEY_PARAM: dict[str, Any] = {
    "name": "idempotency_key",
    "type": "str | None",
    "required": False,
    "default": "None",
    "description": (
        "Optional key you choose (e.g. a UUID), one per logical action, up to 255 characters. "
        "Sent as the Idempotency-Key header. If this call times out or the chat stops, retry "
        "with the same key: within 24 hours you get the original result instead of a second "
        "copy, or 409 while the first call is still processing (retry shortly). Use a new key "
        "for a new action."
    ),
    "sdk_name": "idempotency_key",
}

# Agent-facing text for tools agents call often whose spec text is a full
# platform reference (sendInboxMessage ran to ~15K characters). Every pinned
# definition is sent on every turn, and a long description also sinks the tool
# in search_tools' BM25 ranking. The docs page keeps the full reference.
AGENT_DESCRIPTIONS: dict[str, str] = {
    "sendInboxMessage": (
        "Send a DM or reply in an inbox conversation on any messaging platform. Take "
        "conversation_id and account_id from messages_list_inbox_conversations; to message "
        "someone new use messages_create_inbox_conversation.\n"
        "\n"
        "Example: conversation_id=\"<id from the list>\", account_id=\"<account id>\", "
        "message=\"Thanks! Your order ships today.\"\n"
        "\n"
        "Rejected sends:\n"
        "- Instagram / Facebook: only within 24 hours of the person's last message; up to 7 days "
        "with message_tag HUMAN_AGENT for a human-typed reply.\n"
        "- WhatsApp: outside the 24-hour window, only template or category. About 10 messages a "
        "minute per recipient (400 code 131056).\n"
        "- WeChat: 48 hours, 5 messages. iMessage: new contacts are paced (429 new_contact_limit).\n"
        "- Email threads: message required, no attachments or reply_to.\n"
        "\n"
        "Full reference: https://docs.zernio.com/messages/send-inbox-message"
    ),
    "getMediaPresignedUrl": (
        "Upload a file you hold yourself (bytes or a local path), up to 5 GB. Needs a shell "
        "with internet access; without one, use media_generate_upload_link. Returns uploadUrl "
        "(expires in 1 hour) and publicUrl.\n"
        "\n"
        "Not needed when the media is already at a public URL: pass that URL in media_urls "
        "(or mediaItems) as is. For a file on the user's device, use media_generate_upload_link.\n"
        "\n"
        "Upload with one PUT, then pass publicUrl in media_urls:\n"
        "curl -T <file> -H \"Content-Type: <content_type you passed>\" \"<uploadUrl>\"\n"
        "\n"
        "Quote uploadUrl (it contains &). Send the same Content-Type: the file is served with it. "
        "Never use -d, which corrupts binary files. No Authorization header. Success is an empty "
        "200; after 1 hour request a new uploadUrl."
    ),
}

AGENT_PARAM_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "sendInboxMessage": {
        "attachment_url": "Public URL of an image, video, audio or file to send.",
        "category": (
            "WhatsApp only. utility sends a business-initiated text without a template, e.g. "
            "outside the 24-hour window. Fails when the account is not eligible for Direct Send. "
            "Not combinable with template, attachments, location or contacts."
        ),
        "link_preview": "WhatsApp and iMessage. false sends links without a preview.",
        "attachment_name": "WhatsApp only. File name shown for a document (attachment_type file), e.g. Report.pdf.",
        "voice_note": "WhatsApp only. true sends an audio attachment as a voice note; the file must be .ogg with the OPUS codec.",
        "channel": "iMessage only. Forces the delivery channel for this send; the sender needs the matching add-on.",
        "shared_media_id": (
            "Instagram only. Shares one of the account's own posts by its Instagram media id. "
            "Sent on its own: not combinable with message, attachments, buttons, template or sticker."
        ),
        "sticker": "Instagram only. like_heart sends the heart sticker, on its own.",
        "quick_replies": (
            "Up to 13 quick replies, each {title (max 20 chars), payload}. "
            "Not combinable with buttons."
        ),
        "buttons": (
            "Up to 3 buttons, each {type: url | postback | phone, title (max 20 chars), url, payload, phone}. "
            "Not combinable with quick_replies, nor with template on Instagram / Facebook, where "
            "message must be 640 characters or less. WhatsApp renders reply buttons from title "
            "and payload only."
        ),
        "template": (
            "Instagram / Facebook: a carousel, {type: generic, elements: [{title, subtitle, imageUrl, buttons}]}, "
            "up to 10 elements. WhatsApp: an approved template, the only message accepted outside the "
            "24-hour window, {elements: [{name, language, components}]}."
        ),
        "interactive": (
            "WhatsApp only, inside the 24-hour window. Meta's Cloud API interactive object for list, "
            "cta_url, flow, location_request_message, request_contact_info, voice_call, product, "
            "product_list, catalog_message, carousel and address_message. Use buttons for plain reply buttons."
        ),
        "reply_markup": "Telegram only. {type: inline_keyboard | reply_keyboard, keyboard: rows of buttons, oneTime}.",
        "message_tag": (
            "Instagram / Facebook. HUMAN_AGENT, with messaging_type MESSAGE_TAG, replies up to 7 days "
            "after the person's last message, for human-typed replies only. Other tags are retired and fail."
        ),
        "reply_to": (
            "Platform message id to quote-reply to (WhatsApp wamid, Telegram message id; threads on Slack). "
            "Ignored on Instagram and Facebook."
        ),
        "location": "WhatsApp and iMessage. A pin, {latitude, longitude, name, address}.",
        "contacts": "WhatsApp only. Contact cards, each {name: {formatted_name}, phones, emails}.",
        "idempotency_key": (
            "Optional key (e.g. a UUID), one per message. Retrying a timed-out send with the same key "
            "within 24 hours returns the first result instead of sending twice."
        ),
    },
    "getMediaPresignedUrl": {
        "filename": "File name with its extension, e.g. photo.jpg.",
        "content_type": "The file's MIME type. Send exactly this value as the Content-Type header of the PUT.",
    },
}

# Spec text for a parameter AGENT_PARAM_DESCRIPTIONS leaves out, so a field the
# spec adds later cannot regrow a trimmed tool.
MAX_TRIMMED_PARAM_DESCRIPTION_CHARS = 300

# POSTs that only read (queries, reports, previews, validations, estimates), so their
# tools are annotated read-only instead of as writes.
READ_ONLY_OPERATIONS = {
    "validatePostLength",
    "validatePost",
    "validateMedia",
    "queryMetaAds",
    "queryGoogleAds",
    "queryTikTokAds",
    "queryGoogleAnalytics",
    "runGoogleAnalyticsReport",
    "runGoogleAnalyticsRealtimeReport",
    "queryGoogleSearchConsoleSearchAnalytics",
    "inspectGoogleSearchConsoleUrl",
    "batchGetGoogleBusinessReviews",
    "searchGoogleBusinessLocations",
    "fetchGoogleBusinessVerificationOptions",
    "previewAutomationDraft",
    "previewAutomation",
    "previewAdRule",
    "generateAdPreviews",
    "generateKeywordIdeas",
    "generateKeywordHistoricalMetrics",
    "estimateAdReach",
    "getLinkedInBidPricing",
    "getLinkedInSupplyForecast",
    "previewTopup",
    "previewCampaignPayoutBatch",
    "validatePhoneNumberKycAddress",
    "validateWhatsAppNumberKycAddress",
    "checkPhoneNumberPortability",
}

# Reads of public content outside the user's own workspace. OpenAI's plugin
# guidelines ask for openWorldHint true on these ("public or open-ended
# entities, including read-only web search"); every other read stays false.
OPEN_WORLD_READ_OPERATIONS = {
    "searchReddit",
    "getRedditFeed",
    "getRedditPostComments",
    "searchTweets",
    "getTweet",
    "getInstagramBusinessDiscovery",
    "searchAdLibrary",
    "searchAdTargeting",
    "searchAdInterests",
    "searchInstagramAudio",
    "listTikTokCommercialMusic",
}

# Operations to SKIP (not useful for MCP)
SKIP_OPERATIONS = {
    # OAuth redirect endpoints
    "connectPlatform",
    "startBlueskyConnect",
    "completeTiktokAuth",
    "startSnapchatConnect",
    # Internal endpoints
    "deleteUser",
    "deleteTeam",
    # Already have custom implementations
    # Note: createPost is intentionally NOT skipped anymore. The simplified
    # posts_create wrapper in tool_definitions.py is friendlier for single-
    # account flows, but power users (agencies cross-posting with per-target
    # customContent / scheduledFor / platformSpecificData) need the full
    # nested-array form. Both are exposed; LLMs pick whichever fits.
    "retryPost",
    "generateMediaUploadToken",
    "checkMediaUploadToken",
    "askSupportQuestion",
}


def camel_to_snake(name: str) -> str:
    """Convert camelCase to snake_case."""
    name = name.replace("-", "_")
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z\d])([A-Z])", r"\1_\2", name)
    result = name.lower()
    # Reserved keywords (e.g. `from`) can't be Python identifiers; suffix with
    # `_` per PEP 8. The matching SDK method param is sanitized the same way, so
    # the generated `from_=from_` keyword call lines up.
    if keyword.iskeyword(result):
        result += "_"
    return result


def _resolve_ref(ref: str, spec: dict[str, Any]) -> dict[str, Any]:
    """Resolve a `#/components/schemas/Foo` style JSON-pointer against spec.

    Returns an empty dict if any segment is missing, so callers can keep
    walking without raising on a malformed/external ref.
    """
    parts = ref.lstrip("#/").split("/")
    node: Any = spec
    for p in parts:
        if not isinstance(node, dict):
            return {}
        node = node.get(p, {})
    return node if isinstance(node, dict) else {}


def _resolve_schema(schema: dict[str, Any], spec: dict[str, Any] | None) -> dict[str, Any]:
    """Dereference a property schema into something with a concrete `type`.

    Handles three composite forms commonly used in our OpenAPI spec:

      - `{"$ref": "..."}`        -> look up the target schema.
      - `{"type": [X, "null"]}`  -> type X (OpenAPI 3.1 nullable).
      - `{"allOf": [{...}, ...]}` -> return the first branch with a concrete
        `type` (we mostly see single-element allOf as a "ref + description"
        pattern, but this generalises safely).
      - `{"oneOf"|"anyOf": [...]}` -> if every non-null branch resolves to the
        same scalar/object/array `type`, return that branch (string branches
        merge their enums, or drop the enum if any branch has none); otherwise leave the
        schema alone so the caller falls back to `str`. A deliberately
        over-broad type is worse than no type for the LLM.

    Without spec access (spec=None) the function is a no-op so unit tests
    that don't load the full spec still work.
    """
    if not schema or not isinstance(schema, dict) or spec is None:
        return schema

    if "$ref" in schema:
        return _resolve_schema(_resolve_ref(schema["$ref"], spec), spec)

    if isinstance(schema.get("type"), list):
        non_null = [t for t in schema["type"] if t != "null"]
        if len(non_null) == 1:
            return {**schema, "type": non_null[0]}

    if "allOf" in schema and isinstance(schema["allOf"], list):
        for branch in schema["allOf"]:
            resolved = _resolve_schema(branch, spec)
            if resolved.get("type") in ("string", "integer", "number", "boolean", "array", "object"):
                return resolved

    for combinator in ("oneOf", "anyOf"):
        if combinator in schema and isinstance(schema[combinator], list):
            resolved_branches = [_resolve_schema(b, spec) for b in schema[combinator]]
            types = {b.get("type") for b in resolved_branches if isinstance(b, dict)}
            types.discard(None)
            # `oneOf: [X, {type: null}]` is how the spec marks "send null to
            # clear": type the param as X (None already means "omit").
            types.discard("null")
            if len(types) == 1:
                only = types.pop()
                if only == "string":
                    # `anyOf: [$ref AdStatus, {type: string, enum: [not_deleted]}]`
                    # accepts every branch's values, so merge the enums. One
                    # branch without an enum means any string goes: an
                    # over-narrow Literal rejects valid calls before the API.
                    strings = [b for b in resolved_branches if b.get("type") == "string"]
                    if all(b.get("enum") for b in strings):
                        merged = list(dict.fromkeys(v for b in strings for v in b["enum"]))
                        return {**strings[0], "enum": merged}
                    return {"type": "string"}
                for b in resolved_branches:
                    if b.get("type") == only:
                        return b

    return schema


def _string_enum_literal(schema: dict[str, Any]) -> str | None:
    """`Literal[...]` for a string enum, so the tool schema lists the allowed
    values and FastMCP rejects anything else before the API is called (e.g.
    `platform="linkedin"` on a Google-only operation). None when the schema
    has no enum or it holds non-string values."""
    values = [v for v in schema.get("enum") or [] if v is not None]
    if not values or not all(isinstance(v, str) for v in values):
        return None
    return f"Literal[{', '.join(repr(v) for v in values)}]"


# Union member order: Pydantic's smart mode keeps an exact type match (`True`
# stays a bool, `1` an int, `"1"` a str when str is a member), and coerces
# in this order otherwise, so `"7"` becomes 7 before the str branch is tried.
_UNION_ORDER = ("boolean", "integer", "number", "object", "array", "string")


def _mixed_union_type(schema: dict[str, Any], spec: dict[str, Any] | None) -> str | None:
    """A Python union for a mixed-type `anyOf`/`oneOf`, one member per branch
    type, such as `int | Literal['monthly', 'all_days']` for Meta's
    `timeIncrement`, `bool | Literal[0, 1]` for `advantageAudience` or
    `dict[str, Any] | str` for `flow_json`.

    The API does not coerce JSON bodies, so the `str` fallback broke these:
    the tool rejected `7`, `true` or an object, and sent `"7"` as a string.
    None when a branch has no concrete JSON type, which keeps that fallback.
    """
    for combinator in ("anyOf", "oneOf"):
        branches = schema.get(combinator)
        if not isinstance(branches, list):
            continue
        resolved = [_resolve_schema(b, spec) for b in branches]
        resolved = [b for b in resolved if isinstance(b, dict) and b.get("type") != "null"]
        if not resolved or any(b.get("type") not in _UNION_ORDER for b in resolved):
            return None
        members: list[str] = []
        for json_type in _UNION_ORDER:
            same = [b for b in resolved if b["type"] == json_type]
            if json_type == "string" and same:
                literals = [_string_enum_literal(b) for b in same]
                merged = list(dict.fromkeys(v for b in same for v in b.get("enum") or [] if v is not None))
                members.append(f"Literal[{', '.join(map(repr, merged))}]" if all(literals) else "str")
                continue
            for b in same:
                ints = [v for v in b.get("enum") or [] if v is not None]
                if json_type == "integer" and ints and all(type(v) is int for v in ints):
                    members.append(f"Literal[{', '.join(map(repr, ints))}]")
                else:
                    members.append(get_python_type(b, True, spec)[0].removesuffix(" | None"))
        return " | ".join(dict.fromkeys(members))
    return None


def get_python_type(
    schema: dict[str, Any],
    required: bool = True,
    spec: dict[str, Any] | None = None,
    *,
    body: bool = False,
) -> tuple[str, str]:
    """Convert OpenAPI schema to a Python type annotation and default literal.

    For scalar types (string/integer/number/boolean) we map to the obvious
    Python type with a sensible default ('', 0, 0.0, False).

    For complex types (array / object) we emit proper container types with a
    `None` default. Previously these were collapsed to `str = ""` with the
    intent that callers would pass comma-separated strings, but the
    generated wrapper never parsed them back - it forwarded the literal
    string straight into the SDK, which then sent it to the API expecting
    an array/object and got rejected with `Expected array, received string`.

    Emitting the correct container type (e.g. `list[str] | None`) means:
      - FastMCP's JSON-schema introspection now declares the right shape
        to the LLM, so the model passes a real array.
      - The SDK's `_build_payload` already filters `None` values, so leaving
        an unused param at `None` is a no-op upstream.

    Item types for arrays are inferred from `items.type`; $ref/allOf wrappers
    on either the top-level schema or the items schema are dereferenced via
    `_resolve_schema`. Unknown item types fall back to `Any`.
    """
    if not schema:
        return "str", '""'

    # Dereference $ref / allOf / single-type oneOf|anyOf so we can read the
    # underlying `type` consistently. Without this, properties like
    # `createPost.tiktokSettings` (a $ref to an object schema) would fall
    # through to the `str` branch and the wrapper would forward a string
    # where the API expects an object.
    schema = _resolve_schema(schema, spec)

    schema_type = schema.get("type")
    default = schema.get("default")

    # Scalars: respect the OpenAPI-declared default when present, otherwise
    # use `None` so the SDK's `_build_payload` can drop the field before it
    # reaches the API. Previously optional scalars defaulted to zero values
    # (0/0.0/"" / False) which got forwarded literally and tripped Zod
    # validators server-side - e.g. `bidAmount=0` fails
    # `z.number().positive().optional()` even though the field is optional,
    # surfacing as the cryptic "Number must be greater than 0" with no
    # field name attached.
    #
    # Required scalars keep their bare type (no `| None`) regardless - the
    # function-signature renderer drops the default, and the LLM is
    # expected to always provide a value. The `| None` widening only
    # applies when we're emitting a `= None` default.
    if schema_type == "string":
        base = _string_enum_literal(schema) or "str"
        if default is not None:
            type_str = base
            default_str = f'"{default}"'
        elif required:
            type_str = base
            default_str = ""  # placeholder; not rendered for required
        else:
            type_str = f"{base} | None"
            default_str = "None"
    elif schema_type == "integer":
        if default is not None:
            type_str = "int"
            default_str = str(default)
        elif required:
            type_str = "int"
            default_str = ""
        else:
            type_str = "int | None"
            default_str = "None"
    elif schema_type == "number":
        if default is not None:
            type_str = "float"
            default_str = str(default)
        elif required:
            type_str = "float"
            default_str = ""
        else:
            type_str = "float | None"
            default_str = "None"
    elif schema_type == "boolean":
        if default is not None:
            type_str = "bool"
            default_str = str(default)
        elif required:
            type_str = "bool"
            default_str = ""
        else:
            type_str = "bool | None"
            default_str = "None"
    elif schema_type == "array":
        # Inspect items.type so the LLM gets the right inner schema. Most
        # array fields in the spec hold strings (countries, keywords, etc.)
        # or objects (cities, interests, creatives, plus any $ref-wrapped
        # object). Items themselves may be $ref/allOf/oneOf so resolve
        # before reading the type.
        items_schema = _resolve_schema(schema.get("items", {}) or {}, spec)
        items_type = items_schema.get("type")
        if items_type == "string":
            inner = _string_enum_literal(items_schema) or "str"
        elif items_type == "integer":
            inner = "int"
        elif items_type == "number":
            inner = "float"
        elif items_type == "boolean":
            inner = "bool"
        elif items_type == "object":
            inner = "dict[str, Any]"
        else:
            inner = "Any"
        type_str = f"list[{inner}] | None"
        default_str = "None"
    elif schema_type == "object":
        type_str = "dict[str, Any] | None"
        default_str = "None"
    elif body and (mixed := _mixed_union_type(schema, spec)):
        # JSON body fields only. Query and path values reach the API as text
        # it coerces, and a `str` param forwards the agent's text unchanged;
        # a union would let lax mode rewrite it (`"1"` -> True -> `true`).
        type_str = mixed if required else f"{mixed} | None"
        default_str = "" if required else "None"
    else:
        # Fallback for schemas we couldn't classify (mixed-type oneOf,
        # unknown shapes). Type as str, but default to None when optional
        # so the SDK can drop the field instead of forwarding an empty
        # string that may fail enum/min-length/email validators.
        if required:
            type_str = "str"
            default_str = ""
        else:
            type_str = "str | None"
            default_str = "None"

    if not required:
        return type_str, default_str
    return type_str, ""


MAX_FIELD_DESCRIPTION_CHARS = 160


def _object_key_names(schema: dict[str, Any], spec: dict[str, Any]) -> str:
    if schema.get("type") != "object" and "allOf" not in schema:
        return ""
    flattened = flatten_request_body_schema(schema, spec)
    return ", ".join(flattened["properties"]) if flattened else ""


def _field_type_label(schema: dict[str, Any], spec: dict[str, Any]) -> str:
    resolved = _resolve_schema(schema, spec) or {}
    values = [v for v in resolved.get("enum") or [] if v is not None]
    if values:
        return f"one of: {', '.join(str(v) for v in values)}"
    schema_type = resolved.get("type")
    if schema_type == "array":
        items = _resolve_schema(resolved.get("items") or {}, spec) or {}
        keys = _object_key_names(items, spec)
        return f"list of objects with keys {keys}" if keys else f"list of {items.get('type') or 'any'}"
    if schema_type == "object":
        keys = _object_key_names(resolved, spec)
        return f"object with keys {keys}" if keys else "object"
    if isinstance(schema_type, list):
        return " or ".join(str(t) for t in schema_type)
    return str(schema_type or "any")


def _describe_field(name: str, schema: dict[str, Any], required: bool, spec: dict[str, Any]) -> str:
    label = _field_type_label(schema, spec)
    if required:
        # An enum label already holds commas, so it takes a semicolon.
        label += "; required" if label.startswith("one of") else ", required"
    description = " ".join(str(schema.get("description") or "").split())
    if len(description) > MAX_FIELD_DESCRIPTION_CHARS:
        description = description[:MAX_FIELD_DESCRIPTION_CHARS].rsplit(None, 1)[0] + " ..."
    return f"{name} ({label})" + (f" - {description}" if description else "")


def describe_nested_fields(schema: dict[str, Any], spec: dict[str, Any]) -> str:
    """The keys an object, or each object in an array, takes. The parameter is
    typed as a bare dict, so this text is the only place an agent learns them.
    Keys are the wire (camelCase) names: dict values are sent verbatim."""
    resolved = _resolve_schema(schema, spec) or {}
    if resolved.get("type") == "array":
        target = _resolve_schema(resolved.get("items") or {}, spec) or {}
        prefix = "Each item is an object with keys"
    else:
        target = resolved
        prefix = "Object with keys"
    if target.get("type") != "object" and "allOf" not in target:
        return ""
    flattened = flatten_request_body_schema(target, spec)
    if not flattened or not flattened["properties"]:
        return ""
    required = set(flattened["required"])
    fields = [
        _describe_field(name, prop, name in required, spec)
        for name, prop in flattened["properties"].items()
        if isinstance(prop, dict)
    ]
    return f"{prefix}: {'; '.join(fields)}"


def _with_nested_fields(description: str, schema: dict[str, Any], spec: dict[str, Any] | None) -> str:
    nested = _escape_docstring_text(describe_nested_fields(schema, spec or {}))
    if not nested:
        return description
    base = " ".join(description.split())
    return f"{base} {nested}" if base else nested


def _with_bounded_limit(operation_id: str, params: list[dict[str, Any]]) -> list[dict[str, Any]]:
    bounded_limit = BOUNDED_LISTING_LIMITS.get(operation_id)
    if bounded_limit is None:
        return params
    return [
        {
            **p,
            "sdk_value": bounded_limit,
            "description": f"{p['description']} Omitted, one page of 100 is returned.",
        }
        if p["name"] == "limit"
        else p
        for p in params
    ]


def _page_size_description(description: str, default: int, maximum: int) -> str:
    base = re.sub(r"\s*\(default \d+\)", "", description or "")
    base = re.sub(r"\s*[^.]*above the maximum[^.]*\.", "", base).strip().rstrip(".")
    sizing = f"Default {default}, at most {maximum} per call; page through for more."
    return f"{base}. {sizing}" if base else sizing


def _with_page_size(operation_id: str, params: list[dict[str, Any]]) -> list[dict[str, Any]]:
    page_size = LISTING_PAGE_SIZES.get(operation_id)
    if page_size is None:
        return params
    default, maximum = page_size
    return [
        {
            **p,
            "type": "int",
            "default": str(default),
            "sdk_value": f"max(1, min(limit, {maximum}))",
            "description": _page_size_description(p["description"], default, maximum),
        }
        if p["name"] == "limit"
        else p
        for p in params
    ]


def _with_agent_default(
    operation_id: str,
    params: list[dict[str, Any]],
    *,
    name: str,
    value: str | None,
    hint: str,
) -> list[dict[str, Any]]:
    if value is None:
        return params
    if not any(p["name"] == name for p in params):
        print(f"Warning: {operation_id} has no `{name}` parameter; its agent default is not applied.", file=sys.stderr)
    return [
        {
            **p,
            "default": f'"{value}"',
            "description": f"{p['description'].strip()} Defaults to {value} here; {hint}".strip(),
        }
        if p["name"] == name
        else p
        for p in params
    ]


def _without_view_when_fields_are_picked(params: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not any(p["name"] == "fields" for p in params):
        return params
    sdk_values = {"view": "None if fields else view", "fields": "fields or None"}
    return [
        {
            **p,
            "sdk_value": sdk_values[p["name"]],
            **(
                {"description": f"{p['description'].strip()} Not sent when fields is set."}
                if p["name"] == "view"
                else {}
            ),
        }
        if p["name"] in sdk_values
        else p
        for p in params
    ]


def _with_agent_view(operation_id: str, params: list[dict[str, Any]]) -> list[dict[str, Any]]:
    params = _with_agent_default(operation_id, params, name="view", value=AGENT_VIEWS.get(operation_id), hint="pass full for everything.")
    if operation_id in AGENT_VIEWS:
        params = _without_view_when_fields_are_picked(params)
    return _with_agent_default(
        operation_id,
        params,
        name="depth",
        value=AGENT_DEPTHS.get(operation_id),
        hint="pass adset with campaign_id for one campaign's ad sets, or ad for everything.",
    )


def _number_range(schema: dict[str, Any], spec: dict[str, Any] | None) -> dict[str, str]:
    """The `range` entry of a parameter whose schema has a maximum, else nothing."""
    resolved = _resolve_schema(schema, spec) or {}
    maximum, minimum = resolved.get("maximum"), resolved.get("minimum")
    if maximum is None:
        return {}
    return {"range": f"At most {maximum}." if minimum is None else f"{minimum} to {maximum}."}


def _with_number_ranges(operation_id: str, params: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Open a parameter's description with the range the API accepts, unless the text names the maximum.

    The generated signature types these as a plain int or float, so an agent only
    learned the maximum from the 400. It goes first because the ChatGPT server keeps
    the first 100 characters of each argument. Listings in LISTING_PAGE_SIZES clamp
    `limit` themselves and state their own maximum.
    """

    def described(p: dict[str, Any]) -> str:
        number_range = p.get("range")
        description = (p["description"] or "").strip()
        if not number_range or (p["name"] == "limit" and operation_id in LISTING_PAGE_SIZES):
            return p["description"]
        maximum = number_range.rstrip(".").split()[-1]
        if re.search(rf"(?<![\d.]){re.escape(maximum)}(?!\.?\d)", description.replace(",", "")):
            return p["description"]
        return f"{number_range} {description}".strip()

    return [{**p, "description": described(p)} for p in params]


def _with_capped_counts(operation_id: str, params: list[dict[str, Any]]) -> list[dict[str, Any]]:
    names = CAPPED_COUNTS.get(operation_id, ())
    for name in set(names) - {p["name"] for p in params if p.get("range")}:
        print(f"Warning: {operation_id} has no `{name}` parameter with a maximum; it is not capped.", file=sys.stderr)

    def capped(p: dict[str, Any]) -> dict[str, Any]:
        number_range = p["range"]
        maximum = number_range.rstrip(".").split()[-1]
        return {
            **p,
            "sdk_value": f"min({p['name']}, {maximum})",
            "range": f"{number_range} Higher values return {maximum}.",
        }

    return [capped(p) if p["name"] in names and p.get("range") else p for p in params]


def _with_agent_descriptions(operation_id: str, params: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if operation_id not in AGENT_DESCRIPTIONS:
        return params
    overrides = AGENT_PARAM_DESCRIPTIONS.get(operation_id, {})
    for name in overrides.keys() - {p["name"] for p in params}:
        print(f"Warning: {operation_id} has no `{name}` parameter; its agent description is unused.", file=sys.stderr)
    return [
        {**p, "description": overrides.get(p["name"]) or _truncate(p["description"], MAX_TRIMMED_PARAM_DESCRIPTION_CHARS)}
        for p in params
    ]


def extract_parameters(
    operation: dict[str, Any],
    spec: dict[str, Any] | None = None,
    path_item: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Extract parameters from operation, with idempotency_key listed last so
    an agent reads the operation's own arguments first."""
    params = _extract_parameters(operation, spec, path_item)
    return sorted(params, key=lambda p: p["name"] == "idempotency_key")


def _extract_parameters(
    operation: dict[str, Any],
    spec: dict[str, Any] | None = None,
    path_item: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Extract parameters from operation.

    `spec` is threaded through so `get_python_type` can dereference
    `$ref`/`allOf` schemas to read the underlying type. A `$ref` parameter
    without `spec` raises ValueError. `path_item` supplies the parameters its
    operations share (see `merge_parameters`).

    Dedupes by Python name: when the same parameter appears in both the path
    and the request body (e.g. `accountId` as a path param and also in the
    body schema), Python can't accept duplicate kwargs in a function
    signature, so we keep the first occurrence (path > query > body) and
    drop subsequent ones. This prevents SyntaxErrors in generated_tools.py.
    """
    params: list[dict[str, Any]] = []
    seen_names: set[str] = set()

    def add_param(entry: dict[str, Any]) -> None:
        if entry["name"] in seen_names:
            return
        seen_names.add(entry["name"])
        params.append(entry)

    for param in merge_parameters(path_item, operation, spec):
        if "name" not in param:
            continue

        # Only the caller knows that a retry is the same logical action, so
        # Idempotency-Key is exposed wherever the spec declares it.
        if param.get("in") == "header" and param["name"].lower() == "idempotency-key":
            if param.get("required", False):
                add_param({
                    **IDEMPOTENCY_KEY_PARAM,
                    "type": "str",
                    "required": True,
                    "default": '""',
                    "description": IDEMPOTENCY_KEY_PARAM["description"].replace("Optional key", "Key", 1),
                })
            else:
                add_param(IDEMPOTENCY_KEY_PARAM)
            continue

        # Other optional headers (x-request-id, If-Match, ...) stay off the tool
        # surface; required ones are SDK positional args, so the tool must pass them.
        if param.get("in") == "header" and not param.get("required", False):
            continue

        py_name = camel_to_snake(param["name"])
        # SDK name must also be valid Python identifier
        sdk_name = camel_to_snake(param["name"]).replace("-", "_")
        # MCP doesn't allow params starting with underscore
        if py_name.startswith("_"):
            py_name = py_name.lstrip("_") + "_id" if py_name == "_id" else py_name.lstrip("_")

        type_str, default_str = get_python_type(
            param.get("schema", {}),
            param.get("required", False),
            spec,
        )

        add_param({
            "name": py_name,
            "type": type_str,
            "required": param.get("required", False),
            "default": default_str,
            "description": _with_nested_fields(param.get("description", ""), param.get("schema", {}), spec),
            "sdk_name": sdk_name,
            **_number_range(param.get("schema", {}), spec),
        })

    # Request body
    request_body = operation.get("requestBody", {})
    content = request_body.get("content", {})
    if "application/octet-stream" in content and "application/json" not in content:
        # Tool args are JSON, so raw bytes arrive base64-encoded.
        add_param({
            "name": "content_base64",
            "type": "str",
            "required": True,
            "default": "",
            "description": "File contents, base64-encoded (a data: URL prefix is accepted). The tool decodes it and sends the raw bytes as the request body.",
            "sdk_name": "content",
            "sdk_value": "_decode_base64(content_base64)",
        })
    elif request_body:
        json_content = content.get("application/json", {})
        schema = json_content.get("schema", {})

        flattened = flatten_request_body_schema(schema, spec or {})
        if flattened is None:
            add_param({
                "name": "body",
                "type": "dict[str, Any]",
                "required": True,
                "default": "",
                "description": "Full request body as documented in the API reference.",
                "sdk_name": "body",
            })
            return params
        properties = flattened["properties"]
        required_props = flattened["required"]

        for prop_name, prop_schema in properties.items():
            py_name = camel_to_snake(prop_name)
            # generate_resources.py keeps the leading underscore on the SDK
            # kwarg, so only the MCP-facing name is stripped.
            sdk_name = py_name
            # MCP doesn't allow params starting with underscore
            if py_name.startswith("_"):
                py_name = py_name.lstrip("_")
                if not py_name:  # Was just "_"
                    continue
            is_required = prop_name in required_props
            type_str, default_str = get_python_type(prop_schema, is_required, spec, body=True)

            add_param({
                "name": py_name,
                "type": type_str,
                "required": is_required,
                "default": default_str,
                "description": _with_nested_fields(prop_schema.get("description", ""), prop_schema, spec),
                "sdk_name": sdk_name,
                **_number_range(prop_schema, spec),
            })

    return params


MAX_TOOL_DESCRIPTION_CHARS = 1000


def _truncate(text: str, limit: int) -> str:
    """Cut at the last whitespace before the limit, so tool listings and search results stay small."""
    text = text.strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(None, 1)[0]
    return f"{cut} ..."


def _escape_docstring_text(text: str) -> str:
    """Spec text lands inside a generated triple-quoted docstring: escape
    backslashes and double quotes so it can neither close the string nor be
    read as escape sequences."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _platform_param_values(params: list[dict[str, Any]]) -> tuple[str, list[str]] | None:
    """Name and allowed values of the tool's `platform`/`platforms` argument
    when it is typed as a string enum, read off its generated `Literal[...]`."""
    for p in params:
        if p["name"] not in ("platform", "platforms"):
            continue
        match = re.search(r"Literal\[([^\]]*)\]", p["type"])
        if match:
            return p["name"], list(ast.literal_eval(f"({match.group(1)},)"))
    return None


def build_tool_description_lines(
    summary: str,
    description: str,
    platforms: list[str],
    params: list[dict[str, Any]] | None = None,
) -> list[str]:
    """Summary, then the operation description and its supported platforms.

    The MCP tool description is all an agent sees when picking a tool, so the
    spec's operation description (e.g. "Google only; every other platform
    returns 501") and supported platforms must reach it, not just the summary.

    `x-platforms` holds product names ("meta", "x") while a `platform` enum
    holds stored values ("facebook", "twitter"); agents copy the docstring into
    the argument, so when the enum rejects an `x-platforms` value the line
    lists the enum instead. A narrower `x-platforms` (e.g. "google" against a
    wider enum) is kept: it is valid and says more.
    """
    lines = [summary.rstrip()]
    if description.strip():
        lines.append("")
        lines.extend(_escape_docstring_text(_truncate(description, MAX_TOOL_DESCRIPTION_CHARS)).split("\n"))
    if platforms:
        lines.append("")
        platform_param = _platform_param_values(params or [])
        if platform_param and not set(platforms) <= set(platform_param[1]):
            name, values = platform_param
            lines.append(f"Platforms (the {name} parameter takes): {', '.join(values)}")
        else:
            lines.append(f"Platforms: {', '.join(platforms)}")
    return lines


def generate_tool_handler(
    tool_name: str,
    resource: str,
    sdk_method: str,
    summary: str,
    params: list[dict[str, Any]],
    read_only: bool,
    title: str,
    description: str = "",
    platforms: list[str] | None = None,
    idempotency_scope: str | None = None,
    *,
    open_world: bool | None = None,
) -> str:
    """Generate a complete tool handler function."""
    lines = []

    # Sort params: required first, then optional
    required = [p for p in params if p["required"]]
    optional = [p for p in params if not p["required"]]

    # Build function signature
    sig_params = []
    for p in required:
        sig_params.append(f"{p['name']}: {p['type']}")
    for p in optional:
        sig_params.append(f"{p['name']}: {p['type']} = {p['default']}")

    sig = ", ".join(sig_params)

    # Docstring - strip trailing whitespace from all lines
    doc_lines = build_tool_description_lines(summary, description, platforms or [], params)
    if tool_name == "connect_get_connect_url":
        # Agents often supply the hosted page's default language for ordinary
        # social sign-ins. Keep WhatsApp's own signup validation intact.
        params = [
            {**p, "sdk_value": 'language if platform == "whatsapp" else None'}
            if p["name"] == "language" else p
            for p in params
        ]
        doc_lines[1:1] = [
            "",
            "Use language only for WhatsApp with signup=hosted. If standard sign-in returns authUrl, "
            "ask the account owner to open it and approve access. Verify the intended "
            "account with accounts_list using the same profile_id and platform before reporting success.",
        ]
    if idempotency_scope:
        doc_lines.extend(["", SAME_ARGUMENTS_IDEMPOTENT_NOTE])
    if params:
        doc_lines.append("")
        doc_lines.append("Args:")
        for p in params:
            req = " (required)" if p["required"] else ""
            desc = p['description'] if p['description'] else ""
            # Strip trailing whitespace from each line of multiline descriptions
            desc = "\n".join(line.rstrip() for line in desc.split("\n"))
            # Avoid trailing whitespace when description is empty
            if desc:
                doc_lines.append(f"    {p['name']}: {desc}{req}")
            else:
                doc_lines.append(f"    {p['name']}:{req}" if req else f"    {p['name']}")

    # Strip trailing whitespace from all docstring lines
    docstring = "\n    ".join(line.rstrip() for line in doc_lines)

    # Tool annotation (required by the Anthropic Connectors Directory AND the
    # ChatGPT plugin review, which needs all three hints set explicitly).
    # title is rendered via repr() so quotes/specials in the summary are
    # escaped safely. Every write counts as destructive and open-world: it
    # publishes, sends, spends or changes a connected platform, and OpenAI
    # reads "can be undone" as no reason for destructiveHint false.
    if open_world is None:
        open_world = not read_only
    annotation = (
        f"annotations=ToolAnnotations(title={title!r}, "
        f"readOnlyHint={read_only}, destructiveHint={not read_only}, "
        f"openWorldHint={open_world})"
    )

    lines.append("")
    lines.append("")
    lines.append(f"@mcp.tool({annotation})")
    lines.append(f"def {tool_name}({sig}) -> str:")
    lines.append(f'    """{docstring}"""')
    lines.append("    client = _get_client()")

    # Build SDK call - always use keyword args for clarity
    sdk_args = [(p.get("sdk_name", p["name"]), p.get("sdk_value", p["name"])) for p in params]
    call_args = [f"{name}={value}" for name, value in sdk_args]
    if idempotency_scope:
        # A caller key wins; without one, identical arguments derive the same key.
        caller_key = any(name == "idempotency_key" for name, _ in sdk_args)
        sdk_args = [(name, value) for name, value in sdk_args if name != "idempotency_key"]
        call_args = [f"{name}={value}" for name, value in sdk_args]
        entries = ", ".join(f'"{name}": {value}' for name, value in sdk_args)
        lines.append(f"    same_arguments: dict[str, Any] = {{{entries}}}")
        derived = f'same_arguments_key("{idempotency_scope}", same_arguments)'
        call_args.append(f"idempotency_key={'idempotency_key or ' if caller_key else ''}{derived}")

    lines.append("    try:")
    lines.append(f"        response = client.{resource}.{sdk_method}({', '.join(call_args)})")
    lines.append("        return _format_response(response)")
    lines.append("    except Exception as e:")
    lines.append("        raise ToolError(f'Error: {e}') from e")

    return "\n".join(lines)


def declared_oauth_scopes(scopes: list[str], read_only: bool) -> list[str]:
    """The spec's x-oauth-scopes (any one of which reaches the operation), the one to declare first.

    A read declares a :read scope and a write a :write one, so ChatGPT asks for
    the narrowest permission the operation needs.
    """
    preferred = ":read" if read_only else ":write"
    declared = next((s for s in scopes if s.endswith(preferred)), scopes[0] if scopes else None)
    return [declared, *(s for s in scopes if s != declared)] if declared else []


def oauth_scope_table(operations: list[dict[str, Any]]) -> list[str]:
    scoped = sorted((op["tool_name"], op["oauth_scopes"]) for op in operations if op["oauth_scopes"])
    return [
        "",
        "",
        "# The OAuth scopes any one of which reaches each tool, from the spec's x-oauth-scopes;",
        "# the first is the one the tool declares (securitySchemes).",
        "TOOL_OAUTH_SCOPES: dict[str, tuple[str, ...]] = {",
        *(f'    "{name}": ({", ".join(repr(s) for s in scopes)},),' for name, scopes in scoped),
        "}",
    ]


def resource_group_table(operations: list[dict[str, Any]]) -> list[str]:
    grouped = sorted(
        (op["tool_name"], op["resource_group"])
        for op in operations
        if isinstance(op.get("resource_group"), str) and op["resource_group"]
    )
    reads = {op["tool_name"] for op in operations if op["group_reads"]}
    group_reads = sorted(name for name, _ in grouped if name in reads)
    return [
        "",
        "",
        "# The resource group each tool's operation sits in, from the spec's x-resource-group:",
        "# a credential with the group disabled (or read-only, for a write) is refused it.",
        "TOOL_RESOURCE_GROUPS: dict[str, str] = {",
        *(f'    "{name}": "{group}",' for name, group in grouped),
        "}",
        "",
        "",
        "# The grouped tools the API's group gate counts as reads (late.mcp.api_reads): a GET,",
        "# or a POST it lists as side-effect free. A credential that cannot write keeps these.",
        "TOOL_GROUP_READS: frozenset[str] = frozenset({",
        *(f'    "{name}",' for name in group_reads),
        "})",
    ]


def main() -> int:
    """Main entry point."""
    project_root = Path(__file__).parent.parent
    openapi_path = project_root / "openapi.yaml"

    if not openapi_path.exists():
        print(f"Error: OpenAPI spec not found at {openapi_path}")
        return 1

    with openapi_path.open() as f:
        spec = yaml.safe_load(f)

    # Collect operations
    operations = []

    # Track tool_names already emitted. Two different (path, method) pairs can
    # produce the same tool_name when their operationIds snake-case to the
    # same string, or when the spec has a duplicate operation. Either way,
    # emitting two @mcp.tool() functions with the same name causes an F811
    # redefinition lint failure, so we skip collisions with a warning.
    seen_tool_names: set[str] = set()

    for path, path_item in spec.get("paths", {}).items():
        for method, operation in path_item.items():
            if method not in ("get", "post", "put", "patch", "delete"):
                continue

            operation_id = operation.get("operationId")
            if not operation_id or operation_id in SKIP_OPERATIONS:
                continue

            tags = operation.get("tags", ["Other"])
            resource = TAG_TO_RESOURCE.get(tags[0], tags[0].lower().replace(" ", "_"))

            # Generate tool name from operationId
            sdk_method = camel_to_snake(operation_id)
            tool_name = f"{resource}_{sdk_method}"
            # Clean up redundant prefixes
            tool_name = re.sub(rf"^{resource}_{resource}_", f"{resource}_", tool_name)

            if tool_name in seen_tool_names:
                print(
                    f"Warning: duplicate MCP tool_name '{tool_name}' at "
                    f"{method.upper()} {path} (operationId={operation_id}); skipping.",
                    file=sys.stderr,
                )
                continue
            seen_tool_names.add(tool_name)

            summary = operation.get("summary", operation_id)
            read_only = method == "get" or operation_id in READ_ONLY_OPERATIONS
            operations.append({
                "tool_name": tool_name,
                "resource": resource,
                "sdk_method": sdk_method,
                "summary": summary,
                "description": AGENT_DESCRIPTIONS.get(operation_id, operation.get("description", "")),
                "platforms": operation.get("x-platforms", []),
                "read_only": read_only,
                "open_world": not read_only or operation_id in OPEN_WORLD_READ_OPERATIONS,
                "oauth_scopes": declared_oauth_scopes(operation.get("x-oauth-scopes") or [], read_only),
                "resource_group": operation.get("x-resource-group"),
                "group_reads": api_reads(method, path),
                # Human-readable title for the annotation. First line of the
                # OpenAPI summary, capped so it stays a short label.
                "title": summary.split("\n")[0].strip()[:80],
                "params": _with_number_ranges(
                    operation_id,
                    _with_agent_descriptions(
                        operation_id,
                        _with_agent_view(
                            operation_id,
                            _with_capped_counts(
                                operation_id,
                                _with_page_size(operation_id, _with_bounded_limit(operation_id, extract_parameters(operation, spec, path_item))),
                            ),
                        ),
                    ),
                ),
                "idempotency_scope": tool_name if operation_id in SAME_ARGUMENTS_IDEMPOTENT_OPERATIONS else None,
            })

    # The ChatGPT surface declares each listed tool's OAuth scope from this
    # table: a spec without any x-oauth-scopes (fetched before the API served
    # them) would empty it, so refuse to generate rather than ship that.
    if operations and not any(op["oauth_scopes"] for op in operations):
        print("Error: the spec carries no x-oauth-scopes; not regenerating.", file=sys.stderr)
        return 1

    # Generate output file
    lines = [
        '"""',
        "Auto-generated MCP tool handlers.",
        "",
        "DO NOT EDIT - Run `python scripts/generate_mcp_tools.py` to regenerate.",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        "import base64",
        "from typing import TYPE_CHECKING, Any, Literal",
        "",
        "from fastmcp.exceptions import ToolError",
        "from mcp.types import ToolAnnotations",
        "",
        "from late.client.binary_response import BinaryResponse",
        "",
        "from .binary_content import binary_tool_result",
        "from .idempotency import same_arguments_key",
        "from .response_format import format_payload",
        "",
        "if TYPE_CHECKING:",
        "    from fastmcp.tools import ToolResult",
        "",
        "",
        "def _decode_base64(value: str) -> bytes:",
        '    """Decode a base64 tool argument, accepting a data: URL."""',
        '    if value.startswith("data:") and "," in value:',
        '        value = value.split(",", 1)[1]',
        "    return base64.b64decode(value, validate=True)",
        "",
        "",
        "def _enum_str(value: Any) -> str:",
        '    """Extract string value from an enum or return as-is if already a string.',
        "",
        '    The auto-generated models use plain Enum classes (Platform5, etc.) whose',
        "    str() returns 'Platform5.TWITTER' instead of 'twitter'. This helper",
        '    normalises any enum value to its underlying string.',
        '    """',
        "    if value is None:",
        '        return ""',
        "    if isinstance(value, str):",
        "        return value",
        "    if hasattr(value, 'value'):",
        "        return str(value.value)",
        "    return str(value)",
        "",
        "",
        "def _format_response(response: Any) -> str | ToolResult:",
        '    """Format SDK response for MCP output."""',
        "    if response is None:",
        '        return "Success"',
        "    if isinstance(response, BinaryResponse):",
        "        # A file the API streamed as raw bytes (media, attachment, receipt).",
        "        return binary_tool_result(response)",
        "    if hasattr(response, '__dict__'):",
        "        # Handle response objects",
        "        if hasattr(response, 'posts') and response.posts:",
        "            posts = response.posts",
        '            lines = [f"Found {len(posts)} post(s):"]',
        "            for p in posts[:10]:",
        "                content = str(getattr(p, 'content', ''))[:50]",
        "                status = _enum_str(getattr(p, 'status', 'unknown'))",
        '                lines.append(f"- [{status}] {content}...")',
        '            return "\\n".join(lines)',
        "        if hasattr(response, 'accounts') and hasattr(response, 'stats'):",
        "            # Follower-stats: lossless structured output for the LLM. Must precede the",
        "            # generic 'accounts' branch (which would print only 'platform: username' and",
        "            # drop currentFollowers/growth and the daily series). 'stats' attr is unique",
        "            # to FollowerStatsResponse, so no other tool's response matches.",
        "            return format_payload(response)",
        "        if hasattr(response, 'accounts') and response.accounts:",
        "            accs = response.accounts",
        '            lines = [f"Found {len(accs)} account(s):"]',
        "            for a in accs[:10]:",
        "                platform = _enum_str(getattr(a, 'platform', '?'))",
        "                username = getattr(a, 'username', None) or getattr(a, 'displayName', '?')",
        '                lines.append(f"- {platform}: {username}")',
        '            return "\\n".join(lines)',
        "        if hasattr(response, 'profiles') and response.profiles:",
        "            profiles = response.profiles",
        '            lines = [f"Found {len(profiles)} profile(s):"]',
        "            for p in profiles[:10]:",
        "                name = getattr(p, 'name', 'Unnamed')",
        '                lines.append(f"- {name}")',
        '            return "\\n".join(lines)',
        "        if hasattr(response, 'post') and response.post:",
        "            p = response.post",
        '            return f"Post ID: {getattr(p, \'field_id\', \'N/A\')}\\nStatus: {_enum_str(getattr(p, \'status\', \'N/A\'))}"',
        "        if hasattr(response, 'profile') and response.profile:",
        "            p = response.profile",
        '            return f"Profile: {getattr(p, \'name\', \'N/A\')} (ID: {getattr(p, \'field_id\', \'N/A\')})"',
        "    return format_payload(response)",
        "",
        "",
        "def register_generated_tools(mcp, _get_client):",
        '    """Register all auto-generated tools with the MCP server."""',
    ]

    # Group by resource for organization
    by_resource: dict[str, list] = {}
    for op in operations:
        res = op["resource"]
        if res not in by_resource:
            by_resource[res] = []
        by_resource[res].append(op)

    # Generate handlers inside register function
    for resource, ops in sorted(by_resource.items()):
        lines.append("")
        lines.append(f"    # {resource.upper()}")

        for op in ops:
            handler = generate_tool_handler(
                op["tool_name"],
                op["resource"],
                op["sdk_method"],
                op["summary"],
                op["params"],
                op["read_only"],
                op["title"],
                op["description"],
                op["platforms"],
                op["idempotency_scope"],
                open_world=op["open_world"],
            )
            # Indent for being inside register function
            handler_lines = handler.split("\n")
            for hl in handler_lines:
                if hl.strip():
                    lines.append(f"    {hl}")
                else:
                    lines.append("")

    lines.extend(oauth_scope_table(operations))
    lines.extend(resource_group_table(operations))

    # Output
    output_file = project_root / "src" / "late" / "mcp" / "generated_tools.py"
    output_file.write_text("\n".join(lines) + "\n")

    print(f"Generated {output_file}")
    print(f"Total tools: {len(operations)}")
    print("\nTo use: import and call register_generated_tools(mcp, _get_client) in server.py")

    return 0


if __name__ == "__main__":
    sys.exit(main())
