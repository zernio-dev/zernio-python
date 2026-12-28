"""Tests for Zernio.track() / atrack() on POST /v1/events."""

from __future__ import annotations

import hashlib
import json
import pickle
import uuid
from datetime import datetime, timezone
from types import ModuleType, SimpleNamespace
from typing import TYPE_CHECKING, Any

import httpx
import pytest
import respx

from late import (
    LateAuthenticationError,
    LateTrackError,
    LateValidationError,
    Zernio,
    ZernioTrackError,
)
from late.client import track as track_module

if TYPE_CHECKING:
    from collections.abc import Callable

BASE = "https://zernio.com/api"
EVENTS_URL = f"{BASE}/v1/events"
PROFILE = "66a1f0c2a4b9d3e8f1a2b3c4"
OK = {"eventsReceived": 1, "stored": True, "destinations": [], "testCode": None}


@pytest.fixture
def client() -> Zernio:
    return Zernio(api_key="sk_test")


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Records the sleeps of track() alone: replacing time.sleep itself would
    also count, and speed up, whatever else runs in the process."""
    slept: list[float] = []

    async def fake_async_sleep(seconds: float) -> None:
        slept.append(seconds)

    monkeypatch.setattr(
        track_module, "time", _with_sleep(track_module.time, slept.append)
    )
    monkeypatch.setattr(
        track_module, "asyncio", _with_sleep(track_module.asyncio, fake_async_sleep)
    )
    return slept


def _with_sleep(module: ModuleType, sleep: Callable[..., Any]) -> SimpleNamespace:
    return SimpleNamespace(**{**vars(module), "sleep": sleep})


def sent_body(route: respx.Route, call: int = 0) -> dict[str, Any]:
    return json.loads(route.calls[call].request.content)


def sent_event(route: respx.Route) -> dict[str, Any]:
    return sent_body(route)["events"][0]


class TestRequestBody:
    @respx.mock
    def test_maps_arguments_to_the_events_body(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        event_id = client.track(
            "Purchase",
            profile_id=PROFILE,
            value=49.9,
            currency="EUR",
            order_id="ord_1",
            event_id="evt_1",
            event_time=1798848000,
            user={
                "email": "ana@example.com",
                "phone": "+34 600 000 000",
                "external_id": "cus_9",
                "ip": "203.0.113.7",
                "user_agent": "Mozilla/5.0",
                "fbp": "fb.1.1.1",
                "fbc": "fb.1.1.abc",
                "gclid": "Cj0KCQ",
            },
            platform_data={"content_type": "product"},
        )

        assert event_id == "evt_1"
        assert sent_body(route) == {
            "profileId": PROFILE,
            "events": [
                {
                    "eventName": "Purchase",
                    "eventTime": 1798848000,
                    "eventId": "evt_1",
                    "value": 49.9,
                    "currency": "EUR",
                    "user": {
                        "email": "ana@example.com",
                        "phone": "+34 600 000 000",
                        "externalId": "cus_9",
                        "ipAddress": "203.0.113.7",
                        "userAgent": "Mozilla/5.0",
                        "clickIds": {
                            "fbp": "fb.1.1.1",
                            "fbc": "fb.1.1.abc",
                            "gclid": "Cj0KCQ",
                        },
                    },
                    "platformData": {"content_type": "product", "order_id": "ord_1"},
                }
            ],
        }

    @respx.mock
    def test_profile_id_from_environment(
        self, client: Zernio, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("ZERNIO_PROFILE_ID", PROFILE)
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        client.track("Lead", user={"email": "ana@example.com"})

        assert sent_body(route)["profileId"] == PROFILE

    def test_missing_profile_id_fails_before_sending(
        self, client: Zernio, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("ZERNIO_PROFILE_ID", raising=False)
        with pytest.raises(LateValidationError, match="ZERNIO_PROFILE_ID") as info:
            client.track("Lead")
        assert info.value.field == "profile_id"

    @respx.mock
    def test_event_time_defaults_to_now_and_accepts_datetime(
        self, client: Zernio
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        client.track(
            "Lead",
            profile_id=PROFILE,
            event_time=datetime(2027, 1, 1, tzinfo=timezone.utc),
        )

        assert sent_event(route)["eventTime"] == 1798761600

    def test_naive_datetime_is_refused(self, client: Zernio) -> None:
        with pytest.raises(LateValidationError, match="timezone") as info:
            client.track("Lead", profile_id=PROFILE, event_time=datetime(2027, 1, 1))
        assert info.value.field == "event_time"

    @respx.mock
    def test_event_time_in_milliseconds_is_refused_before_sending(
        self, client: Zernio
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        with pytest.raises(LateValidationError) as info:
            client.track("Lead", profile_id=PROFILE, event_time=1798848000000)

        assert info.value.field == "event_time"
        assert "milliseconds" in str(info.value)
        assert not route.called

    @respx.mock
    def test_event_time_at_the_seconds_ceiling_is_sent(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        client.track("Lead", profile_id=PROFILE, event_time=100_000_000_000)

        assert sent_event(route)["eventTime"] == 100_000_000_000

    @respx.mock
    def test_event_time_as_a_numeric_string_is_sent_as_seconds(
        self, client: Zernio
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        client.track(
            "Lead",
            profile_id=PROFILE,
            event_time="1798848000",  # type: ignore[arg-type]
        )

        assert sent_event(route)["eventTime"] == 1798848000

    @respx.mock
    def test_event_time_that_is_not_a_number_is_refused(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        with pytest.raises(LateValidationError) as info:
            client.track("Lead", profile_id=PROFILE, event_time=float("nan"))

        assert info.value.field == "event_time"
        assert not route.called

    @respx.mock
    def test_blank_order_id_and_action_source_are_left_out(
        self, client: Zernio
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        client.track("Purchase", profile_id=PROFILE, order_id=" ", action_source="")

        assert "platformData" not in sent_event(route)
        assert "actionSource" not in sent_event(route)

    @respx.mock
    def test_every_click_id_of_track_user_goes_to_click_ids(
        self, client: Zernio
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        client.track("Lead", profile_id=PROFILE, user={"dclid": "d1", "uid2": "u2"})

        assert sent_event(route)["user"] == {"clickIds": {"dclid": "d1", "uid2": "u2"}}


class TestUserNormalization:
    """The API hashes PII itself (libs/conversions/normalizer.ts): send plain values."""

    @respx.mock
    def test_plain_values_are_sent_unhashed_and_trimmed(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        client.track(
            "Lead",
            profile_id=PROFILE,
            user={
                "email": "  Ana.Garcia+shop@Gmail.com ",
                "phone": " +1 (415) 555-1234 ",
                "first_name": "O'Brien",
                "country": "",
                "city": None,  # type: ignore[typeddict-item]
            },
        )

        assert sent_event(route)["user"] == {
            "email": "Ana.Garcia+shop@Gmail.com",
            "phone": "+1 (415) 555-1234",
            "firstName": "O'Brien",
        }

    @pytest.mark.parametrize(
        ("key", "plain"),
        [("email", "ana@example.com"), ("phone", "14155551234")],
    )
    def test_prehashed_email_or_phone_is_refused(
        self, client: Zernio, key: str, plain: str
    ) -> None:
        # The API would drop a hashed email (no "@") and re-hash the digits of a
        # hashed phone, so the event could never match.
        hashed = hashlib.sha256(plain.encode()).hexdigest()
        with pytest.raises(LateValidationError, match="SHA-256") as info:
            client.track("Lead", profile_id=PROFILE, user={key: hashed})
        assert info.value.field == f"user.{key}"

    @respx.mock
    def test_hashed_external_id_is_sent_as_is(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))
        hashed = hashlib.sha256(b"cus_9").hexdigest()

        client.track("Lead", profile_id=PROFILE, user={"external_id": hashed})

        assert sent_event(route)["user"] == {"externalId": hashed}

    def test_unknown_user_key_names_the_allowed_ones(self, client: Zernio) -> None:
        with pytest.raises(LateValidationError, match="unknown key 'mail'") as info:
            client.track("Lead", profile_id=PROFILE, user={"mail": "a@b.co"})  # type: ignore[typeddict-unknown-key]
        assert "email" in str(info.value)
        assert info.value.field == "user.mail"


class TestEventId:
    @respx.mock
    def test_generates_a_uuid4_when_none_is_given(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        event_id = client.track("Lead", profile_id=PROFILE)

        assert uuid.UUID(event_id).version == 4
        assert sent_event(route)["eventId"] == event_id

    @respx.mock
    def test_each_call_gets_a_new_event_id(self, client: Zernio) -> None:
        respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        first = client.track("Lead", profile_id=PROFILE)
        second = client.track("Lead", profile_id=PROFILE)

        assert first != second

    @respx.mock
    def test_keeps_the_given_event_id(self, client: Zernio) -> None:
        respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        assert (
            client.track("Lead", profile_id=PROFILE, event_id="order_42") == "order_42"
        )

    @respx.mock
    def test_defaults_to_the_order_id(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        event_id = client.track("Purchase", profile_id=PROFILE, order_id=" ord_7 ")

        assert event_id == "ord_7"
        assert sent_event(route)["eventId"] == "ord_7"
        assert sent_event(route)["platformData"] == {"order_id": "ord_7"}

    @respx.mock
    def test_given_event_id_wins_over_the_order_id(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        event_id = client.track(
            "Purchase", profile_id=PROFILE, order_id="ord_7", event_id="evt_7"
        )

        assert event_id == "evt_7"
        assert sent_event(route)["platformData"] == {"order_id": "ord_7"}

    @respx.mock
    def test_a_numeric_order_id_becomes_a_string_event_id(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        event_id = client.track(
            "Purchase",
            profile_id=PROFILE,
            order_id=1042,  # type: ignore[arg-type]
        )

        assert event_id == "1042"
        assert sent_event(route)["eventId"] == "1042"


class TestRetries:
    @respx.mock
    def test_retries_5xx_with_the_same_idempotency_key(
        self, client: Zernio, no_sleep: list[float]
    ) -> None:
        route = respx.post(EVENTS_URL).mock(
            side_effect=[
                httpx.Response(502),
                httpx.Response(503, json={"error": "busy"}),
                httpx.Response(200, json=OK),
            ]
        )

        client.track("Lead", profile_id=PROFILE, event_id="evt_1")

        assert route.call_count == 3
        keys = {call.request.headers["Idempotency-Key"] for call in route.calls}
        request_ids = {call.request.headers["x-request-id"] for call in route.calls}
        assert len(keys) == 1
        assert len(request_ids) == 1
        assert {sent_body(route, i)["events"][0]["eventId"] for i in range(3)} == {
            "evt_1"
        }
        assert len(no_sleep) == 2
        assert 0 <= no_sleep[0] <= 0.5
        assert 0 <= no_sleep[1] <= 1.0

    @respx.mock
    def test_429_waits_for_retry_after(
        self, client: Zernio, no_sleep: list[float]
    ) -> None:
        respx.post(EVENTS_URL).mock(
            side_effect=[
                httpx.Response(
                    429, headers={"Retry-After": "2"}, json={"error": "slow"}
                ),
                httpx.Response(200, json=OK),
            ]
        )

        client.track("Lead", profile_id=PROFILE)

        assert no_sleep == [2.0]

    @respx.mock
    def test_503_retry_after_is_respected(
        self, client: Zernio, no_sleep: list[float]
    ) -> None:
        respx.post(EVENTS_URL).mock(
            side_effect=[
                httpx.Response(503, headers={"Retry-After": "1"}),
                httpx.Response(200, json=OK),
            ]
        )

        client.track("Lead", profile_id=PROFILE)

        assert no_sleep == [1.0]

    @respx.mock
    def test_long_retry_after_raises_instead_of_blocking(
        self, client: Zernio, no_sleep: list[float]
    ) -> None:
        route = respx.post(EVENTS_URL).mock(
            return_value=httpx.Response(
                429,
                headers={"Retry-After": "120"},
                json={"error": "Rate limit exceeded", "code": "rate_limited"},
            )
        )

        with pytest.raises(LateTrackError) as info:
            client.track("Lead", profile_id=PROFILE)

        assert route.call_count == 1
        assert no_sleep == []
        assert info.value.retry_after == 120
        assert "retry after 120s" in str(info.value)

    @respx.mock
    def test_retries_timeouts_and_connection_errors(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(
            side_effect=[
                httpx.ReadTimeout("slow"),
                httpx.ConnectError("down"),
                httpx.Response(200, json=OK),
            ]
        )

        client.track("Lead", profile_id=PROFILE)

        assert route.call_count == 3

    @respx.mock
    def test_retries_409_while_the_same_key_is_processing(
        self, client: Zernio, no_sleep: list[float]
    ) -> None:
        route = respx.post(EVENTS_URL).mock(
            side_effect=[httpx.Response(409), httpx.Response(200, json=OK)]
        )

        client.track("Lead", profile_id=PROFILE)

        assert route.call_count == 2
        assert 5 <= no_sleep[0] <= 6

    @respx.mock
    def test_409_after_retries_says_resending_is_safe(self, client: Zernio) -> None:
        respx.post(EVENTS_URL).mock(return_value=httpx.Response(409))

        with pytest.raises(LateTrackError) as info:
            client.track("Lead", profile_id=PROFILE)

        assert "same event_id is safe" in str(info.value)

    @respx.mock
    def test_unreadable_answer_raises_track_error(self, client: Zernio) -> None:
        respx.post(EVENTS_URL).mock(
            return_value=httpx.Response(
                200, content=b"{trunc", headers={"content-type": "application/json"}
            )
        )

        with pytest.raises(LateTrackError, match="Could not read") as info:
            client.track("Lead", profile_id=PROFILE, event_id="e1")

        assert info.value.event_id == "e1"

    @respx.mock
    def test_gives_up_after_three_attempts(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(
            return_value=httpx.Response(500, json={"error": "Internal error"})
        )

        with pytest.raises(LateTrackError) as info:
            client.track("Lead", profile_id=PROFILE, event_id="evt_1")

        assert route.call_count == 3
        assert info.value.attempts == 3
        assert info.value.status_code == 500
        assert "gave up after 3 attempts" in str(info.value)
        assert "same event_id is safe" in str(info.value)

    @respx.mock
    def test_unreachable_api_raises_track_error_without_status(
        self, client: Zernio
    ) -> None:
        respx.post(EVENTS_URL).mock(side_effect=httpx.ConnectError("down"))

        with pytest.raises(LateTrackError) as info:
            client.track("Lead", profile_id=PROFILE)

        assert info.value.status_code is None
        assert "Could not reach the Zernio API" in str(info.value)

    @respx.mock
    @pytest.mark.parametrize("status", [400, 404, 422])
    def test_never_retries_a_refused_event(self, client: Zernio, status: int) -> None:
        route = respx.post(EVENTS_URL).mock(
            return_value=httpx.Response(status, json={"error": "no"})
        )

        with pytest.raises(LateTrackError):
            client.track("Lead", profile_id=PROFILE)

        assert route.call_count == 1


class TestErrors:
    @respx.mock
    def test_validation_error_names_the_track_argument(self, client: Zernio) -> None:
        respx.post(EVENTS_URL).mock(
            return_value=httpx.Response(
                400,
                json={
                    "error": "Use a three-letter currency code",
                    "type": "invalid_request_error",
                    "code": "invalid_field_value",
                    "param": "events.0.currency",
                },
            )
        )

        with pytest.raises(ZernioTrackError) as info:
            client.track("Purchase", profile_id=PROFILE, currency="EURO", event_id="e1")

        error = info.value
        assert error.status_code == 400
        assert error.code == "invalid_field_value"
        assert error.field == "currency"
        assert error.message == "Use a three-letter currency code"
        assert str(error) == (
            "[400] Use a three-letter currency code "
            "(field: currency; code: invalid_field_value). event_id=e1"
        )

    @pytest.mark.parametrize(
        ("param", "field"),
        [
            ("profileId", "profile_id"),
            ("events.0.eventName", "event_name"),
            ("events.0.user.ipAddress", "user.ip"),
            ("events.0.user.clickIds.gclid", "user.gclid"),
            ("events.0.platformData.order_id", "order_id"),
            ("events.0.campaign.id", "campaign.id"),
            ("test_event_code", "test_event_code"),
        ],
    )
    def test_api_params_map_to_track_arguments(self, param: str, field: str) -> None:
        assert track_module._sdk_field(param) == field

    def test_track_error_survives_pickling(self) -> None:
        error = LateTrackError(
            "no",
            event_id="e1",
            attempts=2,
            status_code=400,
            details={"code": "invalid_field_value"},
            field="currency",
        )

        copy = pickle.loads(pickle.dumps(error))

        assert str(copy) == str(error)
        assert (copy.event_id, copy.code, copy.field) == (
            "e1",
            "invalid_field_value",
            "currency",
        )

    @respx.mock
    def test_authentication_errors_keep_their_type(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(
            return_value=httpx.Response(
                401, json={"error": "Invalid API key", "code": "invalid_credentials"}
            )
        )

        with pytest.raises(LateAuthenticationError):
            client.track("Lead", profile_id=PROFILE)

        assert route.call_count == 1

    @respx.mock
    def test_destination_failures_are_logged(
        self, client: Zernio, caplog: pytest.LogCaptureFixture
    ) -> None:
        respx.post(EVENTS_URL).mock(
            return_value=httpx.Response(
                200,
                json={
                    **OK,
                    "warnings": [
                        {"code": "no_destination", "message": "No rule took it"}
                    ],
                    "destinations": [
                        {
                            "platform": "metaads",
                            "destinationId": "px_1",
                            "eventsFailed": 1,
                            "failures": [{"message": "Invalid parameter"}],
                        },
                        {
                            "platform": "tiktokads",
                            "destinationId": "tt_1",
                            "eventsFailed": 2,
                            "failures": [{"code": "x"}],
                        },
                        {
                            "platform": "googleads",
                            "destinationId": "ca_1",
                            "eventsSent": 1,
                        },
                    ],
                },
            )
        )

        with caplog.at_level("WARNING", logger="late.track"):
            client.track("Lead", profile_id=PROFILE, event_id="e1")

        # caplog holds every logger's records, not only those of late.track.
        logged = [r.getMessage() for r in caplog.records if r.name == "late.track"]
        assert logged == [
            "track e1: No rule took it",
            "track e1: metaads destination px_1 did not take the event: Invalid parameter",
            "track e1: tiktokads destination tt_1 did not take the event: 2 failed",
        ]


class TestAsync:
    @respx.mock
    async def test_atrack_sends_and_returns_the_event_id(self, client: Zernio) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        event_id = await client.atrack(
            "Purchase", profile_id=PROFILE, value=10, user={"email": "a@b.co"}
        )

        assert sent_event(route)["eventId"] == event_id
        assert sent_event(route)["user"] == {"email": "a@b.co"}

    @respx.mock
    async def test_atrack_retries_then_raises(
        self, client: Zernio, no_sleep: list[float]
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(503))

        with pytest.raises(LateTrackError):
            await client.atrack("Lead", profile_id=PROFILE)

        assert route.call_count == 3
        assert len(no_sleep) == 2

    @respx.mock
    async def test_atrack_defaults_the_event_id_to_the_order_id(
        self, client: Zernio
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        event_id = await client.atrack("Purchase", profile_id=PROFILE, order_id="ord_8")

        assert event_id == "ord_8"
        assert sent_event(route)["eventId"] == "ord_8"

    @respx.mock
    async def test_atrack_refuses_milliseconds_before_sending(
        self, client: Zernio
    ) -> None:
        route = respx.post(EVENTS_URL).mock(return_value=httpx.Response(200, json=OK))

        with pytest.raises(LateValidationError) as info:
            await client.atrack("Lead", profile_id=PROFILE, event_time=1798848000000)

        assert info.value.field == "event_time"
        assert not route.called
