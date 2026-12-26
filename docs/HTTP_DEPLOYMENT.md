# HTTP Deployment Guide

## Overview

The Zernio MCP server can be deployed over HTTP, allowing remote access from any MCP client. Each user provides their own Zernio API key when connecting.

For API v2, use **Streamable HTTP** (`POST /v2/mcp`), the modern MCP transport supported by all current clients. Each request/response is self-contained (with optional chunked streaming), so it survives proxies and bridges that drop idle connections. The legacy SSE transport (`GET /sse` + `POST /messages/`) is retired and answers 410 with the `/mcp` URL. `/sse` still serves Streamable HTTP, so clients that saved the old URL and speak Streamable HTTP there keep working.

## Quick Start

### Local Testing

1. Install dependencies:
```bash
uv sync --extra mcp
```

2. Run HTTP server:
```bash
uv run zernio-mcp-http
```

3. Test the server:
```bash
# Health check (no auth needed)
curl http://localhost:8080/health

# Server info (no auth needed)
curl http://localhost:8080/

# Streamable HTTP endpoint (requires your Zernio API key)
curl -H "Authorization: Bearer your_zernio_api_key" \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -X POST http://localhost:8080/v2/mcp \
     -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'
```

## Railway Deployment

### Using Dockerfile

1. Push code to GitHub
2. Create new Railway project from repo
3. Railway builds the `Dockerfile` and deploys
4. No environment variables needed! (users provide their own API keys)

### Deploy configuration

The service's deploy settings live in [`.railway/railway.ts`](../.railway/railway.ts) (Railway [Infrastructure as Code](https://docs.railway.com/infrastructure-as-code)). It replaces `railway.toml`, which Railway stops reading on 2026-12-01. It sets the Dockerfile build, the `/health` check (100 s timeout), restart on failure (3 retries), one replica in `us-west2`, the GitHub repo and branch each environment deploys from, and the `mcp.zernio.com` domain in production. It sets no start command, so the `Dockerfile` `CMD` starts the server; do not add one. Variables are declared with `preserve()`, so their values stay managed in Railway.

Railway does not read this file at deploy time. A change only takes effect once it is applied with the Railway CLI, once per environment. The root `package.json` pins the CLI and the `railway` package the file imports (Node 22 or newer):

```bash
npm ci
npx railway login
npx railway link           # pick project zernio-mcp and the environment
npm run railway:plan       # preview only
npm run railway:apply
```

### Environment Variables

The server doesn't require any environment variables. Users authenticate by providing their Zernio API key when connecting.

Optional variables:
- `HOST` (default: 0.0.0.0)
- `PORT` (default: 8080, Railway sets this automatically)
- `MCP_PUBLIC_URL` (default: https://mcp.zernio.com) is the server's canonical public URL, used as the OAuth resource identifier in the discovery metadata. Set it for non-prod deployments (e.g. a Railway preview URL).
- `MCP_ALLOWED_ORIGINS` — comma-separated hostnames appended to the browser Origin allowlist (DNS-rebinding protection).
- `SENTRY_DSN` — sends one transaction per tool call (`tools/call <tool>`) and unexpected errors to Sentry. Unset, nothing is sent.
- `SENTRY_TRACES_SAMPLE_RATE` (default: 1.0) — share of tool calls traced in Sentry.
- `AXIOM_TOKEN` and `AXIOM_DATASET` — with both set, every `mcp_tool_call` line below is also sent to that Axiom dataset, in batches every 5 s from a background thread, with `release` (commit), `environment` and `worker` (process id) added. Unset, nothing is sent. The token needs ingest permission on that dataset only. A failed batch is dropped and logged, never retried, and never slows a tool call; when more than 20,000 lines wait, new ones are dropped and counted in an `mcp_axiom_dropped` event.
- `WEB_CONCURRENCY` (default: 1) — number of server processes. One process uses one CPU core at most. Above 1, `/health` returns 503 until every process is up.

## Logging

Writing to stdout or stderr can block when the platform's log collector falls behind, and a blocked write on the event loop stops every request. The HTTP server therefore writes all logs from a background thread through a bounded queue. If the stream stays blocked the queue fills up, further records are dropped and counted, and a `Dropped N log records` line appears once the stream recovers. On SIGTERM or SIGINT the server waits up to 2 seconds for queued logs before exiting. Client disconnects are not logged as errors.

## Tool call logs

Every tool call on the HTTP server prints one JSON line to stdout, whatever `SENTRY_DSN` says, with `event: "mcp_tool_call"`, `surface`, `tool`, `via` (`direct` or `call_tool`), `duration_ms`, `outcome` (`ok`, `rejected`, `cancelled` or `error`), `error_type`, `status_code`, `error_code`, `error_param` and `error_platform` (the API's machine-readable error `code`, the `param` it rejected and the `platform`, when it sent them as short identifiers), `caller` (the first 12 characters of the SHA-256 of the bearer) and, on calls that return, `result_chars` (characters of text sent back to the agent). Arguments, results and tokens are never logged. A tool reached through `call_tool` logs one line under its own name with `via: "call_tool"`; `call_tool` logs a line of its own only when it fails before dispatching. The Sentry transaction per tool call follows the same rule and carries the tags `mcp.tool`, `mcp.via`, `mcp.caller`, `mcp.outcome` and `mcp.surface`, plus the span attribute `mcp.tool.result.chars` (same value as `result_chars`).

## Connecting Clients

### Claude Code CLI (recommended: Streamable HTTP)

```bash
# Add the MCP server using the modern Streamable HTTP transport
claude mcp add --transport http zernio https://your-app.railway.app/v2/mcp \
  --header "Authorization: Bearer your_zernio_api_key_here"
```

Configuration in MCP settings:
```json
{
  "zernio": {
    "url": "https://your-app.railway.app/v2/mcp",
    "headers": {
      "Authorization": "Bearer your_zernio_api_key_here"
    }
  }
}
```

### Python Client (Streamable HTTP)

Install `pip install "zernio-sdk[mcp]"` on Python 3.11 or later and set `ZERNIO_API_KEY`. This example lists the hosted server's tools. For your own deployment, replace the URL with your server's `/v2/mcp` URL.

```python
import asyncio
import os

from fastmcp import Client
from fastmcp.client.transports import StreamableHttpTransport


async def main():
    transport = StreamableHttpTransport(
        "https://mcp.zernio.com/v2/mcp",
        headers={"Authorization": f"Bearer {os.environ['ZERNIO_API_KEY']}"},
    )
    async with Client(transport) as client:
        for tool in await client.list_tools():
            print(tool.name)


asyncio.run(main())
```

## Authentication

Each user must provide their own Zernio API key when connecting using the standard HTTP Authorization header:

```
Authorization: Bearer YOUR_ZERNIO_API_KEY
```

Example (Streamable HTTP):
```bash
curl -H "Authorization: Bearer sk_your_api_key_here" \
     -H "Content-Type: application/json" \
     -H "Accept: application/json, text/event-stream" \
     -X POST https://your-app.railway.app/v2/mcp \
     -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

The server validates the API key by making a test request to the Zernio API. If valid, the request is processed and the API key is used for all operations within that request.

The server is an OAuth 2.0 **resource server** (FastMCP's resource-server model): both plain Zernio API keys and OAuth access tokens issued by zernio.com are accepted as the bearer. Clients without a token (e.g. Claude's connector) receive a `401` whose `WWW-Authenticate` challenge points at the RFC 9728 discovery document at `/.well-known/oauth-protected-resource/v2/mcp` for v2 or `/.well-known/oauth-protected-resource/mcp` for v1, from which they discover the zernio.com authorization server and run the OAuth flow. The pre-FastMCP discovery path (`/.well-known/oauth-protected-resource`) permanently redirects to the canonical document, so clients holding the old URL keep working.

## Security

- Each user's bearer (API key or OAuth token) is validated against the Zernio API on every request
- The validated bearer is scoped to its request via FastMCP's access-token context (Streamable HTTP runs in stateless mode, so credentials never leak across requests)
- No shared credentials or server-wide API keys
- Browser requests are checked against an Origin allowlist for DNS-rebinding protection (extend with `MCP_ALLOWED_ORIGINS`)
- Health check, server info, and OAuth discovery endpoints are public (no auth required)
- The MCP endpoints (`/v2/mcp` and `/v2/chatgpt` for API v2, plus legacy `/mcp`, `/sse` and `/chatgpt`) require authentication

## Get Your Zernio API Key

Visit https://zernio.com to sign up and get your API key.
