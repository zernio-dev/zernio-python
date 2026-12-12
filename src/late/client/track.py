"""
``track()``: send one conversion event to ``POST /v1/events``.

Hand-written: the generators never touch this file.
"""

from __future__ import annotations

import asyncio
import logging
import os
import random
import re
import time
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any, TypedDict

import httpx

from .base import BaseClient, _retry_after_seconds, _with_request_id
from .exceptions import (
    LateAPIError,
    LateAuthenticationError,
    LateForbiddenError,
    LateRateLimitError,
    LateTrackError,
    LateValidationError,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

logger = logging.getLogger("late.track")

EVENTS_PATH = "/v1/events"
TRACK_MAX_ATTEMPTS = 3
_BACKOFF_BASE_SECONDS = 0.5
_BACKOFF_CAP_SECONDS = 8.0
# Waiting out a longer Retry-After would hold the caller's request handler on
# top of up to 3 request timeouts: raise instead and let the caller decide.
_MAX_RETRY_AFTER_SECONDS = 30.0
# A 409 means the first attempt (often one that timed out client-side) still
# runs on the server; retrying within a second would only collect more 409s.
_IN_FLIGHT_BACKOFF_SECONDS = 5.0


class TrackUser(TypedDict, total=False):
    """Who converted. Send plain values: Zernio hashes them per platform."""

    email: str
    phone: str
    external_id: str
    first_name: str
    last_name: str
    ip: str
    user_agent: str
    country: str
    city: str
    state: str
    zip: str
    dob: str
    gender: str
    lead_id: str
    visitor_id: str
    fbc: str
    fbp: str
    gclid: str
    gbraid: str
    wbraid: str
    li_fat_id: str
    ttclid: str
    ttp: str
    epik: str
    rdt_cid: str
    rdt_uuid: str
    twclid: str
    msclkid: str
    sccid: str
    scid: str
    aleid: str
    alart: str
    axwrt: str
    tblci: str
    ob_click_id: str
    irclickid: str
    awc: str
    dclid: str
    tdid: str
    uid2: str


_USER_FIELDS = {
    "email": "email",
    "phone": "phone",
    "external_id": "externalId",
    "first_name": "firstName",
    "last_name": "lastName",
    "ip": "ipAddress",
    "user_agent": "userAgent",
    "country": "country",
    "city": "city",
    "state": "state",
    "zip": "zip",
    "dob": "dob",
    "gender": "gender",
    "lead_id": "leadId",
    "visitor_id": "visitorId",
}

_CLICK_ID_FIELDS = TrackUser.__optional_keys__ - _USER_FIELDS.keys()

_EVENT_FIELDS = {
    "eventName": "event_name",
    "eventTime": "event_time",
    "eventId": "event_id",
    "sourceUrl": "source_url",
    "actionSource": "action_source",
    "platformData": "platform_data",
}
_REQUEST_FIELDS = {"profileId": "profile_id", "testCode": "test_code"}
_API_USER_FIELDS = {api: sdk for sdk, api in _USER_FIELDS.items()}

_SHA256_HEX = re.compile(r"^[0-9a-fA-F]{64}$")
# The Node SDK refuses the same times: keep both SDKs on one threshold.
_UNIX_SECONDS_CEILING = 1e11


def _clean(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip() or None
    return value


def _reject_prehashed(sdk_key: str, value: str) -> None:
    # The API hashes email and phone itself and has no pre-hashed input: a
    # hashed email has no "@" and is dropped, and a hashed phone is cut down to
    # its digits and hashed again, so neither ever matches.
    if sdk_key in ("email", "phone") and _SHA256_HEX.match(value):
        raise LateValidationError(
            f"user['{sdk_key}'] looks like a SHA-256 hash. Send the plain {sdk_key}: "
            "Zernio normalizes and hashes it for each platform before it leaves "
            "Zernio, and a hashed value cannot match.",
            field=f"user.{sdk_key}",
        )


def build_user(user: Mapping[str, Any] | None) -> dict[str, Any]:
    """Map ``TrackUser`` keys to the API's ``user`` object, plain values trimmed."""
    api_user: dict[str, Any] = {}
    click_ids: dict[str, Any] = {}
    for sdk_key, raw in (user or {}).items():
        value = _clean(raw)
        if value is None:
            continue
        if isinstance(value, str):
            _reject_prehashed(sdk_key, value)
        if sdk_key in _USER_FIELDS:
            api_user[_USER_FIELDS[sdk_key]] = value
        elif sdk_key in _CLICK_ID_FIELDS:
            click_ids[sdk_key] = value
        else:
            known = ", ".join(sorted({*_USER_FIELDS, *_CLICK_ID_FIELDS}))
            raise LateValidationError(
                f"user has an unknown key '{sdk_key}'. Use one of: {known}.",
                field=f"user.{sdk_key}",
            )
    if click_ids:
        api_user["clickIds"] = click_ids
    return api_user


def _unix_seconds(event_time: float | datetime | None) -> int:
    if event_time is None:
        return int(time.time())
    if isinstance(event_time, datetime):
        if event_time.tzinfo is None:
            raise LateValidationError(
                "event_time is a datetime without a timezone, which Python reads as "
                "this server's local time. Pass an aware datetime, e.g. "
                "datetime.now(timezone.utc), or unix seconds.",
                field="event_time",
            )
        return int(event_time.timestamp())
    try:
        seconds = int(event_time)
    except (TypeError, ValueError, OverflowError):
        raise LateValidationError(
            f"event_time {event_time!r} is not a time. Pass unix seconds or an aware "
            "datetime.",
            field="event_time",
        ) from None
    if seconds > _UNIX_SECONDS_CEILING:
        raise LateValidationError(
            "event_time looks like milliseconds. Pass unix seconds or a datetime.",
            field="event_time",
        )
    return seconds


def _resolve_profile_id(profile_id: str | None) -> str:
    resolved = profile_id or os.environ.get("ZERNIO_PROFILE_ID")
    if not resolved:
        raise LateValidationError(
            "profile_id is required: pass profile_id= or set the ZERNIO_PROFILE_ID "
            "environment variable. It is the profile whose destinations get the event.",
            field="profile_id",
        )
    return resolved


def build_events_body(
    event_name: str,
    *,
    profile_id: str | None,
    event_id: str | None,
    event_time: float | datetime | None,
    value: float | None,
    currency: str | None,
    order_id: str | None,
    user: Mapping[str, Any] | None,
    source_url: str | None,
    action_source: str | None,
    items: list[dict[str, Any]] | None,
    consent: Mapping[str, str] | None,
    platform_data: Mapping[str, Any] | None,
    test_code: str | None,
) -> tuple[str, dict[str, Any]]:
    """Return the event id and the ``POST /v1/events`` body for one event."""
    order_id = _clean(order_id)
    default_event_id = str(order_id) if order_id else str(uuid.uuid4())
    resolved_event_id = _clean(event_id) or default_event_id
    merged_platform_data = dict(platform_data or {})
    if order_id:
        merged_platform_data["order_id"] = order_id
    event = {
        "eventName": event_name,
        "eventTime": _unix_seconds(event_time),
        "eventId": resolved_event_id,
        "user": build_user(user),
        "value": value,
        "currency": _clean(currency),
        "sourceUrl": _clean(source_url),
        "actionSource": _clean(action_source),
        "items": items,
        "consent": dict(consent) if consent else None,
        "platformData": merged_platform_data or None,
    }
    body = {
        "profileId": _resolve_profile_id(profile_id),
        "events": [{k: v for k, v in event.items() if v is not None}],
        "testCode": _clean(test_code),
    }
    return resolved_event_id, {k: v for k, v in body.items() if v is not None}


def _sdk_field(param: str | None) -> str | None:
    """``events.0.user.ipAddress`` -> ``user.ip``: the argument of ``track()``."""
    if not param:
        return None
    parts = param.split(".")
    if parts[0] in _REQUEST_FIELDS:
        return _REQUEST_FIELDS[parts[0]]
    if parts[0] != "events" or len(parts) < 3:
        return param
    head, rest = parts[2], parts[3:]
    if head == "user" and rest:
        if rest[0] == "clickIds":
            return ".".join(["user", *rest[1:]])
        return ".".join(["user", _API_USER_FIELDS.get(rest[0], rest[0]), *rest[1:]])
    if head == "platformData" and rest == ["order_id"]:
        return "order_id"
    return ".".join([_EVENT_FIELDS.get(head, head), *rest])


def _is_retryable(error: Exception) -> bool:
    if isinstance(error, (LateAuthenticationError, LateForbiddenError)):
        return False
    if isinstance(error, LateRateLimitError):
        return True
    if isinstance(error, LateAPIError):
        status = error.status_code or 0
        # 409: the same Idempotency-Key is still being processed.
        return status >= 500 or status == 409
    return isinstance(error, (httpx.TimeoutException, httpx.TransportError))


def retry_delay(
    error: Exception, attempt: int, retry_after: float | None = None
) -> float | None:
    """Seconds to wait before attempt ``attempt + 1``, or None to stop."""
    if attempt + 1 >= TRACK_MAX_ATTEMPTS or not _is_retryable(error):
        return None
    if retry_after is not None:
        return None if retry_after > _MAX_RETRY_AFTER_SECONDS else float(retry_after)
    if isinstance(error, LateAPIError) and error.status_code == 409:
        return _IN_FLIGHT_BACKOFF_SECONDS * 2**attempt + random.uniform(0, 1)
    ceiling = min(_BACKOFF_CAP_SECONDS, _BACKOFF_BASE_SECONDS * 2**attempt)
    return random.uniform(0, ceiling)


def to_track_error(
    error: Exception,
    *,
    event_id: str,
    attempts: int,
    retry_after: float | None = None,
) -> Exception:
    """The exception ``track()`` raises once it stops retrying ``error``."""
    if isinstance(error, (LateAuthenticationError, LateForbiddenError)):
        return error
    if isinstance(error, LateAPIError):
        details = error.details
        return LateTrackError(
            error.message,
            status_code=error.status_code,
            details=details,
            event_id=event_id,
            field=_sdk_field(details.get("param")),
            attempts=attempts,
            retry_after=retry_after,
        )
    problem = (
        "Could not reach the Zernio API"
        if isinstance(error, httpx.TransportError)
        else "Could not read the Zernio API's answer"
    )
    return LateTrackError(f"{problem}: {error}", event_id=event_id, attempts=attempts)


def _log_delivery_problems(event_id: str, response: dict[str, Any]) -> None:
    for warning in response.get("warnings") or []:
        logger.warning("track %s: %s", event_id, warning.get("message"))
    for destination in response.get("destinations") or []:
        problem = destination.get("error") or _failures_text(destination)
        if problem:
            logger.warning(
                "track %s: %s destination %s did not take the event: %s",
                event_id,
                destination.get("platform"),
                destination.get("destinationId"),
                problem,
            )


def _failures_text(destination: dict[str, Any]) -> str | None:
    if not destination.get("eventsFailed"):
        return None
    messages = [f.get("message") for f in destination.get("failures") or []]
    known = [m for m in messages if m]
    return "; ".join(known) if known else f"{destination['eventsFailed']} failed"


def _idempotent_headers() -> dict[str, str]:
    # Unlike BaseClient, track() retries a POST that timed out: every attempt
    # carries the same Idempotency-Key, so the API replays the first answer (or
    # 409 while it runs) instead of sending the event again. A key per call, not
    # per event_id: resending an event_id with a corrected body must not 422.
    return _with_request_id({"Idempotency-Key": str(uuid.uuid4())})


class TrackingClient(BaseClient):
    """Adds ``track()`` / ``atrack()`` to the client."""

    def track(
        self,
        event_name: str,
        *,
        profile_id: str | None = None,
        value: float | None = None,
        currency: str | None = None,
        order_id: str | None = None,
        event_id: str | None = None,
        event_time: float | datetime | None = None,
        user: TrackUser | Mapping[str, Any] | None = None,
        source_url: str | None = None,
        action_source: str | None = None,
        items: list[dict[str, Any]] | None = None,
        consent: Mapping[str, str] | None = None,
        platform_data: Mapping[str, Any] | None = None,
        test_code: str | None = None,
    ) -> str:
        """
        Send one conversion event to every destination of the profile.

        Args:
            event_name: ``Purchase``, ``Lead``, ``CompleteRegistration``... or a custom name
            profile_id: Profile whose destinations get the event
                        (default: the ZERNIO_PROFILE_ID environment variable)
            value: Conversion value, in ``currency``
            currency: ISO 4217 code, e.g. ``"EUR"``
            order_id: Your order id, sent as ``platformData.order_id``; also the
                      default ``event_id``
            event_id: Dedup key shared with your pixel
                      (default: ``order_id``, else a new UUID4)
            event_time: When it happened, unix seconds (not milliseconds) or an
                        aware datetime (default: now)
            user: Who converted, plain values (see ``TrackUser``). Zernio hashes
                  email, phone and names per platform; never hash them yourself.
            source_url: Page where it happened, with its UTM tags and click ids
            action_source: ``web``, ``app``, ``offline``, ``crm``, ``phone_call``...
            items: Order lines: ``id``, ``name``, ``price``, ``quantity``, ``category``
            consent: Google Consent Mode signals, e.g. ``{"adUserData": "GRANTED"}``
            platform_data: Extra platform fields Zernio does not map yet
            test_code: Send to each platform's test mode; the event is not stored

        Returns:
            The event id: yours, else ``order_id``, else a generated UUID4.

        Raises:
            LateValidationError: An argument is wrong before anything is sent.
            LateTrackError: The API refused the event, or kept failing after
                            3 attempts. ``code``, ``field`` and ``message`` say
                            what to fix.
            LateAuthenticationError, LateForbiddenError: The API key is wrong
                            or lacks the Ads add-on.
        """
        event_id, body = build_events_body(
            event_name,
            profile_id=profile_id,
            event_id=event_id,
            event_time=event_time,
            value=value,
            currency=currency,
            order_id=order_id,
            user=user,
            source_url=source_url,
            action_source=action_source,
            items=items,
            consent=consent,
            platform_data=platform_data,
            test_code=test_code,
        )
        headers = _idempotent_headers()
        with self._sync_client() as http:
            for attempt in range(TRACK_MAX_ATTEMPTS):
                retry_after = None
                try:
                    raw = http.post(EVENTS_PATH, json=body, headers=headers)
                    retry_after = _retry_after_seconds(raw.headers.get("Retry-After"))
                    response = self._handle_response(raw)
                except (LateAPIError, httpx.HTTPError, ValueError) as error:
                    delay = retry_delay(error, attempt, retry_after)
                    if delay is None:
                        raise to_track_error(
                            error,
                            event_id=event_id,
                            attempts=attempt + 1,
                            retry_after=retry_after,
                        ) from error
                    time.sleep(delay)
                    continue
                _log_delivery_problems(event_id, response)
                return event_id
        raise AssertionError("unreachable")  # pragma: no cover

    async def atrack(
        self,
        event_name: str,
        *,
        profile_id: str | None = None,
        value: float | None = None,
        currency: str | None = None,
        order_id: str | None = None,
        event_id: str | None = None,
        event_time: float | datetime | None = None,
        user: TrackUser | Mapping[str, Any] | None = None,
        source_url: str | None = None,
        action_source: str | None = None,
        items: list[dict[str, Any]] | None = None,
        consent: Mapping[str, str] | None = None,
        platform_data: Mapping[str, Any] | None = None,
        test_code: str | None = None,
    ) -> str:
        """Async ``track()``: same arguments, return value and errors."""
        event_id, body = build_events_body(
            event_name,
            profile_id=profile_id,
            event_id=event_id,
            event_time=event_time,
            value=value,
            currency=currency,
            order_id=order_id,
            user=user,
            source_url=source_url,
            action_source=action_source,
            items=items,
            consent=consent,
            platform_data=platform_data,
            test_code=test_code,
        )
        headers = _idempotent_headers()
        request_headers = (
            self._merge_headers(self._headers, headers)
            if self._async_client_override is not None
            else headers
        )
        request_url = self._async_request_url(EVENTS_PATH)
        request_kwargs: dict[str, Any] = {"json": body, "headers": request_headers}
        if self._async_client_override is not None:
            request_kwargs["timeout"] = self.timeout
        async with self._async_client() as http:
            for attempt in range(TRACK_MAX_ATTEMPTS):
                retry_after = None
                try:
                    raw = await http.post(request_url, **request_kwargs)
                    retry_after = _retry_after_seconds(raw.headers.get("Retry-After"))
                    response = self._handle_response(raw)
                except (LateAPIError, httpx.HTTPError, ValueError) as error:
                    delay = retry_delay(error, attempt, retry_after)
                    if delay is None:
                        raise to_track_error(
                            error,
                            event_id=event_id,
                            attempts=attempt + 1,
                            retry_after=retry_after,
                        ) from error
                    await asyncio.sleep(delay)
                    continue
                _log_delivery_problems(event_id, response)
                return event_id
        raise AssertionError("unreachable")  # pragma: no cover
