from __future__ import annotations

import asyncio
import time

import httpx
import pytest
from starlette.authentication import AuthenticationError

from late.mcp import auth, server
from late.mcp.auth import ZernioTokenVerifier


@pytest.fixture(autouse=True)
def _clear_verification_cache():
    auth._VERIFIED_AT.clear()
    auth._IDENTITY_BY_TOKEN.clear()
    auth._IN_FLIGHT.clear()
    yield
    auth._VERIFIED_AT.clear()
    auth._IDENTITY_BY_TOKEN.clear()
    auth._IN_FLIGHT.clear()


class SlowVerifyUpstream:
    def __init__(self, status_code: int = 200) -> None:
        self.calls = 0
        self.release = asyncio.Event()
        self.status_code = status_code

    async def __call__(self, _request: httpx.Request) -> httpx.Response:
        self.calls += 1
        await self.release.wait()
        return httpx.Response(self.status_code)


async def test_concurrent_requests_with_one_token_share_a_single_upstream_verification():
    upstream = SlowVerifyUpstream()
    client = httpx.AsyncClient(transport=httpx.MockTransport(upstream))
    verifier = ZernioTokenVerifier(client=client)

    pending = [asyncio.create_task(verifier.verify_token("sk_live")) for _ in range(5)]
    await asyncio.sleep(0)
    upstream.release.set()
    granted = await asyncio.gather(*pending)

    assert upstream.calls == 1
    assert sorted(t.claims["resolved_by"] for t in granted) == ["joined"] * 4 + [
        "upstream"
    ]
    assert auth._IN_FLIGHT == {}
    await client.aclose()


async def test_a_cancelled_request_does_not_cancel_the_verification_others_wait_on():
    upstream = SlowVerifyUpstream()
    client = httpx.AsyncClient(transport=httpx.MockTransport(upstream))
    verifier = ZernioTokenVerifier(client=client)

    first = asyncio.create_task(verifier.verify_token("sk_live"))
    second = asyncio.create_task(verifier.verify_token("sk_live"))
    await asyncio.sleep(0)
    first.cancel()
    upstream.release.set()

    assert (await second) is not None
    assert upstream.calls == 1
    await client.aclose()


async def test_a_token_verified_nine_minutes_ago_is_served_from_cache():
    upstream = SlowVerifyUpstream()
    client = httpx.AsyncClient(transport=httpx.MockTransport(upstream))
    verifier = ZernioTokenVerifier(client=client)
    auth._VERIFIED_AT[auth.token_cache_key("sk_live")] = time.monotonic() - 540

    granted = await verifier.verify_token("sk_live")

    assert granted is not None
    assert granted.claims == {"resolved_by": "cache", "waited_ms": 0}
    assert upstream.calls == 0
    await client.aclose()


async def test_an_upstream_verification_reports_how_long_the_request_waited():
    upstream = SlowVerifyUpstream()
    upstream.release.set()
    client = httpx.AsyncClient(transport=httpx.MockTransport(upstream))

    granted = await ZernioTokenVerifier(client=client).verify_token("sk_live")

    assert granted is not None
    assert granted.claims["resolved_by"] == "upstream"
    assert isinstance(granted.claims["waited_ms"], int)
    await client.aclose()


def test_the_verifier_keeps_one_client_with_warm_connections_for_every_verification():
    verifier = ZernioTokenVerifier()

    assert isinstance(verifier._client, httpx.AsyncClient)
    assert verifier._client._transport._pool._keepalive_expiry == 60.0


def test_an_api_401_during_a_tool_call_evicts_the_cached_token_so_the_client_can_refresh():
    auth._VERIFIED_AT[auth.token_cache_key("sk_revoked")] = time.monotonic()
    auth._VERIFIED_AT[auth.token_cache_key("sk_other")] = time.monotonic()
    transport = server._ApiTransport(
        httpx.MockTransport(lambda _request: httpx.Response(401))
    )

    httpx.Client(transport=transport).get(
        "https://zernio.test/api/v1/posts",
        headers={"Authorization": "Bearer sk_revoked"},
    )

    assert auth.token_cache_key("sk_revoked") not in auth._VERIFIED_AT
    assert auth.token_cache_key("sk_other") in auth._VERIFIED_AT


def test_a_successful_tool_call_keeps_the_cached_token():
    auth._VERIFIED_AT[auth.token_cache_key("sk_live")] = time.monotonic()
    transport = server._ApiTransport(
        httpx.MockTransport(lambda _request: httpx.Response(200))
    )

    httpx.Client(transport=transport).get(
        "https://zernio.test/api/v1/posts",
        headers={"Authorization": "Bearer sk_live"},
    )

    assert auth.token_cache_key("sk_live") in auth._VERIFIED_AT


def _verifier_answering(response: httpx.Response) -> ZernioTokenVerifier:
    client = httpx.AsyncClient(transport=httpx.MockTransport(lambda _r: response))
    return ZernioTokenVerifier(client=client)


async def test_a_grant_names_the_user_the_verify_answer_returned():
    verifier = _verifier_answering(httpx.Response(200, json={"userId": "u" * 24}))

    granted = await verifier.verify_token("sk_live")

    assert granted is not None
    assert granted.claims["user_id"] == "u" * 24


async def test_a_grant_served_from_cache_still_names_the_user():
    verifier = _verifier_answering(httpx.Response(200, json={"userId": "u" * 24}))
    await verifier.verify_token("sk_live")

    cached = await verifier.verify_token("sk_live")

    assert cached is not None
    assert cached.claims["resolved_by"] == "cache"
    assert cached.claims["user_id"] == "u" * 24


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(200, text="<html>not json</html>"),
        httpx.Response(200, json={"valid": True}),
        httpx.Response(402, json={"userId": "u" * 24}),
    ],
)
async def test_a_valid_token_without_a_readable_user_id_is_granted_without_one(
    response,
):
    verifier = _verifier_answering(response)

    granted = await verifier.verify_token("sk_live")

    assert granted is not None
    assert "user_id" not in granted.claims


async def test_a_rejected_token_forgets_its_user_id():
    auth._remember_identity(auth.token_cache_key("sk_revoked"), {"user_id": "u" * 24})

    auth.forget_rejected_token("sk_revoked")

    assert auth.token_cache_key("sk_revoked") not in auth._IDENTITY_BY_TOKEN


async def test_a_grant_carries_the_oauth_scope_the_verify_answer_returned():
    verifier = _verifier_answering(
        httpx.Response(
            200, json={"userId": "u" * 24, "scope": "posts:read accounts:read"}
        )
    )
    await verifier.verify_token("oat_live")

    cached = await verifier.verify_token("oat_live")

    assert cached is not None
    assert cached.claims["resolved_by"] == "cache"
    assert cached.claims["scope"] == "posts:read accounts:read"


async def test_an_api_key_grant_has_no_scope_claim():
    verifier = _verifier_answering(
        httpx.Response(200, json={"userId": "u" * 24, "scope": None})
    )

    granted = await verifier.verify_token("sk_live")

    assert granted is not None
    assert "scope" not in granted.claims


class CountingUpstream:
    def __init__(self, response: httpx.Response | Exception) -> None:
        self.calls = 0
        self.response = response

    def __call__(self, _request: httpx.Request) -> httpx.Response:
        self.calls += 1
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def _verifier_counting(
    response: httpx.Response | Exception,
) -> tuple[ZernioTokenVerifier, CountingUpstream]:
    upstream = CountingUpstream(response)
    client = httpx.AsyncClient(transport=httpx.MockTransport(upstream))
    return ZernioTokenVerifier(client=client), upstream


def _verified_seconds_ago(token: str, seconds: float) -> None:
    auth._VERIFIED_AT[auth.token_cache_key(token)] = time.monotonic() - seconds
    # A 200 for an OAuth token always stores its identity, client included.
    if token.startswith("late_at_"):
        auth._remember_identity(
            auth.token_cache_key(token), {"user_id": "u" * 24, "oauth_client_id": "late_cid_x"}
        )


async def test_an_oauth_token_verified_under_a_minute_ago_is_served_from_cache():
    verifier, upstream = _verifier_counting(httpx.Response(200))
    _verified_seconds_ago("late_at_live", 50)

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.claims["resolved_by"] == "cache"
    assert upstream.calls == 0


async def test_an_oauth_token_whose_client_is_not_on_hand_is_asked_about_again():
    # Its identity (and so its OAuth client) was evicted: the cache cannot say
    # which tool surface it gets, so upstream is asked.
    verifier, upstream = _verifier_counting(
        httpx.Response(200, json={"userId": "u" * 24, "clientId": "late_cid_x"})
    )
    _verified_seconds_ago("late_at_live", 50)
    auth._IDENTITY_BY_TOKEN.clear()

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.claims["resolved_by"] == "upstream"
    assert granted.claims["oauth_client_id"] == "late_cid_x"
    assert upstream.calls == 1


async def test_an_oauth_token_is_asked_about_again_after_a_minute():
    verifier, upstream = _verifier_counting(httpx.Response(200))
    _verified_seconds_ago("late_at_live", 61)

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.claims["resolved_by"] == "upstream"
    assert upstream.calls == 1


async def test_an_api_key_keeps_its_ten_minute_cache():
    verifier, upstream = _verifier_counting(httpx.Response(200))
    _verified_seconds_ago("sk_live", 61)

    assert (await verifier.verify_token("sk_live")).claims["resolved_by"] == "cache"
    assert upstream.calls == 0

    _verified_seconds_ago("sk_live", 601)

    assert (await verifier.verify_token("sk_live")).claims["resolved_by"] == "upstream"
    assert upstream.calls == 1


async def test_a_revoked_oauth_token_is_refused_on_the_first_call_after_its_minute():
    verifier, upstream = _verifier_counting(httpx.Response(401))
    _verified_seconds_ago("late_at_revoked", 61)

    assert await verifier.verify_token("late_at_revoked") is None
    assert upstream.calls == 1
    assert auth.token_cache_key("late_at_revoked") not in auth._VERIFIED_AT


@pytest.mark.parametrize(
    "response", [httpx.ConnectTimeout("verify timed out"), httpx.Response(503)]
)
async def test_an_oauth_token_past_its_minute_keeps_the_outage_grace(response):
    verifier, upstream = _verifier_counting(response)
    _verified_seconds_ago("late_at_live", 1800)

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.claims["resolved_by"] == "grace"
    assert upstream.calls == 1


async def test_an_oauth_token_past_the_outage_grace_is_not_granted():
    verifier, _ = _verifier_counting(httpx.Response(503))
    _verified_seconds_ago("late_at_live", 3601)

    with pytest.raises(AuthenticationError):
        await verifier.verify_token("late_at_live")


def _verifier_granting_scope(scope: str | None) -> ZernioTokenVerifier:
    return _verifier_answering(
        httpx.Response(200, json={"userId": "u" * 24, "scope": scope})
    )


async def test_an_oauth_token_with_a_narrow_scope_carries_exactly_those_scopes():
    verifier = _verifier_granting_scope("posts:read accounts:read")

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.scopes == ["posts:read", "accounts:read"]


@pytest.mark.parametrize("count", [8, 13, len(auth.OAUTH_SCOPES)])
async def test_a_full_scope_list_from_any_earlier_day_carries_every_current_scope(
    count,
):
    verifier = _verifier_granting_scope(" ".join(auth.OAUTH_SCOPES[:count]))

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.scopes == list(auth.OAUTH_SCOPES)


async def test_eight_scopes_that_are_not_the_original_eight_stay_narrow():
    narrow = auth.OAUTH_SCOPES[1:9]
    verifier = _verifier_granting_scope(" ".join(narrow))

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.scopes == narrow


async def test_an_api_key_carries_every_scope():
    verifier = _verifier_granting_scope(None)

    granted = await verifier.verify_token("sk_live")

    assert granted is not None
    assert granted.scopes == list(auth.OAUTH_SCOPES)


async def test_a_grant_served_from_cache_carries_the_cached_scope():
    verifier = _verifier_granting_scope("posts:read")
    await verifier.verify_token("late_at_live")

    cached = await verifier.verify_token("late_at_live")

    assert cached is not None
    assert cached.claims["resolved_by"] == "cache"
    assert cached.scopes == ["posts:read"]


async def test_a_grant_during_an_outage_carries_the_cached_scope():
    verifier, _ = _verifier_counting(httpx.Response(503))
    _verified_seconds_ago("late_at_live", 1800)
    auth._remember_identity(
        auth.token_cache_key("late_at_live"), {"scope": "messaging:read"}
    )

    granted = await verifier.verify_token("late_at_live")

    assert granted is not None
    assert granted.claims["resolved_by"] == "grace"
    assert granted.scopes == ["messaging:read"]


async def test_an_api_key_during_an_outage_carries_every_scope():
    verifier, _ = _verifier_counting(httpx.Response(503))
    _verified_seconds_ago("sk_live", 1800)

    granted = await verifier.verify_token("sk_live")

    assert granted is not None
    assert granted.claims["resolved_by"] == "grace"
    assert granted.scopes == list(auth.OAUTH_SCOPES)
