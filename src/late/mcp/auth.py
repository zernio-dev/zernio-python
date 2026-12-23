"""Authentication module for Zernio MCP HTTP server."""

import asyncio
import hashlib
import logging
import os
import threading
import time
from collections import OrderedDict
from collections.abc import Mapping
from enum import Enum
from urllib.parse import urlparse

import httpx
from fastmcp.server.auth import AccessToken, RemoteAuthProvider, TokenVerifier
from starlette.authentication import AuthenticationError
from starlette.requests import Request

from late.mcp.constants import (
    DOCS_URL,
    MCP_PUBLIC_URL,
    OAUTH_AUTHORIZATION_SERVER,
    OAUTH_SCOPES,
    SERVICE_NAME,
)
from late.mcp.user_agent import mcp_user_agent

# Origin allowlist for DNS-rebinding protection (MCP spec / Anthropic Connectors
# Directory requirement). Matched as exact host or subdomain suffix. Extend at
# runtime with MCP_ALLOWED_ORIGINS (comma-separated hostnames).
_DEFAULT_ALLOWED_ORIGIN_SUFFIXES = (
    "claude.ai",
    "claude.com",
    "anthropic.com",
    "chatgpt.com",
    "openai.com",
    "shell.shopify.com",
    "shell.app",
    "localhost",
    "127.0.0.1",
)


def _allowed_origin_suffixes() -> tuple[str, ...]:
    """Return the configured Origin allowlist (defaults + MCP_ALLOWED_ORIGINS)."""
    extra = os.getenv("MCP_ALLOWED_ORIGINS", "")
    extras = tuple(h.strip().lower() for h in extra.split(",") if h.strip())
    return _DEFAULT_ALLOWED_ORIGIN_SUFFIXES + extras


def is_allowed_origin(request: Request) -> bool:
    """Validate the request's Origin header to prevent DNS-rebinding attacks.

    The threat is a malicious web page in a browser scripting requests to the
    MCP server; browsers always attach an Origin header to such cross-site
    requests. Non-browser callers (native MCP clients, mcp-remote, and
    server-to-server callers like Anthropic's connector backend) send no Origin
    and are allowed through — they can't be driven by a hostile web page.

    Returns True when there is no Origin header or when the Origin host matches
    an allowlisted domain (exact or subdomain); False for a present but
    unrecognised browser Origin.
    """
    origin = request.headers.get("Origin")
    if not origin:
        return True
    host = (urlparse(origin).hostname or "").lower()
    if not host:
        return False
    return any(host == s or host.endswith("." + s) for s in _allowed_origin_suffixes())


logger = logging.getLogger(__name__)

# /v1/auth/verify authenticates and returns, nothing else. The old target,
# /v1/accounts, answered the same question by running a full account listing
# (team resolution, ads status, counts): during the 2026-08-03 API degradation
# 29% of those calls crossed the timeout below, and every one of them reached a
# user as "your token is invalid, clear it and re-register". Overridable so a
# bad endpoint is an env-var flip on Railway, not a redeploy.
_VERIFY_URL = os.getenv("MCP_VERIFY_URL", "https://zernio.com/api/v1/auth/verify")
# Generous because a slow answer is still an answer: only an exception here
# costs the caller its verdict.
_VERIFY_TIMEOUT = 10.0
# What the credential may reach (its resource groups, late.mcp.token_access)
# comes from the v2 verify answer's `access`, asked alongside the v1 verify and
# on the same cadence. It only narrows tools/list: any error, a slow answer or a
# missing field lists every tool, and it never decides or delays auth beyond
# _ACCESS_WAIT_SECONDS.
# A verify URL pointed elsewhere (staging, local) without an access URL turns
# the lookup off rather than send the bearer to production.
_ACCESS_URL: str | None = os.getenv("MCP_ACCESS_URL") or (
    None if os.getenv("MCP_VERIFY_URL") else "https://api.zernio.com/v2/auth/verify"
)
if _ACCESS_URL is None:
    logger.warning(
        "MCP_VERIFY_URL is set without MCP_ACCESS_URL: tools are not narrowed to a "
        "credential's resource groups"
    )
_ACCESS_TIMEOUT = 5.0
# How long a fresh verification waits for the access answer once the v1 verify
# has answered; a later answer is still cached for the next request.
_ACCESS_WAIT_SECONDS = 1.0

# Positive-only verification cache: sha256(token) -> monotonic timestamp of the
# last upstream confirmation. Positives only, so an attacker cannot grow it by
# spraying invalid bearers. LRU-capped anyway: the container is long-lived.
# Per process on purpose: Railway runs one uvicorn worker (Dockerfile CMD, no
# --workers), and a shared store would put a new dependency in front of auth,
# which is how you rebuild this same outage.
_VERIFIED_AT: OrderedDict[str, float] = OrderedDict()
_VERIFIED_CACHE_LOCK = threading.Lock()
_VERIFIED_CACHE_MAX = 10_000
# sha256(token) -> what the verify answer said about the credential: the Zernio
# user id and, for an OAuth token, its granted scope and OAuth client. Kept so a grant served
# from cache still says whose token it is and what it may reach.
_IDENTITY_BY_TOKEN: OrderedDict[str, dict[str, str]] = OrderedDict()
# sha256(token) -> the access claims of its last v2 verify answer (see _ACCESS_URL).
_ACCESS_BY_TOKEN: OrderedDict[str, dict[str, str]] = OrderedDict()
# sha256(token) -> its access lookup still running: held so it is not collected
# mid-run, and cancelled when the token is forgotten.
_ACCESS_LOOKUPS: dict[str, "asyncio.Task[None]"] = {}
# How long a confirmed answer stands before the next request asks upstream
# again. An API key is revoked by hand in the dashboard and an MCP session
# re-presents it for hours, so 10 minutes of reuse is the right trade. An
# OAuth access token can be revoked by the client (RFC 7009, /api/oauth/revoke)
# and the user expects that to land at once, so it is re-asked every minute:
# a revoked token keeps working here for at most this long.
_FRESH_TTL_SECONDS = 600.0
_OAUTH_FRESH_TTL_SECONDS = 60.0
# Prefix the Zernio authorization server gives every OAuth access token
# (Schedule-Posts-API app/api/oauth/token/route.ts generateToken("late_at_")).
_OAUTH_ACCESS_TOKEN_PREFIX = "late_at_"
_VERIFY_KEEPALIVE_SECONDS = 60.0
_IN_FLIGHT: dict[str, "asyncio.Task[Verification]"] = {}
# Only used when upstream could not answer. Blast radius is bounded to
# nothing: the MCP stores no data and every tool call re-presents the same
# key to the same API, so a revoked key honoured here still cannot read or
# write anything.
_GRACE_TTL_SECONDS = 3600.0


class Verification(Enum):
    """Upstream's verdict on a bearer token.

    Three-valued on purpose: the incident this replaces collapsed every
    non-200 into False, so 402, 429, 5xx and timeouts all reached the user as
    "your token is invalid, clear it and re-register".
    """

    VALID = "valid"
    INVALID = "invalid"
    UNKNOWN = "unknown"


def _classify(status_code: int) -> Verification:
    """Map an upstream status to a verdict about the TOKEN, not the request.

    401/403 are the only statuses that say anything about token validity.
    402 and 429 are emitted only after the API has already resolved the key
    to a principal (Schedule-Posts-API libs/api-auth.ts:829 "Valid
    credential, but the billing owner is payment-suspended. 402 (not 401) so
    integrators can tell 'fix your card' apart from 'bad key'", and
    authenticateWithRateLimit at :665 rate-limits only after authenticate()
    succeeds), so both PROVE the key is good. Billing and limits are
    enforced per call by the endpoint that owns them. Everything else tells
    us nothing and must not be reported as an auth failure.
    """
    if status_code == 200:
        return Verification.VALID
    if status_code in (401, 403):
        return Verification.INVALID
    if status_code in (402, 429):
        return Verification.VALID
    return Verification.UNKNOWN


def _fresh_ttl(token: str) -> float:
    if token.startswith(_OAUTH_ACCESS_TOKEN_PREFIX):
        return _OAUTH_FRESH_TTL_SECONDS
    return _FRESH_TTL_SECONDS


def token_cache_key(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _remember(token_key: str, now: float) -> None:
    with _VERIFIED_CACHE_LOCK:
        _VERIFIED_AT[token_key] = now
        _VERIFIED_AT.move_to_end(token_key)
        while len(_VERIFIED_AT) > _VERIFIED_CACHE_MAX:
            _VERIFIED_AT.popitem(last=False)


def _touch(token_key: str) -> None:
    with _VERIFIED_CACHE_LOCK:
        if token_key in _VERIFIED_AT:
            _VERIFIED_AT.move_to_end(token_key)
        if token_key in _IDENTITY_BY_TOKEN:
            _IDENTITY_BY_TOKEN.move_to_end(token_key)
        if token_key in _ACCESS_BY_TOKEN:
            _ACCESS_BY_TOKEN.move_to_end(token_key)


def _forget(token_key: str) -> None:
    with _VERIFIED_CACHE_LOCK:
        _VERIFIED_AT.pop(token_key, None)
        _IDENTITY_BY_TOKEN.pop(token_key, None)
        _ACCESS_BY_TOKEN.pop(token_key, None)
        lookup = _ACCESS_LOOKUPS.pop(token_key, None)
    if lookup is not None:
        lookup.cancel()


def _remember_identity(token_key: str, identity: dict[str, str]) -> None:
    with _VERIFIED_CACHE_LOCK:
        _IDENTITY_BY_TOKEN[token_key] = identity
        _IDENTITY_BY_TOKEN.move_to_end(token_key)
        while len(_IDENTITY_BY_TOKEN) > _VERIFIED_CACHE_MAX:
            _IDENTITY_BY_TOKEN.popitem(last=False)


def _remember_access(token_key: str, access: dict[str, str]) -> None:
    with _VERIFIED_CACHE_LOCK:
        if not access:
            _ACCESS_BY_TOKEN.pop(token_key, None)
            return
        _ACCESS_BY_TOKEN[token_key] = access
        _ACCESS_BY_TOKEN.move_to_end(token_key)
        while len(_ACCESS_BY_TOKEN) > _VERIFIED_CACHE_MAX:
            _ACCESS_BY_TOKEN.popitem(last=False)


# Grant claims for what the credential may reach (late.mcp.token_access), from
# the v2 verify answer's `access`: group lists space-joined, flags "1" or "0".
# Absent when the answer does not carry them, which lists every tool as before.
DISABLED_GROUPS_CLAIM = "disabled_groups"
READ_ONLY_GROUPS_CLAIM = "read_only_groups"
READ_ONLY_CLAIM = "read_only"
RESTRICTED_CLAIM = "restricted"


def _group_list(value: object) -> str | None:
    if not isinstance(value, list):
        return None
    return " ".join(g for g in value if isinstance(g, str) and g and " " not in g)


def _flag(value: object) -> str | None:
    return ("1" if value else "0") if isinstance(value, bool) else None


def access_claims(access: object) -> dict[str, str]:
    """The grant claims of a v2 verify answer's `access` object; none when it is not one."""
    if not isinstance(access, Mapping):
        return {}
    body = access
    named = {
        DISABLED_GROUPS_CLAIM: _group_list(body.get("disabledResourceGroups")),
        READ_ONLY_GROUPS_CLAIM: _group_list(body.get("readOnlyResourceGroups")),
        READ_ONLY_CLAIM: _flag(body.get("readOnly")),
        RESTRICTED_CLAIM: _flag(body.get("restricted")),
    }
    return {claim: value for claim, value in named.items() if value}


def _identity_in(response: httpx.Response) -> dict[str, str]:
    """The user id, OAuth scope and OAuth client a verify answer names, as grant claims."""
    try:
        body = response.json()
    except ValueError:
        return {}
    if not isinstance(body, dict):
        return {}
    named = {
        "user_id": body.get("userId"),
        "scope": body.get("scope"),
        # Picks the tool surface: HubSpot's app gets explicit tools only
        # (late.mcp.hubspot).
        "oauth_client_id": body.get("clientId"),
    }
    identity = {
        claim: value
        for claim, value in named.items()
        if isinstance(value, str) and value
    }
    return identity


# A client that registered before a scope existed holds the full list of its
# day, which meant "everything". New scopes are only ever appended to
# OAUTH_SCOPES, so every earlier full list is a prefix of it, starting from the
# original 8. Port of expandLegacyFullScope (Schedule-Posts-API
# libs/oauth/scopes.ts): keep the two in step.
_ORIGINAL_SCOPE_COUNT = 8


def expand_legacy_full_scope(scope: str) -> list[str]:
    """The scopes an OAuth `scope` string grants, as the Zernio API reads it."""
    requested = list(dict.fromkeys(scope.split()))
    granted = set(requested)
    size = len(granted)
    is_earlier_full_list = _ORIGINAL_SCOPE_COUNT <= size < len(OAUTH_SCOPES) and (
        granted.issuperset(OAUTH_SCOPES[:size])
    )
    return list(OAUTH_SCOPES) if is_earlier_full_list else requested


def _scopes_for(claims: Mapping[str, object]) -> list[str]:
    """An OAuth token's granted scopes; every scope for an API key."""
    scope = claims.get("scope")
    if isinstance(scope, str):
        return expand_legacy_full_scope(scope)
    return list(OAUTH_SCOPES)


def forget_rejected_token(token: str) -> None:
    _forget(token_cache_key(token))


def _new_verify_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        limits=httpx.Limits(keepalive_expiry=_VERIFY_KEEPALIVE_SECONDS)
    )


async def fetch_access(
    token: str, *, client: httpx.AsyncClient | None = None
) -> dict[str, str] | None:
    """The access claims the v2 verify answer gives this bearer.

    None when it could not answer (an error, a non-200, a timeout): what was
    known stays. {} when it answered without `access`: nothing is hidden.
    """
    if _ACCESS_URL is None:
        return {}
    owns_client = client is None
    client = client or httpx.AsyncClient()
    try:
        response = await asyncio.wait_for(
            client.get(
                _ACCESS_URL,
                headers={"Authorization": f"Bearer {token}", "User-Agent": mcp_user_agent()},
                timeout=_ACCESS_TIMEOUT,
            ),
            timeout=_ACCESS_TIMEOUT,
        )
        if response.status_code != 200:
            return None
        body = response.json()
        return access_claims(body.get("access")) if isinstance(body, dict) else {}
    except Exception as exc:
        logger.info("Zernio access lookup failed: %s", type(exc).__name__)
        return None
    finally:
        if owns_client:
            await client.aclose()


def _start_access_lookup(
    token: str, client: httpx.AsyncClient | None
) -> asyncio.Task[None] | None:
    """Ask the v2 verify for the token's access, on its own client; None when not asked."""
    if client is None or _ACCESS_URL is None:
        return None
    token_key = token_cache_key(token)

    async def look_up() -> None:
        access = await fetch_access(token, client=client)
        if access is not None:
            _remember_access(token_key, access)

    task = asyncio.ensure_future(look_up())
    with _VERIFIED_CACHE_LOCK:
        previous = _ACCESS_LOOKUPS.get(token_key)
        _ACCESS_LOOKUPS[token_key] = task
    if previous is not None and previous is not task:
        previous.cancel()

    def release(done: asyncio.Task[None]) -> None:
        with _VERIFIED_CACHE_LOCK:
            if _ACCESS_LOOKUPS.get(token_key) is done:
                del _ACCESS_LOOKUPS[token_key]

    task.add_done_callback(release)
    return task


async def verify_late_api_key(
    api_key: str,
    *,
    client: httpx.AsyncClient | None = None,
    access_client: httpx.AsyncClient | None = None,
) -> Verification:
    """Ask the Zernio API whether this bearer is a real credential.

    Function name kept as verify_late_api_key for backwards compatibility.
    Returns a three-valued Verification, NOT a bool: never write
    ``if await verify_late_api_key(...)``, every Enum member is truthy.

    Without a client this opens and closes one per call; ZernioTokenVerifier
    passes its long-lived client so verifications reuse warm connections.
    """
    # Asked at the same time so a fresh verification rarely waits for it.
    access_lookup = _start_access_lookup(api_key, access_client)
    owns_client = client is None
    client = client or httpx.AsyncClient()
    try:
        response = await client.get(
            _VERIFY_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": mcp_user_agent(),
            },
            timeout=_VERIFY_TIMEOUT,
        )
    except Exception as exc:
        # Timeouts, DNS and TLS failures say nothing about the token. Logged
        # because the previous silent `return False` is why a 26h auth
        # outage ran with a green /health and no alert.
        logger.warning("Zernio token verification unreachable: %s", type(exc).__name__)
        if access_lookup:
            access_lookup.cancel()
        return Verification.UNKNOWN
    finally:
        if owns_client:
            await client.aclose()

    verdict = _classify(response.status_code)
    identity = _identity_in(response) if response.status_code == 200 else {}
    if (
        identity
        and api_key.startswith(_OAUTH_ACCESS_TOKEN_PREFIX)
        and "oauth_client_id" not in identity
    ):
        # The API names the client of every OAuth token; without it HubSpot's
        # app would get the default surface (late.mcp.hubspot).
        logger.warning("Zernio token verification named no OAuth client")
    if identity:
        _remember_identity(token_cache_key(api_key), identity)
    if access_lookup and verdict is Verification.VALID:
        # Bounded and never raises: a late answer still lands in the cache.
        await asyncio.wait({access_lookup}, timeout=_ACCESS_WAIT_SECONDS)
    elif access_lookup:
        access_lookup.cancel()
    if verdict is Verification.UNKNOWN:
        logger.warning(
            "Zernio token verification inconclusive: HTTP %s",
            response.status_code,
        )
    return verdict


class ZernioTokenVerifier(TokenVerifier):
    """Resource-server token verification for the Zernio MCP server.

    Accepts BOTH plain Zernio API keys and OAuth access tokens: both arrive as
    the same bearer string and are validated the same way — a live GET to the
    Zernio API (verify_late_api_key). 402 and 429 also count as valid: the
    Zernio API only emits them after it has already authenticated the
    credential. Deliberately format-agnostic (no JWT decode), which is why a
    static API key works here just as well as an issued OAuth token.
    """

    def __init__(
        self,
        *,
        client: httpx.AsyncClient | None = None,
        access_client: httpx.AsyncClient | None = None,
    ) -> None:
        super().__init__()
        self._client = client or _new_verify_client()
        # The access lookup (_ACCESS_URL) runs on its own client: by default when
        # the verifier makes its clients, only when given one otherwise.
        self._access_client = access_client or (None if client else _new_verify_client())

    async def verify_token(self, token: str) -> AccessToken | None:
        token_key = token_cache_key(token)
        now = time.monotonic()
        verified_at = _VERIFIED_AT.get(token_key)

        if (
            verified_at is not None
            and now - verified_at < _fresh_ttl(token)
            and _client_known(token, token_key)
        ):
            _touch(token_key)
            return self._grant(token, resolved_by="cache")

        joined = token_key in _IN_FLIGHT
        verdict = await self._verify_once(token, token_key)
        waited_ms = round((time.monotonic() - now) * 1000)
        resolved_by = "joined" if joined else "upstream"

        if verdict is Verification.VALID:
            if not _client_known(token, token_key):
                # A 402 or 429 proves an OAuth token but names no client, and
                # the client picks the tool surface (late.mcp.hubspot). Granting
                # either surface could hand HubSpot's app the dispatcher, or
                # another app HubSpot's cut-down list for the whole session, so
                # the request is refused with a retryable error instead.
                raise AuthenticationError(_CLIENT_UNKNOWN_MESSAGE)
            _remember(token_key, now)
            return self._grant(token, resolved_by=resolved_by, waited_ms=waited_ms)

        if verdict is Verification.INVALID:
            _forget(token_key)
            return None

        # UNKNOWN. Honour a token upstream confirmed recently; refuse to
        # guess about any other one, so an outage never becomes an auth
        # bypass. Raising AuthenticationError yields HTTP 400 with this
        # message. Returning None instead would emit the 401 invalid_token
        # whose text tells users to clear their tokens and re-register,
        # which is the exact damage this fix exists to stop. Any exception
        # type OTHER than AuthenticationError escapes as a 500 with the
        # message swallowed.
        if (
            verified_at is not None
            and now - verified_at < _GRACE_TTL_SECONDS
            and _client_known(token, token_key)
        ):
            _touch(token_key)
            logger.warning(
                "Granting %s... from cache: upstream unreachable",
                token_key[:12],
            )
            return self._grant(token, resolved_by="grace", waited_ms=waited_ms)
        raise AuthenticationError(
            "Zernio API is temporarily unreachable, so this token could not "
            "be verified. Your credentials are fine; retry in a moment."
        )

    async def _verify_once(self, token: str, token_key: str) -> Verification:
        task = _IN_FLIGHT.get(token_key)
        if task is None:
            task = asyncio.ensure_future(
                verify_late_api_key(
                    token, client=self._client, access_client=self._access_client
                )
            )
            _IN_FLIGHT[token_key] = task
            task.add_done_callback(lambda done: _release_in_flight(token_key, done))
        return await asyncio.shield(task)

    def _grant(
        self, token: str, *, resolved_by: str, waited_ms: int = 0
    ) -> AccessToken:
        claims: dict[str, str | int] = {
            "resolved_by": resolved_by,
            "waited_ms": waited_ms,
        }
        claims.update(_IDENTITY_BY_TOKEN.get(token_cache_key(token), {}))
        claims.update(_ACCESS_BY_TOKEN.get(token_cache_key(token), {}))
        return AccessToken(
            token=token,
            client_id="zernio",
            scopes=_scopes_for(claims),
            claims=claims,
        )


_CLIENT_UNKNOWN_MESSAGE = (
    "Zernio accepted this token but could not confirm which app it belongs to: "
    "the account is rate limited or has a billing problem. Retry in a moment; "
    "if it keeps happening, check billing at https://zernio.com/dashboard."
)


def _client_known(token: str, token_key: str) -> bool:
    """False for an OAuth token whose verify answer (with its client) is not on hand.

    API keys have no client. An OAuth token's identity is stored only from a
    200, so a 402/429 or an evicted identity leaves its client unknown.
    """
    if not token.startswith(_OAUTH_ACCESS_TOKEN_PREFIX):
        return True
    return token_key in _IDENTITY_BY_TOKEN


def _release_in_flight(token_key: str, task: "asyncio.Task[Verification]") -> None:
    if _IN_FLIGHT.get(token_key) is task:
        del _IN_FLIGHT[token_key]


def build_auth_provider(scopes: list[str] | None = None) -> RemoteAuthProvider:
    """Build the FastMCP resource-server auth provider.

    RemoteAuthProvider makes this server an OAuth 2.0 resource server: it
    auto-serves /.well-known/oauth-protected-resource (RFC 9728), emits the 401
    WWW-Authenticate challenge pointing clients back at that document, and
    delegates token validation to ZernioTokenVerifier. The authorization server
    itself (token / authorize / register) lives at zernio.com.

    `scopes` narrows the advertised scopes_supported: clients such as ChatGPT
    request every advertised scope, so a surface that only publishes posts
    must not advertise ads or messaging scopes on its consent screen.
    """
    return RemoteAuthProvider(
        token_verifier=ZernioTokenVerifier(),
        authorization_servers=[OAUTH_AUTHORIZATION_SERVER],
        base_url=MCP_PUBLIC_URL,
        scopes_supported=list(scopes or OAUTH_SCOPES),
        resource_name=SERVICE_NAME,
        resource_documentation=DOCS_URL,
    )
