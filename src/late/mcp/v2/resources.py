from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from fastmcp import FastMCP

OVERVIEW = """\
# Zernio API v2

Zernio publishes and schedules posts across 18 social and messaging platforms,
runs a unified inbox (WhatsApp Cloud API, iMessage, Instagram DMs, Messenger,
Telegram, X DMs, LINE, WeChat, and comments), reads and sends Gmail, Outlook
and IMAP email, runs white-label creator campaigns, reads cross-platform
analytics, and manages ads across 13 ad networks plus managed Google Ads
accounts (Ad Accounts by Zernio). This server calls API v2 at
https://api.zernio.com/v2 with your bearer.

## Tools

- The listed tools are the most used operations, named after their operationId
  in snake_case: list_accounts, list_profiles, list_posts, get_post,
  create_post, delete_post, list_conversations, list_conversation_messages,
  send_message, list_post_comments, create_comment_reply, get_post_metrics,
  get_account_metrics, create_media_upload, complete_media_upload, get_job,
  managed ad accounts (list_managed_businesses, create_managed_business,
  list_managed_ad_accounts, open_managed_ad_account, get_managed_ad_account,
  get_managed_ad_budget), creator campaigns (list_creator_campaigns,
  create_creator_campaign, invite_creator_campaign_participant), iMessage
  senders (list_imessage_senders, order_imessage_sender,
  create_imessage_opt_in_link), email (list_email_messages, get_email_message,
  send_email_message, reply_to_email_message), WhatsApp templates and
  broadcasts (list_whats_app_templates, create_whats_app_template,
  create_broadcast), and create_feedback.
- Every other operation: search_operations with a few words, then
  call_operation with the operationId and its arguments (path and query
  parameters by name, `body` for the JSON request body).
- docs_search searches the documentation, support_ask asks the paid Support
  Assistant (API key only), create_feedback reports a bug or a missing feature.

## How v2 answers

- Lists answer `{ data, pagination: { nextCursor, hasMore } }`: pass
  nextCursor as `cursor`, with the same filters, for the next page.
- Long work answers 202 with a job (for example create_post for a post due
  now): follow it with get_job.
- Writes that take idempotencyKey get one when you send none; send the same key
  to retry a write safely. The exception is starting an automation run: when its
  answer is lost, check the automation's runs before starting again.
- A field the operation does not know answers 400 `unknown_field`.

## Links

- Docs: https://docs.zernio.com
- API v2 spec: https://zernio.com/openapi-v2.json
- Migrating from v1: https://docs.zernio.com/resources/migrations/migrating-from-v1
- Limits: https://docs.zernio.com/guides/v2-limits
- Status: https://status.zernio.com
"""

_AUTHENTICATION = """\
# Authenticating to the Zernio API v2 MCP server

Every MCP request, including initialize, tools/list and resources, needs a
bearer. Health, OAuth discovery and server cards stay public. The server sends
your bearer to API v2 at https://api.zernio.com/v2, which takes the same API
keys and OAuth access tokens as v1.

1. **OAuth 2.0** (interactive clients: Claude, ChatGPT, Cursor): connect to
   `https://mcp.zernio.com/v2/mcp` and complete the flow its 401 challenge
   advertises. Dynamic client registration is open; PKCE is required.
2. **API key** (headless, CI): send `Authorization: Bearer YOUR_API_KEY`.
   Create a key at https://zernio.com/dashboard.

Each operation tool lists the OAuth scopes it needs in its securitySchemes,
from the spec's `x-oauth-scopes`: `:read` and `:write` scopes of posts,
accounts, analytics, messaging, ads, automations, calendar, files, commerce,
campaigns and money, plus `contacts:read`. Support runs (support_ask) need a
full-access API key; an OAuth token cannot use them.
"""

_RATE_LIMITS = """\
# Rate limits (API v2)

v1 and v2 calls draw from one per-minute budget, on a sliding one-minute
window:

- API key, workspace with 0 to 2 connected accounts: 60 units per minute
- API key, 3 to 2,000 connected accounts: 600 units per minute
- API key, 2,001 or more connected accounts: 1,200 units per minute
- OAuth access token: 600 units per minute per person
- Any key or token in a workspace without billing: 60 units per minute

Legacy plans and custom rates agreed with Zernio keep their own rate.

A call takes its operation's cost class weight: readById 1, list 2, search 5,
write 2, send 3, live 3, job 10. Every class but readById also caps how many
calls run at once per workspace owner. Each operation tool names its cost class,
and search_operations answers `costClass`. Analytics reads have extra limits
(a per-second burst, 300 calls per 30 seconds per analytics group, and a
compute budget).

Responses carry `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset`
(and v1's `X-RateLimit-*`). A refusal by Zernio answers 429 `rate_limited`
with `Retry-After` and `details.scope` naming the limit: wait `Retry-After`,
then retry the same call. This server retries such a 429 itself, up to twice,
when `Retry-After` is 10 seconds or less. A 429 without `details.scope` is the
platform's own limit and can follow part of a write: read what exists before
retrying.

Details: https://docs.zernio.com/guides/v2-limits
"""

_RESOURCES = (
    (
        "zernio://docs/overview",
        "Zernio API v2 overview",
        "What the Zernio API v2 does, how its tools are named and how it answers.",
        OVERVIEW,
    ),
    (
        "zernio://docs/authentication",
        "Authentication guide",
        "How to authenticate: OAuth for interactive clients, API keys for headless use, and the scopes each tool needs.",
        _AUTHENTICATION,
    ),
    (
        "zernio://docs/rate-limits",
        "Rate limits",
        "The per-minute budget, cost classes and how a 429 answers on API v2.",
        _RATE_LIMITS,
    ),
)


def register_resources(server: FastMCP) -> None:
    for uri, name, description, text in _RESOURCES:
        server.resource(
            uri, name=name, description=description, mime_type="text/markdown"
        )(_constant(text))


def _constant(text: str) -> Callable[[], str]:
    def read() -> str:
        return text

    return read
