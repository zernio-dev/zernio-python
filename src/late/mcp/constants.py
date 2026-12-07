"""Constants for Zernio MCP HTTP server."""

import os

# Server information
SERVICE_NAME = "Zernio MCP Server"
SERVICE_VERSION = "1.2.9"
# Streamable HTTP is the only transport (single endpoint, request/response
# with optional chunked streaming — no long-idle connection for proxies or
# bridges like mcp-remote to kill). The legacy SSE transport is retired.
TRANSPORT_TYPE = "streamable-http"

# Default server configuration
DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 8080

# Environment variable names
ENV_HOST = "HOST"
ENV_PORT = "PORT"

# Endpoints
ENDPOINT_ROOT = "/"
ENDPOINT_HEALTH = "/health"
ENDPOINT_MCP = "/mcp"
# The retired SSE transport's paths. /sse serves Streamable HTTP for clients
# that saved the old URL; the SSE handshake and /messages/ answer 410.
ENDPOINT_SSE = "/sse"
ENDPOINT_MESSAGES = "/messages/"
# ChatGPT plugin surface (late.mcp.chatgpt_server): a curated tool set on its
# own Streamable HTTP endpoint. OpenAI freezes the origin of a published
# plugin, so this path is the permanent address of the listing.
ENDPOINT_CHATGPT = "/chatgpt"
ENDPOINT_V2_MCP = "/v2/mcp"
ENDPOINT_V2_CHATGPT = "/v2/chatgpt"
# OpenAI plugin domain verification: the portal issues one token per plugin
# and expects it as the bare body of this path on the MCP host.
ENDPOINT_OPENAI_APPS_CHALLENGE = "/.well-known/openai-apps-challenge"
OPENAI_APPS_CHALLENGE_TOKEN = os.getenv("OPENAI_APPS_CHALLENGE_TOKEN", "j_VHjxLGc6YGRVi1l8-L48C1espKIwoA9jCbPopWUH4")
# Muse (Meta) connector platform server verification: the portal issues one
# hex token per challenge and fetches /.well-known/muse-challenge/<token>,
# expecting the plain-text body "muse-challenge=<token>" with HTTP 200.
ENDPOINT_MUSE_CHALLENGE = "/.well-known/muse-challenge/{token}"
MUSE_CHALLENGE_TOKEN = os.getenv(
    "MUSE_CHALLENGE_TOKEN",
    "d86b1ebf67cc8cb2fbfaa00176ba2981b871f8dddd03c3ac70593b969455f8ea",
)
# Google Connected Apps Platform (Gemini) domain verification: Google Connected
# Console issues a JSON challenge token file that must be served verbatim at
# this path on the MCP server's domain, with HTTP 200 and no redirects. Set the
# env var to the exact file body the console shows; unset answers 404.
ENDPOINT_GOOGLE_CONNECTED_APPS = "/.well-known/google-connected-apps"
GOOGLE_CONNECTED_APPS_CHALLENGE = os.getenv("GOOGLE_CONNECTED_APPS_CHALLENGE", "")

# --- OAuth 2.0 protected-resource discovery (RFC 9728 / MCP authorization spec) ---
# This MCP server is a *resource server*: it does not mint tokens, it accepts
# bearer tokens issued by the Zernio authorization server at zernio.com (and
# also accepts plain Zernio API keys — see verify_late_api_key). A spec-
# compliant client (e.g. Claude's connector) handed only the /mcp URL discovers
# the authorization server by:
#   1. reading the `resource_metadata` parameter on the 401 WWW-Authenticate
#      challenge (emitted by FastMCP's RemoteAuthProvider), or
#   2. fetching the path-inserted discovery document that FastMCP serves at
#      /.well-known/oauth-protected-resource/mcp on THIS origin.
# The pre-FastMCP server served the document at the root well-known path below;
# it is kept as a permanent redirect to the canonical document so clients still
# holding the old URL keep working (see http_server).
ENDPOINT_OAUTH_PROTECTED_RESOURCE = "/.well-known/oauth-protected-resource"

# Public URL of this MCP server — the OAuth `resource` identifier. Must be the
# canonical URL clients actually connect to; per RFC 8707/9728 strict clients
# reject metadata whose `resource` doesn't match the server they're talking to.
# Overridable for non-prod deployments (e.g. a Railway preview URL).
MCP_PUBLIC_URL = os.getenv("MCP_PUBLIC_URL", "https://mcp.zernio.com")

# The Zernio authorization server that issues OAuth tokens for this resource.
OAUTH_AUTHORIZATION_SERVER = "https://zernio.com"

# RFC 8414 authorization-server metadata path. Clients that skip RFC 9728 and
# look for it at the domain root of the MCP URL (HubSpot's MCP connector does:
# it fetches https://mcp.zernio.com/.well-known/oauth-authorization-server)
# get the authorization server's document relayed verbatim from this origin.
ENDPOINT_OAUTH_AUTHORIZATION_SERVER = "/.well-known/oauth-authorization-server"
OAUTH_AUTHORIZATION_SERVER_METADATA_URL = (
    f"{OAUTH_AUTHORIZATION_SERVER}{ENDPOINT_OAUTH_AUTHORIZATION_SERVER}"
)

# OAuth scopes advertised in protected-resource metadata. Mirrors the set the
# authorization server defines at zernio.com/.well-known/oauth-authorization-server
# (kept in sync with libs/oauth/scopes.ts in the main app). Clients such as
# ChatGPT and Cursor request exactly these scopes, and the API refuses a route
# whose scope the token lacks, so a scope missing here is a route no MCP user
# can reach.
OAUTH_SCOPES = [
    "posts:read",
    "posts:write",
    "accounts:read",
    "accounts:write",
    "analytics:read",
    "ads:write",
    "messaging:write",
    "automations:write",
    "commerce:write",
    "calendar:write",
    "files:write",
    "campaigns:write",
    "money:write",
    "ads:read",
    "contacts:read",
    "messaging:read",
    "commerce:read",
    "calendar:read",
    "files:read",
    "campaigns:read",
    "money:read",
    "automations:read",
    "analytics:write",
]

# Documentation
DOCS_URL = "https://docs.zernio.com"
