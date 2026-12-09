"""Sign-up handoff: Zernio's device authorization flow as two MCP tools.

An agent cannot create a Zernio account: a person signs up in a browser.
auth_start_signup calls POST /api/auth/cli/initiate and gives the agent the
browserUrl to show the user; auth_wait_for_signup polls GET /api/auth/cli/poll
until the user approves, declines, or the session expires, and hands back the
sk_ key once (https://docs.zernio.com/guides/agent-sign-up).

The device code and the key are secrets. Nothing here logs, prints or puts
them in an exception message, and the classes that hold them keep them out of
their repr. The device code never leaves this process.
"""

from __future__ import annotations

import asyncio
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

import httpx

if TYPE_CHECKING:
    from collections.abc import Callable

DEFAULT_API_BASE = "https://zernio.com/api"
DEFAULT_DEVICE_NAME = "Zernio MCP"

# The server keeps a device session 60 minutes after initiate and starts the
# 60 minutes again each time the user opens the link, up to 24 hours after
# initiate. Initiate's expiresAt is the first expiry; each pending poll carries
# the current one, so the deadline here follows it. The server is the judge:
# the local deadline only decides when to ask it, and only a 410, or a pending
# answer at the deadline that does not move it, ends the session. Network
# errors and 5xx never do. It refuses polls less than 5 seconds apart (it allows 4.5 for jitter).
SESSION_SECONDS = 60 * 60  # when expiresAt is missing or unreadable
MAX_SESSION_SECONDS = 24 * 60 * 60
MAX_WAIT_SECONDS = 15 * 60  # one tool call blocks at most this long
MIN_INTERVAL = 5.0
# Backoff while the user has not approved yet, and on errors.
PENDING_BACKOFF = 1.5
MAX_PENDING_INTERVAL = 15.0
SLOW_DOWN_STEP = 5.0
MAX_ERROR_INTERVAL = 30.0
REQUEST_TIMEOUT = 10.0
DEFAULT_WAIT_SECONDS = 60

START_TOOL = "auth_start_signup"
WAIT_TOOL = "auth_wait_for_signup"


def device_auth_url(path: str) -> str:
    """URL of a device-flow route, from ZERNIO_BASE_URL like the SDK client.

    The routes live under /api/auth/cli, outside /v1, so a base URL that ends
    in /v1 loses it.
    """
    base = (os.getenv("ZERNIO_BASE_URL") or os.getenv("LATE_BASE_URL") or DEFAULT_API_BASE).rstrip("/")
    base = base.removesuffix("/v1")
    return f"{base}/auth/cli/{path}"


def _seconds_until(expires_at: str) -> float:
    try:
        expiry = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return SESSION_SECONDS
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    remaining = (expiry - datetime.now(timezone.utc)).total_seconds()
    return max(0.0, min(remaining, MAX_SESSION_SECONDS))


@dataclass
class PendingSession:
    device_code: str = field(repr=False)
    user_code: str
    browser_url: str
    expires_at: str
    deadline: float  # monotonic time at which the server forgets the session
    interval: float
    last_poll: float | None = None

    def public(self) -> dict[str, Any]:
        return {"browserUrl": self.browser_url, "userCode": self.user_code, "expiresAt": self.expires_at}

    def follow_expiry(self, expires_at: Any, now: float) -> None:
        """Take the expiry a pending poll reports: it moves later when the user opens the link."""
        if isinstance(expires_at, str) and expires_at:
            self.expires_at = expires_at
            self.deadline = now + _seconds_until(expires_at)


@dataclass
class SignupFlow:
    """One sign-up at a time, per process: the local STDIO server serves one user."""

    pending: PendingSession | None = None
    api_key: str | None = field(default=None, repr=False)
    clock: Callable[[], float] = time.monotonic
    sleep: Callable[[float], Any] = asyncio.sleep
    transport: httpx.AsyncBaseTransport | None = None

    def _client(self, user_agent: str) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT,
            transport=self.transport,
            headers={"User-Agent": user_agent},
        )

    async def start(self, *, device_name: str, restart: bool, user_agent: str) -> dict[str, Any]:
        if self.api_key:
            return {"status": "authorized", "next": "This server already holds the key from an earlier sign-up. Call any Zernio tool."}
        live = self.pending
        if live and not restart:
            if live.deadline <= self.clock():
                # Past the expiry known here, but opening the link moves it later on the
                # server: ask once (one poll) before replacing the link the user may be on.
                checked = await self.wait(wait_seconds=0, user_agent=user_agent)
                if checked["status"] != "expired":
                    return checked if checked["status"] != "pending" else self._already_waiting(live)
            else:
                return self._already_waiting(live)
        async with self._client(user_agent) as client:
            response = await client.post(
                device_auth_url("initiate"),
                json={"deviceName": (device_name.strip() or DEFAULT_DEVICE_NAME)[:100]},
            )
        if response.status_code == 429:
            return {"status": "error", "error": "Zernio allows 10 sign-up links per IP address every 10 minutes. Wait a few minutes, then call this again."}
        if response.status_code != 200:
            return {"status": "error", "error": f"Zernio answered HTTP {response.status_code} when starting the sign-up."}
        body = response.json()
        session = PendingSession(
            device_code=body["deviceCode"],
            user_code=body.get("userCode", ""),
            browser_url=body["browserUrl"],
            expires_at=body.get("expiresAt", ""),
            deadline=self.clock() + _seconds_until(body.get("expiresAt", "")),
            interval=max(float(body.get("interval") or MIN_INTERVAL), MIN_INTERVAL),
        )
        self.pending = session
        return {
            "status": "pending",
            **session.public(),
            "next": (
                "Show browserUrl to the user and ask them to open it, sign up or log in, and click Authorize. "
                f"Then call {WAIT_TOOL}. The link expires at expiresAt."
            ),
        }

    @staticmethod
    def _already_waiting(session: PendingSession) -> dict[str, Any]:
        return {
            "status": "pending",
            **session.public(),
            "next": f"A sign-up is already waiting for the user. Show them browserUrl, then call {WAIT_TOOL}.",
        }

    async def wait(self, *, wait_seconds: int, user_agent: str) -> dict[str, Any]:
        if self.api_key:
            return {"status": "authorized", "next": "This server already holds the key from an earlier sign-up. Call any Zernio tool."}
        # Not _live_pending(): past the local deadline the server may still hold the
        # session (the user opened the link since the last poll), so ask it once.
        session = self.pending
        if session is None:
            return {"status": "not_started", "next": f"No sign-up is waiting, or it expired. Call {START_TOOL}."}

        call_deadline = self.clock() + max(0, min(wait_seconds, MAX_WAIT_SECONDS))
        delay = session.interval
        last_error = ""
        async with self._client(user_agent) as client:
            while True:
                now = self.clock()
                due = now if session.last_poll is None else max(now, session.last_poll + delay)
                if session.last_poll is not None and session.last_poll < session.deadline < due:
                    # Backed off past the expiry: poll right at it instead (the server's minimum
                    # interval allowing), so a moved expiry is seen and a passed one confirmed.
                    due = max(now, session.last_poll + MIN_INTERVAL, session.deadline)
                if due > call_deadline:
                    return self._still_waiting(session, last_error)
                if due > now:
                    await self.sleep(due - now)

                try:
                    response = await client.get(
                        device_auth_url("poll"),
                        headers={"Authorization": f"Bearer {session.device_code}"},
                    )
                except httpx.HTTPError as exc:
                    session.last_poll = self.clock()
                    last_error = f"network error ({type(exc).__name__})"
                    delay = session.interval = min(delay * 2, MAX_ERROR_INTERVAL)
                    continue
                session.last_poll = self.clock()

                if response.status_code == 429:
                    delay = session.interval = min(delay + SLOW_DOWN_STEP, MAX_ERROR_INTERVAL)
                    continue
                if response.status_code == 410:
                    self.pending = None
                    return {"status": "expired", "next": f"Zernio no longer knows this sign-up (it expired). Call {START_TOOL} for a new link."}
                if response.status_code != 200:
                    # 5xx, 401 or anything unexpected: keep the session, the server decides
                    # its expiry (410). The caller sees lastError with status pending.
                    last_error = f"HTTP {response.status_code}"
                    delay = session.interval = min(delay * 2, MAX_ERROR_INTERVAL)
                    continue

                body = response.json()
                status = body.get("status")
                if status == "pending":
                    session.follow_expiry(body.get("expiresAt"), self.clock())
                    if self.clock() >= session.deadline:
                        # Pending at or past the expiry with no later one (an older server sends
                        # none): the session is over. Only this ends it locally, never an error.
                        self.pending = None
                        return {"status": "expired", "next": f"The sign-up link expired before the user approved. Call {START_TOOL} for a new one."}
                    delay = session.interval = min(delay * PENDING_BACKOFF, MAX_PENDING_INTERVAL)
                    last_error = ""
                    continue
                self.pending = None
                if status == "denied":
                    return {"status": "denied", "next": "The user declined on the approval page. Ask them what happened before starting again."}
                if status == "authorized" and isinstance(body.get("apiKey"), str) and body["apiKey"]:
                    self.api_key = body["apiKey"]
                    result: dict[str, Any] = {
                        "status": "authorized",
                        "apiKey": self.api_key,
                        "next": (
                            "This is the only time the key is shown. Store it now where the user keeps secrets, "
                            "as ZERNIO_API_KEY (the project's .env, kept out of git, or this MCP server's env config). "
                            "Never print it in chat or logs. This server already uses it for the rest of the session."
                        ),
                    }
                    if body.get("profileId"):
                        result["profileId"] = body["profileId"]
                    return result
                if status == "authorized":
                    return {"status": "error", "error": f"The user approved, but the key was already collected and cannot be shown again. Call {START_TOOL} to mint a new one."}
                return {"status": "error", "error": "Zernio answered the poll with an unknown status."}

    def _still_waiting(self, session: PendingSession, last_error: str) -> dict[str, Any]:
        remaining = max(0, round(session.deadline - self.clock()))
        result: dict[str, Any] = {
            "status": "pending",
            **session.public(),
            "secondsLeft": remaining,
            "next": f"The user has not approved yet. Remind them of browserUrl if needed, then call {WAIT_TOOL} again.",
        }
        if last_error:
            result["lastError"] = last_error
        return result


flow = SignupFlow()
