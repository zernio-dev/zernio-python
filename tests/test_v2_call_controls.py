from __future__ import annotations

import asyncio
import threading
import time

import httpx
import pytest
import respx

from late import Zernio
from late.v2 import send_request as send_module
from late.v2 import wait_for_job as wait_module
from zernio.v2 import (
    AttemptEvent,
    ResponseInfo,
    V2Client,
    ZernioV2Error,
    ZernioV2JobError,
)

BASE = "https://api.zernio.com/v2"
ACCOUNTS = f"{BASE}/accounts"


def ok(request_id: str = "req_ok") -> httpx.Response:
    return httpx.Response(
        200,
        headers={"x-request-id": request_id},
        json={"data": [], "pagination": {"nextCursor": None, "hasMore": False}},
    )


def unavailable(retry_after: str = "1", request_id: str = "req_503") -> httpx.Response:
    return httpx.Response(
        503,
        headers={"Retry-After": retry_after, "x-request-id": request_id},
        json={
            "error": {
                "code": "service_unavailable",
                "type": "api_error",
                "message": "down",
                "retryable": True,
            }
        },
    )


def rate_limited(request_id: str = "req_429") -> httpx.Response:
    return httpx.Response(
        429,
        headers={"Retry-After": "1", "x-request-id": request_id},
        json={
            "error": {
                "code": "rate_limited",
                "type": "rate_limit_error",
                "message": "slow down",
                "retryable": True,
            }
        },
    )


def scoped_429() -> httpx.Response:
    return httpx.Response(
        429,
        headers={"Retry-After": "2"},
        json={
            "error": {
                "code": "rate_limited",
                "type": "rate_limit_error",
                "message": "slow down",
                "retryable": True,
                "details": {"scope": "minute"},
            }
        },
    )


@pytest.fixture
def waits(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    recorded: list[float] = []

    def fake_sleep(seconds: float, _cancel: object) -> None:
        recorded.append(seconds)

    async def fake_asleep(seconds: float, _cancel: object) -> None:
        recorded.append(seconds)

    for module in (send_module, wait_module):
        monkeypatch.setattr(module, "sleep", fake_sleep)
        monkeypatch.setattr(module, "asleep", fake_asleep)
    return recorded


@pytest.fixture
def v2() -> V2Client:
    return Zernio(api_key="sk_test").v2


def assert_cancelled_after_503(error: ZernioV2Error) -> None:
    assert error.code == "cancelled"
    assert error.type == "cancelled"
    assert error.retryable is False
    assert error.request_id == "req_503"
    assert isinstance(error.__cause__, ZernioV2Error)
    assert error.__cause__.status == 503


@respx.mock
def test_cancel_during_a_retry_sleep_keeps_the_last_error(v2: V2Client) -> None:
    route = respx.get(ACCOUNTS).mock(return_value=unavailable(retry_after="30"))
    cancel = threading.Event()
    timer = threading.Timer(0.05, cancel.set)
    timer.start()
    started = time.monotonic()
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(cancel=cancel)
    assert time.monotonic() - started < 5
    assert_cancelled_after_503(caught.value)
    assert route.call_count == 1


async def test_async_cancel_during_a_retry_sleep_keeps_the_last_error() -> None:
    cancel = threading.Event()
    with respx.mock:
        route = respx.get(ACCOUNTS).mock(return_value=unavailable(retry_after="30"))
        asyncio.get_running_loop().call_later(0.05, cancel.set)
        with pytest.raises(ZernioV2Error) as caught:
            await Zernio(api_key="k").v2.accounts.alist_accounts(cancel=cancel)
    assert_cancelled_after_503(caught.value)
    assert route.call_count == 1


@respx.mock
def test_cancel_before_any_attempt_is_unchanged(v2: V2Client) -> None:
    cancel = threading.Event()
    cancel.set()
    route = respx.get(ACCOUNTS).mock(return_value=ok())
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(cancel=cancel)
    assert caught.value.code == "cancelled"
    assert caught.value.request_id is None
    assert caught.value.__cause__ is None
    assert not route.called


def assert_deadline_after_503(error: ZernioV2Error, budget: str = "2 s") -> None:
    assert error.code == "deadline_exceeded"
    assert error.type == "deadline_exceeded"
    assert error.status == 0
    assert error.retryable is False
    assert budget in error.message
    assert error.request_id == "req_503"
    assert isinstance(error.__cause__, ZernioV2Error)
    assert error.__cause__.status == 503


@respx.mock
def test_deadline_stops_instead_of_sleeping_past_it(
    v2: V2Client, waits: list[float]
) -> None:
    route = respx.get(ACCOUNTS).mock(return_value=unavailable(retry_after="30"))
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(deadline=2)
    assert_deadline_after_503(caught.value)
    assert waits == []
    assert route.call_count == 1


async def test_async_deadline_stops_instead_of_sleeping_past_it(
    waits: list[float],
) -> None:
    with respx.mock:
        respx.get(ACCOUNTS).mock(return_value=unavailable(retry_after="30"))
        with pytest.raises(ZernioV2Error) as caught:
            await Zernio(api_key="k").v2.accounts.alist_accounts(deadline=2)
    assert_deadline_after_503(caught.value)
    assert waits == []


@respx.mock
def test_client_deadline_applies_and_a_call_can_lift_it(waits: list[float]) -> None:
    respx.get(ACCOUNTS).mock(
        side_effect=[unavailable(retry_after="30"), unavailable(retry_after="30"), ok()]
    )
    v2 = Zernio(api_key="k", v2={"deadline": 2}).v2
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts()
    assert caught.value.code == "deadline_exceeded"
    v2.accounts.list_accounts(deadline=None)
    assert waits == [30.0]


@respx.mock
def test_each_attempt_timeout_is_capped_by_the_remaining_budget(
    v2: V2Client,
) -> None:
    route = respx.get(ACCOUNTS).mock(return_value=ok())
    v2.accounts.list_accounts(deadline=0.5)
    sent = route.calls.last.request.extensions["timeout"]["read"]
    assert 0 < sent <= 0.5


def slow_timeout(_request: httpx.Request) -> httpx.Response:
    time.sleep(0.3)
    raise httpx.ReadTimeout("read timed out")


@respx.mock
def test_deadline_cutting_an_attempt_raises_deadline_exceeded(v2: V2Client) -> None:
    events: list[AttemptEvent] = []
    route = respx.get(ACCOUNTS).mock(side_effect=slow_timeout)
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(deadline=0.2, on_attempt=events.append)
    assert caught.value.code == "deadline_exceeded"
    assert caught.value.request_id is None
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.code == "timeout"
    assert route.call_count == 1
    assert [
        (event.status, event.code, event.retry, event.reason) for event in events
    ] == [(0, "timeout", False, "deadline_exceeded")]


@respx.mock
def test_deadline_cut_keeps_the_previous_answered_request_id(
    v2: V2Client, waits: list[float]
) -> None:
    respx.get(ACCOUNTS).mock(
        side_effect=[unavailable(retry_after="0"), httpx.ReadTimeout("slow")]
    )
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(deadline=60, max_retries=1)
    assert caught.value.code == "timeout"
    respx.get(ACCOUNTS).mock(side_effect=[unavailable(retry_after="0"), slow_timeout])
    with pytest.raises(ZernioV2Error) as cut:
        v2.accounts.list_accounts(deadline=0.2)
    assert cut.value.code == "deadline_exceeded"
    assert cut.value.request_id == "req_503"
    assert isinstance(cut.value.__cause__, ZernioV2Error)
    assert cut.value.__cause__.code == "timeout"
    assert waits == [0.0, 0.0]


@respx.mock
def test_a_spent_budget_raises_before_sending_again(
    v2: V2Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(send_module, "sleep", lambda _seconds, _cancel: time.sleep(0.3))
    route = respx.get(ACCOUNTS).mock(return_value=unavailable(retry_after="0"))
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(deadline=0.2)
    assert_deadline_after_503(caught.value, budget="0.2 s")
    assert route.call_count == 1


@pytest.mark.parametrize("budget", [0, -1, float("nan"), float("inf")])
@respx.mock
def test_a_zero_or_invalid_deadline_means_no_budget(
    v2: V2Client, waits: list[float], budget: float
) -> None:
    respx.get(ACCOUNTS).mock(side_effect=[unavailable(retry_after="30"), ok()])
    assert v2.accounts.list_accounts(deadline=budget)["data"] == []
    assert waits == [30.0]


@respx.mock
def test_wait_for_job_timeout_during_a_retry_stays_a_job_timeout() -> None:
    events: list[AttemptEvent] = []
    respx.get(f"{BASE}/jobs/job_1").mock(return_value=unavailable(retry_after="30"))
    v2 = Zernio(api_key="k", v2={"on_attempt": events.append}).v2
    with pytest.raises(ZernioV2JobError) as caught:
        v2.wait_for_job("job_1", timeout=1, cancel=threading.Event())
    assert caught.value.reason == "timeout"
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.status == 503
    assert [event.reason for event in events] == ["deadline_exceeded"]


async def test_async_deadline_cuts_an_in_flight_attempt() -> None:
    attempts: list[httpx.Request] = []

    async def hang(request: httpx.Request) -> httpx.Response:
        attempts.append(request)
        await asyncio.sleep(5)
        return ok()

    with respx.mock:
        respx.get(ACCOUNTS).mock(side_effect=hang)
        started = time.monotonic()
        with pytest.raises(ZernioV2Error) as caught:
            await Zernio(api_key="k").v2.accounts.alist_accounts(deadline=0.2)
    assert time.monotonic() - started < 2
    assert caught.value.code == "deadline_exceeded"
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.code == "timeout"
    assert len(attempts) == 1


@respx.mock
def test_deadline_cutting_a_write_that_is_not_replay_safe(v2: V2Client) -> None:
    respx.post(f"{BASE}/posts/validations").mock(side_effect=slow_timeout)
    with pytest.raises(ZernioV2Error) as caught:
        v2.posts.validate_post(body={"content": "x"}, deadline=0.2)
    assert caught.value.code == "deadline_exceeded"
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.code == "timeout"


def expected_429_then_200() -> list[AttemptEvent]:
    return [
        AttemptEvent(
            operation_id="listAccounts",
            attempt=1,
            status=429,
            code="rate_limited",
            request_id="req_429",
            retryable=True,
            retry=True,
            reason="rate_limited",
            wait_seconds=1.0,
        ),
        AttemptEvent(
            operation_id="listAccounts",
            attempt=2,
            status=200,
            code=None,
            request_id="req_ok",
            retryable=False,
            retry=False,
            reason="success",
            wait_seconds=None,
        ),
    ]


@respx.mock
def test_on_attempt_reports_429_then_200_client_hook_first(
    waits: list[float],
) -> None:
    calls: list[tuple[str, AttemptEvent]] = []
    respx.get(ACCOUNTS).mock(side_effect=[rate_limited(), ok()])
    v2 = Zernio(
        api_key="k", v2={"on_attempt": lambda event: calls.append(("client", event))}
    ).v2
    v2.accounts.list_accounts(on_attempt=lambda event: calls.append(("call", event)))
    first, second = expected_429_then_200()
    assert calls == [
        ("client", first),
        ("call", first),
        ("client", second),
        ("call", second),
    ]
    assert waits == [1.0]


async def test_async_on_attempt_reports_429_then_200(waits: list[float]) -> None:
    events: list[AttemptEvent] = []
    with respx.mock:
        respx.get(ACCOUNTS).mock(side_effect=[rate_limited(), ok()])
        await Zernio(api_key="k").v2.accounts.alist_accounts(on_attempt=events.append)
    assert events == expected_429_then_200()
    assert waits == [1.0]


@respx.mock
def test_per_call_max_retries_zero_overrides_the_client(waits: list[float]) -> None:
    events: list[AttemptEvent] = []
    route = respx.get(ACCOUNTS).mock(return_value=unavailable())
    v2 = Zernio(api_key="k", v2={"max_retries": 3}).v2
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(max_retries=0, on_attempt=events.append)
    assert caught.value.status == 503
    assert route.call_count == 1
    assert waits == []
    assert [(event.retry, event.reason) for event in events] == [(False, "max_retries")]


async def test_async_per_call_max_retries_zero_overrides_the_client(
    waits: list[float],
) -> None:
    with respx.mock:
        route = respx.get(ACCOUNTS).mock(return_value=unavailable())
        v2 = Zernio(api_key="k", v2={"max_retries": 3}).v2
        with pytest.raises(ZernioV2Error):
            await v2.accounts.alist_accounts(max_retries=0)
    assert route.call_count == 1
    assert waits == []


@pytest.mark.parametrize("value", [-1, float("nan"), True])
@pytest.mark.usefixtures("waits")
@respx.mock
def test_invalid_per_call_max_retries_falls_back_to_the_client(value: int) -> None:
    route = respx.get(ACCOUNTS).mock(return_value=unavailable())
    v2 = Zernio(api_key="k", v2={"max_retries": 1}).v2
    with pytest.raises(ZernioV2Error):
        v2.accounts.list_accounts(max_retries=value)
    assert route.call_count == 2


@pytest.mark.usefixtures("waits")
@respx.mock
def test_retry_reasons_for_writes_and_network_errors(v2: V2Client) -> None:
    events: list[AttemptEvent] = []
    respx.post(f"{BASE}/posts/validations").mock(
        side_effect=[scoped_429(), unavailable()]
    )
    with pytest.raises(ZernioV2Error):
        v2.posts.validate_post(body={"content": "x"}, on_attempt=events.append)
    respx.get(ACCOUNTS).mock(
        side_effect=[httpx.ConnectError("refused"), httpx.ReadTimeout("slow"), ok()]
    )
    v2.accounts.list_accounts(on_attempt=events.append)
    assert [(event.status, event.retry, event.reason) for event in events] == [
        (429, True, "rate_limited_before_work"),
        (503, False, "not_replay_safe"),
        (0, True, "network_error"),
        (0, True, "timeout"),
        (200, False, "success"),
    ]


@pytest.mark.usefixtures("waits")
@respx.mock
def test_retry_reasons_when_not_retrying(v2: V2Client) -> None:
    events: list[AttemptEvent] = []
    respx.get(ACCOUNTS).mock(
        side_effect=[
            httpx.Response(400, json={"error": {"code": "bad", "type": "x"}}),
            unavailable(retry_after="120"),
        ]
    )
    for _ in range(2):
        with pytest.raises(ZernioV2Error):
            v2.accounts.list_accounts(on_attempt=events.append)
    assert [(event.code, event.reason) for event in events] == [
        ("bad", "not_retryable"),
        ("service_unavailable", "retry_after_too_long"),
    ]


@respx.mock
def test_on_response_gives_the_request_id_of_a_200(v2: V2Client) -> None:
    responses: list[ResponseInfo] = []
    respx.get(ACCOUNTS).mock(return_value=ok("req_abc"))
    v2.accounts.list_accounts(on_response=responses.append)
    assert len(responses) == 1
    info = responses[0]
    assert (info.operation_id, info.status, info.request_id) == (
        "listAccounts",
        200,
        "req_abc",
    )
    assert info.headers["x-request-id"] == "req_abc"


async def test_async_on_response_gives_the_request_id_of_a_200() -> None:
    responses: list[ResponseInfo] = []
    with respx.mock:
        respx.get(ACCOUNTS).mock(return_value=ok("req_abc"))
        await Zernio(api_key="k").v2.accounts.alist_accounts(
            on_response=responses.append
        )
    assert [info.request_id for info in responses] == ["req_abc"]


@respx.mock
def test_paginating_reports_each_page(v2: V2Client) -> None:
    responses: list[ResponseInfo] = []
    attempts: list[AttemptEvent] = []
    respx.get(f"{BASE}/posts").mock(
        side_effect=[
            httpx.Response(
                200,
                headers={"x-request-id": "p1"},
                json={"data": [1], "pagination": {"nextCursor": "c", "hasMore": True}},
            ),
            httpx.Response(
                200,
                headers={"x-request-id": "p2"},
                json={"data": [2], "pagination": {"hasMore": False}},
            ),
        ]
    )
    items = list(
        v2.posts.list_posts_all(
            on_response=responses.append, on_attempt=attempts.append
        )
    )
    assert items == [1, 2]
    assert [info.request_id for info in responses] == ["p1", "p2"]
    assert [event.request_id for event in attempts] == ["p1", "p2"]


@pytest.mark.usefixtures("waits")
@respx.mock
def test_wait_for_job_requests_report_to_the_client_hook() -> None:
    events: list[AttemptEvent] = []
    respx.get(f"{BASE}/jobs/job_1").mock(
        side_effect=[
            unavailable(),
            httpx.Response(200, json={"id": "job_1", "status": "succeeded"}),
        ]
    )
    v2 = Zernio(api_key="k", v2={"on_attempt": events.append}).v2
    assert v2.wait_for_job("job_1")["status"] == "succeeded"
    assert [(event.operation_id, event.reason) for event in events] == [
        ("getJob", "service_unavailable"),
        ("getJob", "success"),
    ]


def explode(_event: object) -> None:
    raise RuntimeError("hook failed")


@respx.mock
def test_throwing_hooks_do_not_break_the_call(waits: list[float]) -> None:
    route = respx.get(ACCOUNTS).mock(side_effect=[unavailable(), ok()])
    v2 = Zernio(api_key="k", v2={"on_attempt": explode}).v2
    result = v2.accounts.list_accounts(on_attempt=explode, on_response=explode)
    assert result["data"] == []
    assert route.call_count == 2
    assert waits == [1.0]


async def test_async_throwing_hooks_do_not_break_the_call(waits: list[float]) -> None:
    with respx.mock:
        respx.get(ACCOUNTS).mock(side_effect=[unavailable(), ok()])
        result = await Zernio(api_key="k").v2.accounts.alist_accounts(
            on_attempt=explode, on_response=explode
        )
    assert result["data"] == []
    assert waits == [1.0]


@respx.mock
def test_deadline_after_a_network_failure_has_no_request_id(
    v2: V2Client, waits: list[float]
) -> None:
    respx.get(ACCOUNTS).mock(
        side_effect=[unavailable(retry_after="0"), httpx.ConnectError("refused")]
    )
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(deadline=0.3)
    assert caught.value.code == "deadline_exceeded"
    assert caught.value.request_id is None
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.code == "network_error"
    assert waits == [0.0]


@pytest.mark.usefixtures("waits")
@respx.mock
def test_cancel_after_a_network_failure_has_no_request_id(v2: V2Client) -> None:
    cancel = threading.Event()

    def refuse_and_cancel(_request: httpx.Request) -> httpx.Response:
        cancel.set()
        raise httpx.ConnectError("refused")

    respx.get(ACCOUNTS).mock(
        side_effect=[unavailable(retry_after="0"), refuse_and_cancel]
    )
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts(cancel=cancel)
    assert caught.value.code == "cancelled"
    assert caught.value.request_id is None
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.code == "network_error"


@pytest.mark.parametrize(("value", "attempts"), [(True, 2), (False, 1)])
@pytest.mark.usefixtures("waits")
@respx.mock
def test_client_max_retries_bool_keeps_its_int_meaning(
    value: bool, attempts: int
) -> None:
    route = respx.get(ACCOUNTS).mock(return_value=unavailable())
    v2 = Zernio(api_key="k", v2={"max_retries": value}).v2
    with pytest.raises(ZernioV2Error):
        v2.accounts.list_accounts()
    assert route.call_count == attempts
