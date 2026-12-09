"""auth_start_signup / auth_wait_for_signup: the device authorization flow.

The Zernio API is a stub transport and the clock is fake, so the backoff and
the expiry deadline are checked exactly, offline and instantly.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import httpx
import pytest
from fastmcp import Client

from late.mcp import server, signup

if TYPE_CHECKING:
    from collections.abc import Callable

API_KEY = "sk_live_minted_secret_value"
DEVICE_CODE = "zrn_dc_" + "a" * 64


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.sleeps.append(round(seconds, 3))
        self.now += seconds


def iso_in(seconds: float) -> str:
    return (datetime.now(timezone.utc) + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")


class FakeZernio:
    """Answers initiate once, then each poll from a scripted list (a callable is called for its answer)."""

    def __init__(self, polls: list[httpx.Response | Exception | Callable[[], httpx.Response]], *, initiate: httpx.Response | None = None) -> None:
        self.polls = list(polls)
        self.initiate = initiate
        self.requests: list[httpx.Request] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.url.path.endswith("/auth/cli/initiate"):
            assert request.method == "POST"
            if self.initiate is not None:
                return self.initiate
            return httpx.Response(200, json={
                "deviceCode": DEVICE_CODE,
                "userCode": "ZRN-ABCD",
                "browserUrl": "https://zernio.com/cli-auth?code=ZRN-ABCD",
                "expiresAt": iso_in(60 * 60),
                "interval": 5,
            })
        assert request.method == "GET" and request.url.path.endswith("/auth/cli/poll")
        assert request.headers["Authorization"] == f"Bearer {DEVICE_CODE}"
        answer = self.polls.pop(0)
        if callable(answer):
            answer = answer()
        if isinstance(answer, Exception):
            raise answer
        return answer

    @property
    def poll_count(self) -> int:
        return sum(r.url.path.endswith("/poll") for r in self.requests)


def pending() -> httpx.Response:
    return httpx.Response(200, json={"status": "pending"})


def authorized(key: str | None = API_KEY) -> httpx.Response:
    return httpx.Response(200, json={"status": "authorized", "apiKey": key})


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture(autouse=True)
def no_configured_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ZERNIO_API_KEY", raising=False)
    monkeypatch.delenv("LATE_API_KEY", raising=False)
    monkeypatch.delenv("ZERNIO_BASE_URL", raising=False)
    monkeypatch.delenv("LATE_BASE_URL", raising=False)


def install(monkeypatch: pytest.MonkeyPatch, clock: FakeClock, zernio: FakeZernio) -> signup.SignupFlow:
    flow = signup.SignupFlow(clock=clock, sleep=clock.sleep, transport=httpx.MockTransport(zernio.handler))
    monkeypatch.setattr(signup, "flow", flow)
    return flow


async def call(name: str, arguments: dict | None = None) -> dict:
    async with Client(server.mcp) as client:
        result = await client.call_tool(name, arguments or {})
    return json.loads(result.content[0].text)


async def test_start_returns_the_browser_link_and_never_the_device_code(monkeypatch, clock) -> None:
    zernio = FakeZernio([])
    install(monkeypatch, clock, zernio)

    result = await call("auth_start_signup", {"device_name": "Claude Code"})

    assert result["status"] == "pending"
    assert result["browserUrl"] == "https://zernio.com/cli-auth?code=ZRN-ABCD"
    assert result["userCode"] == "ZRN-ABCD"
    assert "auth_wait_for_signup" in result["next"]
    assert DEVICE_CODE not in json.dumps(result)
    assert json.loads(zernio.requests[0].content) == {"deviceName": "Claude Code"}
    assert str(zernio.requests[0].url) == "https://zernio.com/api/auth/cli/initiate"


async def test_start_again_reuses_the_waiting_link_unless_restarted(monkeypatch, clock) -> None:
    zernio = FakeZernio([])
    install(monkeypatch, clock, zernio)

    await call("auth_start_signup")
    again = await call("auth_start_signup")
    assert again["browserUrl"].endswith("ZRN-ABCD")
    assert len(zernio.requests) == 1

    await call("auth_start_signup", {"restart": True})
    assert len(zernio.requests) == 2


async def test_wait_polls_with_backoff_and_returns_the_key_once(monkeypatch, clock) -> None:
    zernio = FakeZernio([pending(), pending(), pending(), authorized()])
    flow = install(monkeypatch, clock, zernio)
    await call("auth_start_signup")

    result = await call("auth_wait_for_signup", {"wait_seconds": 120})

    assert result["status"] == "authorized"
    assert result["apiKey"] == API_KEY
    # First poll at once, then 5 s grown by 1.5x per pending answer.
    assert clock.sleeps == [7.5, 11.25, 15.0]
    assert zernio.poll_count == 4
    assert flow.pending is None
    # The rest of the session uses the key; it is not handed out a second time.
    second = await call("auth_wait_for_signup")
    assert second["status"] == "authorized"
    assert "apiKey" not in second


async def test_the_session_uses_the_key_from_the_sign_up(monkeypatch, clock) -> None:
    zernio = FakeZernio([authorized()])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    await call("auth_wait_for_signup")

    client = server._get_client()

    assert client.api_key == API_KEY


async def test_wait_returns_pending_when_its_own_budget_runs_out(monkeypatch, clock) -> None:
    zernio = FakeZernio([pending(), pending(), pending()])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")

    result = await call("auth_wait_for_signup", {"wait_seconds": 10})

    assert result["status"] == "pending"
    assert result["browserUrl"].endswith("ZRN-ABCD")
    assert 0 < result["secondsLeft"] <= 60 * 60
    assert "auth_wait_for_signup" in result["next"]
    # Polls at 0 s and 7.5 s; the next one (at 18.75 s) would pass the 10 s budget.
    assert zernio.poll_count == 2


async def test_a_second_wait_still_respects_the_server_poll_interval(monkeypatch, clock) -> None:
    zernio = FakeZernio([pending(), authorized()])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")

    await call("auth_wait_for_signup", {"wait_seconds": 0})
    result = await call("auth_wait_for_signup", {"wait_seconds": 60})

    assert result["status"] == "authorized"
    assert clock.sleeps == [7.5]


async def wait_until_settled(calls: int = 10) -> dict:
    result: dict = {}
    for _ in range(calls):
        result = await call("auth_wait_for_signup", {"wait_seconds": 900})
        if result["status"] != "pending":
            break
    return result


async def test_wait_follows_the_60_minute_expiry_and_never_polls_past_it(monkeypatch, clock) -> None:
    # An older server: pending polls carry no expiresAt, so initiate's is the only one.
    zernio = FakeZernio([pending()] * 400)
    flow = install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    started = clock.now

    result = await wait_until_settled()

    assert result["status"] == "expired"
    # Polled until the hour was up (not 15 minutes), and at most one confirming poll past it.
    assert 60 * 60 - 15 <= clock.now - started <= 60 * 60 + signup.MIN_INTERVAL
    assert flow.pending is None
    # About one poll per 15 s once backed off, not one per 5 s.
    assert zernio.poll_count < 260


async def test_wait_follows_a_later_expiry_once_the_user_opens_the_link(monkeypatch, clock) -> None:
    started = clock.now
    opened_at = 45 * 60  # the user opens the link 45 minutes in: the server's expiry moves to 105 minutes

    def poll() -> httpx.Response:
        elapsed = clock.now - started
        if elapsed >= 100 * 60:
            return authorized()
        expires = 60 * 60 if elapsed < opened_at else opened_at + 60 * 60
        return httpx.Response(200, json={"status": "pending", "expiresAt": iso_in(expires - elapsed)})

    zernio = FakeZernio([poll] * 600)
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")

    result = await wait_until_settled()

    assert result["status"] == "authorized"
    assert result["apiKey"] == API_KEY
    assert clock.now - started >= 100 * 60


async def test_wait_asks_the_server_before_giving_up_on_a_link_opened_since_the_last_poll(monkeypatch, clock) -> None:
    zernio = FakeZernio([
        lambda: httpx.Response(200, json={"status": "pending", "expiresAt": iso_in(30 * 60)}),
        authorized(),
    ])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    clock.now += 61 * 60  # past initiate's expiresAt, with no poll in between

    first = await call("auth_wait_for_signup", {"wait_seconds": 0})
    assert first["status"] == "pending"
    assert first["secondsLeft"] == 30 * 60

    assert (await call("auth_wait_for_signup"))["status"] == "authorized"


@pytest.mark.parametrize("failure", [
    httpx.Response(503),
    httpx.ConnectError("boom"),
    httpx.Response(401, json={"error": "Invalid or missing Authorization header"}),
])
async def test_an_error_at_the_expiry_never_ends_the_session(monkeypatch, clock, failure) -> None:
    zernio = FakeZernio([failure, authorized()])
    flow = install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    clock.now += 60 * 60  # at initiate's expiresAt, with no poll in between

    first = await call("auth_wait_for_signup", {"wait_seconds": 0})

    assert first["status"] == "pending"
    assert first["lastError"]
    assert flow.pending is not None
    assert (await call("auth_wait_for_signup"))["status"] == "authorized"


async def test_start_keeps_the_link_the_server_renewed(monkeypatch, clock) -> None:
    zernio = FakeZernio([lambda: httpx.Response(200, json={"status": "pending", "expiresAt": iso_in(40 * 60)})])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    clock.now += 61 * 60  # the user opened the link since: the server moved the expiry

    again = await call("auth_start_signup")

    assert again["status"] == "pending"
    assert again["browserUrl"].endswith("ZRN-ABCD")
    assert sum(r.url.path.endswith("/initiate") for r in zernio.requests) == 1
    assert zernio.poll_count == 1


async def test_start_within_the_poll_interval_past_the_expiry_keeps_the_link_without_polling(monkeypatch, clock) -> None:
    zernio = FakeZernio([httpx.Response(503)])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    clock.now += 60 * 60 - 2
    await call("auth_wait_for_signup", {"wait_seconds": 0})  # polls at the expiry minus 2 s: 503, session kept
    clock.now += 4  # past the expiry, 4 s after that poll: the server would answer 429

    again = await call("auth_start_signup")

    assert again["status"] == "pending"
    assert again["browserUrl"].endswith("ZRN-ABCD")
    assert zernio.poll_count == 1
    assert sum(r.url.path.endswith("/initiate") for r in zernio.requests) == 1


async def test_start_replaces_a_link_the_server_expired(monkeypatch, clock) -> None:
    zernio = FakeZernio([httpx.Response(410, json={"error": "Session expired or not found"})])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    clock.now += 61 * 60

    again = await call("auth_start_signup")

    assert again["status"] == "pending"
    assert sum(r.url.path.endswith("/initiate") for r in zernio.requests) == 2


async def test_an_expiry_further_than_24_hours_is_held_to_24_hours() -> None:
    assert signup._seconds_until(iso_in(48 * 60 * 60)) == pytest.approx(24 * 60 * 60, abs=2)
    assert signup._seconds_until("not a date") == 60 * 60


async def test_wait_seconds_is_capped_at_the_session_lifetime(monkeypatch, clock) -> None:
    zernio = FakeZernio([pending()] * 200)
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")
    started = clock.now

    result = await call("auth_wait_for_signup", {"wait_seconds": 100_000})

    assert result["status"] in {"pending", "expired"}
    assert clock.now - started <= 15 * 60


async def test_polling_too_fast_slows_down(monkeypatch, clock) -> None:
    zernio = FakeZernio([httpx.Response(429, json={"error": "Polling too fast. Wait at least 5 seconds."}), authorized()])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")

    result = await call("auth_wait_for_signup")

    assert result["status"] == "authorized"
    assert clock.sleeps == [10.0]


async def test_network_errors_back_off_and_keep_polling(monkeypatch, clock) -> None:
    zernio = FakeZernio([httpx.ConnectError("boom"), httpx.Response(503), authorized()])
    install(monkeypatch, clock, zernio)
    await call("auth_start_signup")

    result = await call("auth_wait_for_signup", {"wait_seconds": 120})

    assert result["status"] == "authorized"
    assert clock.sleeps == [10.0, 20.0]


@pytest.mark.parametrize("answer, status", [
    (httpx.Response(200, json={"status": "denied"}), "denied"),
    (httpx.Response(410, json={"error": "Session expired or not found"}), "expired"),
    (authorized(None), "error"),
])
async def test_terminal_answers_end_the_session(monkeypatch, clock, answer, status) -> None:
    zernio = FakeZernio([answer])
    flow = install(monkeypatch, clock, zernio)
    await call("auth_start_signup")

    result = await call("auth_wait_for_signup")

    assert result["status"] == status
    assert "apiKey" not in result
    assert flow.pending is None


async def test_wait_without_a_start_says_to_start(monkeypatch, clock) -> None:
    install(monkeypatch, clock, FakeZernio([]))

    result = await call("auth_wait_for_signup")

    assert result["status"] == "not_started"
    assert "auth_start_signup" in result["next"]


async def test_initiate_rate_limit_is_explained(monkeypatch, clock) -> None:
    zernio = FakeZernio([], initiate=httpx.Response(429, json={"error": "Too many requests. Try again later."}))
    install(monkeypatch, clock, zernio)

    result = await call("auth_start_signup")

    assert result["status"] == "error"
    assert "10 sign-up links per IP address" in result["error"]


async def test_a_configured_key_creates_nothing(monkeypatch, clock) -> None:
    zernio = FakeZernio([])
    install(monkeypatch, clock, zernio)
    monkeypatch.setenv("ZERNIO_API_KEY", "sk_existing")

    result = await call("auth_start_signup")

    assert result["status"] == "already_configured"
    assert zernio.requests == []


async def test_the_hosted_server_refuses(monkeypatch, clock) -> None:
    zernio = FakeZernio([])
    install(monkeypatch, clock, zernio)
    monkeypatch.setattr(server, "_over_http", lambda: True)

    assert (await call("auth_start_signup"))["status"] == "unavailable"
    assert (await call("auth_wait_for_signup"))["status"] == "unavailable"
    assert zernio.requests == []


async def test_a_base_url_with_v1_still_reaches_the_device_routes(monkeypatch) -> None:
    monkeypatch.setenv("ZERNIO_BASE_URL", "http://localhost:3000/api/v1/")

    assert signup.device_auth_url("poll") == "http://localhost:3000/api/auth/cli/poll"


async def test_the_key_and_device_code_are_never_logged(monkeypatch, clock, caplog, capsys) -> None:
    caplog.set_level(logging.DEBUG)
    zernio = FakeZernio([pending(), authorized()])
    flow = install(monkeypatch, clock, zernio)

    await call("auth_start_signup")
    await call("auth_wait_for_signup")

    captured = capsys.readouterr()
    for secret in (API_KEY, DEVICE_CODE):
        assert secret not in caplog.text
        assert secret not in captured.out
        assert secret not in captured.err
        assert secret not in repr(flow)


async def test_a_missing_key_error_points_at_the_sign_up_tool() -> None:
    with pytest.raises(ValueError, match="auth_start_signup"):
        server._get_client()
