# MCP Server (Claude Desktop Integration)

## API v2 (`/v2/mcp`)

For a new connection, add `https://mcp.zernio.com/v2/mcp` as a remote connector and sign in. Ask for a list of connected accounts to check the connection. See the [HTTP guide](HTTP_DEPLOYMENT.md) for client examples.

`https://mcp.zernio.com/v2/mcp` serves the Zernio API v2 (`https://api.zernio.com/v2`) with the same sign-in as `/mcp` (an API key or a Zernio OAuth access token as the bearer).

- `tools/list` holds 42 pinned operations (posts, profiles, accounts, conversations, comments, metrics, jobs, media, upload links, managed ad accounts, creator campaigns, iMessage, email, WhatsApp templates and broadcasts, feedback) named after their operationId in snake_case, plus `search_operations` and `call_operation`.
- `search_operations(query)` searches the live catalog (`GET /v2/operations?q=`) and answers operationId, method, path, summary and cost class.
- `call_operation(operation_id, arguments)` runs any operation: `arguments` holds the path and query parameters by name and `body` for the JSON body. Arguments are checked against the operation's full schema before anything is sent; a refusal names each failing field and lists the top-level arguments. `create_post` lists a short destination shape (platform and accountId) and still checks the full one.
- Writes that need an `Idempotency-Key` get a generated one unless `idempotencyKey` is passed; pass the same key to retry safely. The exception is starting an automation run: when its answer is lost, check the automation's runs before starting again.
- An operation that starts background work answers its job at once (from the body, or from the `Location` header when the body is the resource); follow it with `get_job`. A staged ad change answers the change itself.
- Pinned list tools send `limit` 20 (`list_posts`, `list_conversations`, `list_commented_posts`, `get_post_metrics`, `list_managed_ad_accounts`, `list_creator_campaigns`, `list_email_messages`) or 25 (`list_profiles`, `list_accounts`, `list_conversation_messages`, `list_post_comments`, `get_account_metrics`, `get_job_result`, `list_whats_app_templates`) when the agent passes none; a `limit` the agent passes is sent as given. `call_operation` sends only what the agent passes, so it answers the API's default page size (50 rows for most lists).
- `list_conversation_messages`, `list_post_comments`, `list_commented_posts` and `get_post_metrics` answer a slim view by default: ids, text, author, times, status and counts, with true-only flags kept only when true, at most 3 replies per comment with `repliesHasMore: true` when more exist, the Bluesky `cid`, `likeUri`, `rootUri` and `rootCid`, commented post content cut at 280 characters (`contentTruncated: true`), and no post media URLs, commented post pictures or post sync details. `view: "full"` answers every field, any other `view` is refused, and `view` is never sent to the API. `call_operation` always answers the full response.
- `?tools=` on the URL lists the named operations instead of the 42 pinned ones, each as its own tool with its input schema and annotations, plus `search_operations` and `call_operation`, e.g. `https://mcp.zernio.com/v2/mcp?tools=listAdAccounts,listAdAccountCampaigns`. Names are operationIds, their snake_case tool names or the help tools (`docs_search`, `zernio_overview`, `support_ask`), at most 50. An unknown name, a name past the 50th or an operation the sign-in cannot call is left out and named in the instructions the server answers at `initialize`; the session never fails on it. `?tools=all` lists every operation, paginated. Annotations: GET and validations are read-only and idempotent; every other operation is destructive, idempotent only for PUT and DELETE whose cost class is not `send` or `job`. HubSpot's agents app keeps its own tool set whatever the URL asks.
- Results carry `structuredContent` with the answer as a JSON object, and the same JSON as text. Answers that are not objects come as `{"result": ...}`, and an answer cut to fit 80,000 characters carries `_truncated`. A failure is `isError: true` with the error envelope as `structuredContent`: `status`, `code`, `type`, `message`, `param`, `issues`, `accepted`, `details`, `requestId`, `retryable`, `docUrl` and `next`, each only when present. The error text is that same flat object (it used to nest the fields under `error`, on `/v2/chatgpt` too). Arguments that do not match answer `code: invalid_arguments` with `issues` (and, from `call_operation`, the operation's top-level `arguments`); an unknown operationId answers `code: unknown_operation`; a lost connection answers `api_unreachable` or `answer_lost` with `retryable`; other failures answer `code: tool_failed`. `docs_search` and `zernio_overview` answer text only. `/v2/chatgpt` keeps text-only results.
- With `ZERNIO_MCP_APPS` on, `/v2/mcp` also lists the MCP App with the same tool names as `/mcp`: `zernio_open_app` and the `show_*` widgets open `ui://zernio/api-v2/app.html` (built with `npm run build:v2` in `apps-src/`), and the app-only `ui_*` tools behind its buttons (`ui_send_message`, `ui_reconnect_account`, `ui_dismiss_ads_alert`, `ui_publish_post`, `ui_retry_post`, `ui_reply_to_comment`) are hidden from the model. They call v2 operations and send their own page sizes: account health, accounts and ad accounts are read up to a cap (100, 100 and 25), and the widget's text says when more exist. `?tools=` takes their names too: naming `zernio_open_app` or a `show_*` widget also lists the `ui_*` tools behind its buttons, and the hints for an unknown tool name never suggest a `ui_*` tool. A widget answers its screen as `structuredContent` (`view`, `data`, `args`) with a short summary as text, not the same JSON; `ui_publish_post` and `ui_retry_post` answer text only.

The server reads the spec from `ZERNIO_V2_SPEC_URL` (default `https://zernio.com/openapi-v2.json`) at start and falls back to the snapshot in the package; `ZERNIO_V2_API_URL` overrides the API base URL.

## Legacy v1 server and local setup

### Local setup (v1)

### 1. Install uv (package manager)

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Add to Claude Desktop config

Open the config file:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

Add this configuration:

```json
{
  "mcpServers": {
    "late": {
      "command": "uvx",
      "args": ["--from", "zernio-sdk[mcp]", "late-mcp"],
      "env": {
        "LATE_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

> Get your API key at [zernio.com/dashboard/api-keys](https://zernio.com/dashboard/api-keys)

No account or key yet? Start the server without one and ask Claude to sign you up. `auth_start_signup` gives Claude a link to show you. You sign up or log in and click Authorize, and `auth_wait_for_signup` receives the key, which the server uses for the rest of the session. Save the key in the `env` block above so the next session has it. This works on the local server only. The flow is described at [docs.zernio.com/guides/agent-sign-up](https://docs.zernio.com/guides/agent-sign-up).

### 3. Restart Claude Desktop

Done! Ask Claude things like:
- *"Post 'Hello world!' to Twitter"*
- *"Schedule a LinkedIn post for tomorrow at 9am"*
- *"Show my connected accounts"*

## Alternative: Using pip

If you prefer pip over uvx:

```bash
pip install "zernio-sdk[mcp]"
```

```json
{
  "mcpServers": {
    "late": {
      "command": "python",
      "args": ["-m", "late.mcp"],
      "env": {
        "LATE_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

## Uploading Media

Since Claude can't access local files, use the browser upload flow:

1. Ask Claude: *"I want to post an image to Instagram"*
2. Claude gives you an upload link -> open it in your browser
3. Upload your file and tell Claude *"done"*
4. Claude creates the post with your media

## Legacy v1 commands

| Command | Description |
|---------|-------------|
| `accounts_list` | Show connected social accounts |
| `posts_create` | Create scheduled, immediate, or draft post |
| `posts_publish_now` | Publish immediately |
| `posts_cross_post` | Post to multiple platforms |
| `posts_list` | Show your posts |
| `posts_retry` | Retry a failed post |
| `media_generate_upload_link` | Get link to upload media |

These core commands are always visible. The full Zernio API catalog (~400 tools) is reachable on demand through tool search: `search_tools` finds a capability by description and `call_tool` invokes it — and every underlying tool also stays directly callable by name. An unknown tool name returns the closest real tools instead of a bare error, and `call_tool` asked to run `search_tools` runs the search.

### Choosing which tools are listed

Integrations that run their own tool discovery can replace the default listing with `?tools=` on the server URL (Streamable HTTP):

| URL | `tools/list` returns |
|-----|----------------------|
| `https://mcp.zernio.com/mcp` | The core tools plus `search_tools` / `call_tool` |
| `https://mcp.zernio.com/mcp?tools=posts_create,ad_campaigns_get_ad_tree` | Exactly those tools, with their full definitions |
| `https://mcp.zernio.com/mcp?tools=all` | Every tool, paginated: follow `nextCursor` |

An unknown name in `?tools=` makes `tools/list` fail with the closest real names, so a renamed or removed tool shows up when the client loads its tools rather than mid-conversation. The selection only shapes the listing: every tool stays callable by name.

`feedback_submit_feedback` is always visible too: agents report bugs, missing features and documentation gaps with it. Reports filed through the MCP server are labelled `zernio-mcp` plus the client's user agent, so triage can tell them apart from direct API reports.

## Legacy remote access (HTTP)

The remote MCP server speaks **Streamable HTTP** (`POST /mcp`), the modern single-endpoint transport supported by all current MCP clients. It survives idle timeouts on proxies and bridges like `mcp-remote`. The legacy SSE transport is retired: `GET /sse` answers 410 with the `/mcp` URL, and `/sse` serves Streamable HTTP for clients that saved the old URL.

For deployment and client setup, see the [HTTP Deployment Guide](HTTP_DEPLOYMENT.md).
