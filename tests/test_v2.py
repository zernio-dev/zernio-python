from __future__ import annotations

import asyncio
import copy
import importlib
import json
import pickle
import re
import subprocess
import sys
import threading
import uuid
from pathlib import Path
from typing import TYPE_CHECKING

import httpx
import pytest
import respx
from pydantic import TypeAdapter
from typing_extensions import get_type_hints, is_typeddict

import late
import zernio
from late import LateAPIError, Zernio
from late.client.base import BaseClient
from late.v2 import send_request as send_module
from late.v2 import wait_for_job as wait_module
from late.v2._generated import namespaces as namespaces_module
from late.v2._generated.operations import OPERATIONS
from late.v2.errors import cancelled_error
from late.v2.send_request import MIN_ATTEMPT_SECONDS
from zernio.v2 import V2Client, ZernioV2Error, ZernioV2JobError
from zernio.v2 import types as v2_types

if TYPE_CHECKING:
    from types import ModuleType

BASE = "https://api.zernio.com/v2"
ROOT = Path(__file__).resolve().parents[1]
VERSION = BaseClient.SDK_VERSION


def envelope(
    code: str, *, status_type: str = "api_error", **fields: object
) -> dict[str, object]:
    return {"error": {"code": code, "type": status_type, "message": code, **fields}}


def scoped_429() -> httpx.Response:
    return httpx.Response(
        429,
        headers={"Retry-After": "2"},
        json=envelope(
            "rate_limited",
            retryable=True,
            details={"scope": "minute", "limit": 60, "retryAfterSeconds": 2},
        ),
    )


def page(items: list[object], next_cursor: str | None) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "data": items,
            "pagination": {
                "nextCursor": next_cursor,
                "hasMore": next_cursor is not None,
            },
        },
    )


@pytest.fixture
def v2() -> V2Client:
    return Zernio(api_key="sk_test").v2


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


def test_client_v2_is_a_namespaced_client_built_once(v2: V2Client) -> None:
    client = Zernio(api_key="sk_test")
    assert client.v2 is client.v2
    assert isinstance(v2.accounts, namespaces_module.AccountsNamespace)
    assert callable(v2.posts.list_posts_all)
    assert callable(v2.posts.alist_posts)


@respx.mock
def test_get_sends_auth_accept_and_v2_user_agent(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/accounts").mock(return_value=page([], None))
    v2.accounts.list_accounts(query={"limit": 2})
    request = route.calls.last.request
    assert request.headers["Authorization"] == "Bearer sk_test"
    assert request.headers["Accept"] == "application/json"
    assert request.headers["User-Agent"] == f"late-python-sdk/{VERSION} (v2)"
    assert "Idempotency-Key" not in request.headers
    assert request.url.params["limit"] == "2"


@respx.mock
def test_user_agent_keeps_the_integration_token_first() -> None:
    route = respx.get(f"{BASE}/accounts").mock(return_value=page([], None))
    Zernio(api_key="k", user_agent="my-app/1.2").v2.accounts.list_accounts()
    assert (
        route.calls.last.request.headers["User-Agent"]
        == f"my-app/1.2 late-python-sdk/{VERSION} (v2)"
    )


@respx.mock
def test_v2_options_set_base_url() -> None:
    route = respx.get("https://staging.test/v2/accounts").mock(
        return_value=page([], None)
    )
    client = Zernio(api_key="k", v2={"base_url": "https://staging.test/v2/"})
    client.v2.accounts.list_accounts()
    assert route.called


@respx.mock
def test_query_serializes_booleans_lists_and_drops_none(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/accounts").mock(return_value=page([], None))
    v2.accounts.list_accounts(
        query={"includeOverLimit": True, "platform": None, "limit": 5}
    )
    assert (
        str(route.calls.last.request.url)
        == f"{BASE}/accounts?includeOverLimit=true&limit=5"
    )
    assert send_module.query_params({"ids": ["a", "b"], "on": False}) == (
        ("ids", "a"),
        ("ids", "b"),
        ("on", "false"),
    )


@respx.mock
def test_path_parameters_are_percent_encoded(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/posts/a%2Fb%20c").mock(
        return_value=httpx.Response(200, json={"id": "a/b c"})
    )
    assert v2.posts.get_post(post_id="a/b c") == {"id": "a/b c"}
    assert route.called


@pytest.mark.parametrize("value", ["", ".", ".."])
def test_unsafe_path_parameters_are_refused_before_sending(
    v2: V2Client, value: str
) -> None:
    with respx.mock(assert_all_called=False) as router:
        route = router.get(url__regex=r".*").mock(return_value=httpx.Response(200))
        with pytest.raises(ZernioV2Error) as caught:
            v2.posts.get_post(post_id=value)
    assert caught.value.code == "invalid_path_parameter"
    assert caught.value.param == "postId"
    assert not route.called


@pytest.mark.parametrize("key", ["pedido-ñ", " leading", "trailing ", "line\nbreak"])
def test_unsendable_header_values_are_refused_before_sending(
    v2: V2Client, key: str
) -> None:
    with respx.mock(assert_all_called=False) as router:
        route = router.post(url__regex=r".*").mock(return_value=httpx.Response(200))
        with pytest.raises(ZernioV2Error) as caught:
            v2.posts.create_post(body={"content": "x"}, idempotency_key=key)
    assert caught.value.code == "invalid_header"
    assert caught.value.param == "Idempotency-Key"
    assert not caught.value.retryable
    assert not route.called


@respx.mock
def test_body_is_json_and_binary_and_empty_answers_are_returned(v2: V2Client) -> None:
    created = respx.post(f"{BASE}/posts/validations").mock(
        return_value=httpx.Response(200, json={"valid": True})
    )
    respx.get(f"{BASE}/files/f1/download?accountId=acc").mock(
        return_value=httpx.Response(
            200,
            content=b"\x00\x01",
            headers={"Content-Type": "application/octet-stream"},
        )
    )
    respx.delete(f"{BASE}/audiences/a1").mock(return_value=httpx.Response(204))
    assert v2.posts.validate_post(body={"content": "hi"}) == {"valid": True}
    request = created.calls.last.request
    assert request.headers["Content-Type"] == "application/json"
    assert json.loads(request.content) == {"content": "hi"}
    assert (
        v2.files.download_file(file_id="f1", query={"accountId": "acc"}) == b"\x00\x01"
    )
    assert v2.ads.delete_audience(audience_id="a1") is None


@respx.mock
def test_required_operation_gets_one_idempotency_key_reused_on_retries(
    v2: V2Client, waits: list[float]
) -> None:
    route = respx.post(f"{BASE}/posts").mock(
        side_effect=[
            httpx.Response(503, json=envelope("unavailable", retryable=True)),
            httpx.Response(500, json=envelope("internal", retryable=True)),
            httpx.Response(201, json={"id": "p1"}),
        ]
    )
    assert v2.posts.create_post(body={"content": "x"}) == {"id": "p1"}
    keys = {call.request.headers["Idempotency-Key"] for call in route.calls}
    assert route.call_count == 3
    assert len(keys) == 1
    uuid.UUID(keys.pop())
    assert len(waits) == 2


@respx.mock
def test_each_call_of_a_required_operation_gets_its_own_key(v2: V2Client) -> None:
    route = respx.post(f"{BASE}/posts").mock(
        return_value=httpx.Response(201, json={"id": "p1"})
    )
    v2.posts.create_post(body={})
    v2.posts.create_post(body={})
    first, second = (call.request.headers["Idempotency-Key"] for call in route.calls)
    assert first != second


@respx.mock
def test_caller_key_is_kept_from_option_or_header(v2: V2Client) -> None:
    route = respx.post(f"{BASE}/posts").mock(
        return_value=httpx.Response(201, json={"id": "p1"})
    )
    v2.posts.create_post(body={}, idempotency_key="order-1")
    v2.posts.create_post(body={}, headers={"idempotency-key": "order-2"})
    sent = [call.request.headers["Idempotency-Key"] for call in route.calls]
    assert sent == ["order-1", "order-2"]


@respx.mock
def test_caller_key_on_a_none_operation_is_sent_but_not_replayed(
    v2: V2Client, waits: list[float]
) -> None:
    assert not OPERATIONS["validatePost"].idempotency_required
    route = respx.post(f"{BASE}/posts/validations").mock(
        return_value=httpx.Response(503, json=envelope("unavailable", retryable=True))
    )
    with pytest.raises(ZernioV2Error) as caught:
        v2.posts.validate_post(body={}, idempotency_key="mine")
    assert route.call_count == 1
    assert route.calls.last.request.headers["Idempotency-Key"] == "mine"
    assert caught.value.status == 503
    assert waits == []


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(500, json=envelope("internal", retryable=True)),
        httpx.Response(503, json=envelope("unavailable", retryable=True)),
        httpx.Response(
            429, headers={"Retry-After": "1"}, json=envelope("platform_rate_limited")
        ),
        httpx.Response(
            429, json=envelope("rate_limited", details={"scope": 3, "limit": 1})
        ),
    ],
)
@respx.mock
def test_non_replay_safe_write_is_sent_once_on_refusals(
    v2: V2Client, waits: list[float], response: httpx.Response
) -> None:
    route = respx.post(f"{BASE}/posts/validations").mock(return_value=response)
    with pytest.raises(ZernioV2Error) as caught:
        v2.posts.validate_post(body={})
    assert route.call_count == 1
    assert caught.value.status == response.status_code
    assert waits == []


@respx.mock
def test_non_replay_safe_write_is_retried_on_a_zernio_scoped_429(
    v2: V2Client, waits: list[float]
) -> None:
    route = respx.post(f"{BASE}/posts/validations").mock(
        side_effect=[scoped_429(), httpx.Response(200, json={"valid": True})]
    )
    assert v2.posts.validate_post(body={}) == {"valid": True}
    assert route.call_count == 2
    assert waits == [2.0]


@pytest.mark.parametrize(
    "failure", [httpx.ReadTimeout("slow"), httpx.RemoteProtocolError("dropped")]
)
@respx.mock
def test_non_replay_safe_write_is_never_resent_after_timeout_or_lost_answer(
    v2: V2Client, waits: list[float], failure: Exception
) -> None:
    route = respx.post(f"{BASE}/posts/validations").mock(side_effect=failure)
    with pytest.raises(ZernioV2Error) as caught:
        v2.posts.validate_post(body={})
    assert route.call_count == 1
    assert caught.value.type == "connection_error"
    assert caught.value.retryable is False
    assert caught.value.__cause__ is failure
    assert waits == []


@pytest.mark.parametrize(
    "failure", [httpx.ConnectError("refused"), httpx.ConnectTimeout("no route")]
)
@pytest.mark.usefixtures("waits")
@respx.mock
def test_write_that_never_left_is_sent_again(v2: V2Client, failure: Exception) -> None:
    route = respx.post(f"{BASE}/posts/validations").mock(
        side_effect=[failure, httpx.Response(200, json={"valid": True})]
    )
    assert v2.posts.validate_post(body={}) == {"valid": True}
    assert route.call_count == 2


@respx.mock
def test_get_is_retried_after_timeout_and_on_429_and_503(
    v2: V2Client, waits: list[float]
) -> None:
    route = respx.get(f"{BASE}/accounts").mock(
        side_effect=[
            httpx.ReadTimeout("slow"),
            httpx.Response(429, json=envelope("platform_rate_limited")),
            httpx.Response(503, headers={"Retry-After": "3"}, json={}),
            page([{"id": "a1"}], None),
        ]
    )
    assert v2.accounts.list_accounts()["data"] == [{"id": "a1"}]
    assert route.call_count == 4
    assert 0.25 <= waits[0] <= 0.5
    assert 0.5 <= waits[1] <= 1.0
    assert waits[2] == 3.0


@pytest.mark.usefixtures("waits")
@respx.mock
def test_retries_are_bounded_by_max_retries() -> None:
    route = respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(503, json=envelope("unavailable", retryable=True))
    )
    with pytest.raises(ZernioV2Error):
        Zernio(api_key="k").v2.accounts.list_accounts()
    assert route.call_count == 4
    route.reset()
    with pytest.raises(ZernioV2Error):
        Zernio(api_key="k", v2={"max_retries": 0}).v2.accounts.list_accounts()
    assert route.call_count == 1


@pytest.mark.parametrize("status", [502, 504])
@pytest.mark.usefixtures("waits")
@respx.mock
def test_get_is_retried_on_a_gateway_error_without_the_v2_body(
    v2: V2Client, status: int
) -> None:
    route = respx.get(f"{BASE}/accounts").mock(
        side_effect=[
            httpx.Response(status, text="<html>gateway</html>"),
            page([], None),
        ]
    )
    assert v2.accounts.list_accounts()["data"] == []
    assert route.call_count == 2


@pytest.mark.parametrize(
    ("status", "retryable"),
    [
        (500, True),
        (502, True),
        (503, True),
        (504, True),
        (400, False),
        (404, False),
        (501, False),
    ],
)
@respx.mock
def test_an_answer_without_the_v2_body_is_retryable_only_for_5xx_except_501(
    status: int, retryable: bool
) -> None:
    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(status, text="plain")
    )
    with pytest.raises(ZernioV2Error) as caught:
        Zernio(api_key="k", v2={"max_retries": 0}).v2.accounts.list_accounts()
    assert caught.value.code == f"http_{status}"
    assert caught.value.retryable is retryable


@pytest.mark.usefixtures("waits")
@respx.mock
def test_non_replay_safe_write_is_sent_once_on_a_gateway_error_without_the_v2_body(
    v2: V2Client,
) -> None:
    route = respx.post(f"{BASE}/posts/validations").mock(
        return_value=httpx.Response(502, text="<html>gateway</html>")
    )
    with pytest.raises(ZernioV2Error):
        v2.posts.validate_post(body={})
    assert route.call_count == 1


@respx.mock
def test_retry_after_beyond_a_minute_is_not_waited(
    v2: V2Client, waits: list[float]
) -> None:
    route = respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(429, headers={"Retry-After": "120"}, json={})
    )
    with pytest.raises(ZernioV2Error):
        v2.accounts.list_accounts()
    assert route.call_count == 1
    assert waits == []


@respx.mock
def test_retry_after_seconds_in_details_is_used_without_header(
    v2: V2Client, waits: list[float]
) -> None:
    respx.get(f"{BASE}/accounts").mock(
        side_effect=[
            httpx.Response(
                429,
                json=envelope(
                    "rate_limited", details={"scope": "minute", "retryAfterSeconds": 7}
                ),
            ),
            page([], None),
        ]
    )
    v2.accounts.list_accounts()
    assert waits == [7.0]


@respx.mock
def test_error_envelope_becomes_a_typed_error(v2: V2Client) -> None:
    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(
            400,
            headers={"x-request-id": "hdr"},
            json=envelope(
                "unknown_field",
                status_type="invalid_request_error",
                param="bogus",
                issues=[{"path": "bogus", "code": "unknown_field", "message": "no"}],
                accepted=["limit", "cursor"],
                details={"field": "bogus"},
                requestId="req_1",
                retryable=False,
                docUrl="https://docs.zernio.com/errors#unknown_field",
            ),
        )
    )
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts()
    error = caught.value
    assert (error.status, error.code, error.type) == (
        400,
        "unknown_field",
        "invalid_request_error",
    )
    assert error.param == "bogus"
    assert error.issues == [{"path": "bogus", "code": "unknown_field", "message": "no"}]
    assert error.accepted == ["limit", "cursor"]
    assert error.details == {"field": "bogus"}
    assert error.request_id == "req_1"
    assert error.retryable is False
    assert error.doc_url == "https://docs.zernio.com/errors#unknown_field"
    assert str(error) == "unknown_field"


@respx.mock
def test_answer_without_envelope_is_still_a_typed_error(v2: V2Client) -> None:
    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(404, headers={"x-request-id": "hdr"}, text="<html>")
    )
    with pytest.raises(ZernioV2Error) as caught:
        v2.accounts.list_accounts()
    assert caught.value.code == "http_404"
    assert caught.value.request_id == "hdr"
    assert caught.value.retryable is False


def timeouts_of(route: respx.Route) -> list[object]:
    return [call.request.extensions["timeout"]["read"] for call in route.calls]


@respx.mock
def test_each_attempt_has_the_default_or_per_call_timeout(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/accounts").mock(return_value=page([], None))
    v2.accounts.list_accounts()
    v2.accounts.list_accounts(timeout=5)
    v2.accounts.list_accounts(timeout=None)
    Zernio(api_key="k", v2={"timeout": 0}).v2.accounts.list_accounts()
    assert timeouts_of(route) == [60.0, 5.0, None, None]


@pytest.mark.usefixtures("waits")
async def test_async_attempt_is_bounded_as_a_whole() -> None:
    attempts: list[httpx.Request] = []

    async def slow(request: httpx.Request) -> httpx.Response:
        attempts.append(request)
        await asyncio.sleep(2)
        return page([], None)

    with respx.mock:
        respx.get(f"{BASE}/accounts").mock(side_effect=slow)
        client = Zernio(api_key="k", v2={"max_retries": 0}).v2
        with pytest.raises(ZernioV2Error) as caught:
            await client.accounts.alist_accounts(timeout=0.05)
    assert caught.value.code == "timeout"
    assert len(attempts) == 1


async def test_async_call_returns_the_body_and_retries() -> None:
    with respx.mock:
        respx.get(f"{BASE}/accounts").mock(
            side_effect=[httpx.ConnectError("refused"), page([{"id": "a"}], None)]
        )
        result = await Zernio(api_key="k").v2.accounts.alist_accounts()
    assert result["data"] == [{"id": "a"}]


async def test_async_call_is_cancelled_with_its_task() -> None:
    started = asyncio.Event()

    async def hang(_request: httpx.Request) -> httpx.Response:
        started.set()
        await asyncio.sleep(30)
        return page([], None)

    with respx.mock:
        respx.get(f"{BASE}/accounts").mock(side_effect=hang)
        task = asyncio.create_task(Zernio(api_key="k").v2.accounts.alist_accounts())
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task


@respx.mock
def test_sync_call_stops_when_cancelled_before_or_between_attempts(
    v2: V2Client,
) -> None:
    cancel = threading.Event()
    cancel.set()
    route = respx.get(f"{BASE}/accounts").mock(return_value=page([], None))
    with pytest.raises(ZernioV2Error) as before:
        v2.accounts.list_accounts(cancel=cancel)
    assert before.value.code == "cancelled"
    assert not route.called

    between = threading.Event()

    def refuse_then_cancel(_request: httpx.Request) -> httpx.Response:
        between.set()
        return httpx.Response(503, json={})

    route.mock(side_effect=refuse_then_cancel)
    with pytest.raises(ZernioV2Error) as during:
        v2.accounts.list_accounts(cancel=between)
    assert during.value.code == "cancelled"
    assert route.call_count == 1


@respx.mock
def test_iterator_follows_query_cursor_until_has_more_is_false(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/posts").mock(
        side_effect=[
            page([{"id": 1}, {"id": 2}], "c1"),
            page([{"id": 3}], "c2"),
            page([{"id": 4}], None),
        ]
    )
    ids = [post["id"] for post in v2.posts.list_posts_all(query={"limit": 2})]
    assert ids == [1, 2, 3, 4]
    sent = [dict(call.request.url.params) for call in route.calls]
    assert sent == [
        {"limit": "2"},
        {"limit": "2", "cursor": "c1"},
        {"limit": "2", "cursor": "c2"},
    ]


@respx.mock
def test_iterator_is_lazy_and_stops_where_the_caller_stops(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/posts").mock(
        side_effect=[page([{"id": 1}, {"id": 2}], "c1"), page([{"id": 3}], "c2")]
    )
    iterator = v2.posts.list_posts_all(query={"limit": 2})
    taken = [next(iterator)["id"] for _ in range(3)]
    assert taken == [1, 2, 3]
    assert route.call_count == 2


@respx.mock
def test_iterator_refuses_a_repeated_cursor(v2: V2Client) -> None:
    respx.get(f"{BASE}/posts").mock(
        side_effect=[page([{"id": 1}], "c1"), page([{"id": 2}], "c1")]
    )
    with pytest.raises(ZernioV2Error) as caught:
        list(v2.posts.list_posts_all())
    assert caught.value.code == "repeated_cursor"


@respx.mock
def test_iterator_refuses_a_cursor_it_already_followed(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/posts").mock(
        side_effect=[
            page([{"id": 1}], "c1"),
            page([{"id": 2}], "c2"),
            page([{"id": 3}], "c1"),
        ]
    )
    with pytest.raises(ZernioV2Error) as caught:
        list(v2.posts.list_posts_all())
    assert caught.value.code == "repeated_cursor"
    assert route.call_count == 3


@respx.mock
def test_iterator_refuses_a_cursor_equal_to_the_one_the_caller_sent(
    v2: V2Client,
) -> None:
    respx.get(f"{BASE}/posts").mock(return_value=page([{"id": 1}], "c0"))
    with pytest.raises(ZernioV2Error):
        list(v2.posts.list_posts_all(query={"cursor": "c0"}))


@respx.mock
def test_iterator_stops_when_has_more_is_false_even_with_a_cursor(
    v2: V2Client,
) -> None:
    route = respx.get(f"{BASE}/posts").mock(
        return_value=httpx.Response(
            200,
            json={
                "data": [{"id": 1}],
                "pagination": {"nextCursor": "c9", "hasMore": False},
            },
        )
    )
    assert len(list(v2.posts.list_posts_all())) == 1
    assert route.call_count == 1


@respx.mock
def test_body_cursor_iterator_sends_the_cursor_in_the_body(v2: V2Client) -> None:
    assert OPERATIONS["queryMetaAds"].cursor == "body"
    route = respx.post(f"{BASE}/metrics/platform-queries/meta-ads").mock(
        side_effect=[page(["r1"], "b1"), page(["r2"], None)]
    )
    rows = list(v2.metrics.query_meta_ads_all(body={"accountId": "a"}))
    assert rows == ["r1", "r2"]
    bodies = [json.loads(call.request.content) for call in route.calls]
    assert bodies == [{"accountId": "a"}, {"accountId": "a", "cursor": "b1"}]


async def test_async_iterator_follows_the_cursor() -> None:
    with respx.mock:
        respx.get(f"{BASE}/posts").mock(
            side_effect=[page([{"id": 1}], "c1"), page([{"id": 2}], None)]
        )
        ids = [
            post["id"] async for post in Zernio(api_key="k").v2.posts.alist_posts_all()
        ]
    assert ids == [1, 2]


def job(status: str, **fields: object) -> dict[str, object]:
    return {"id": "job_1", "status": status, "errors": [], **fields}


@respx.mock
def test_wait_for_job_polls_with_interval_and_retry_after(
    v2: V2Client, waits: list[float]
) -> None:
    route = respx.get(f"{BASE}/jobs/job_1").mock(
        side_effect=[
            httpx.Response(200, json=job("queued")),
            httpx.Response(200, headers={"Retry-After": "4"}, json=job("running")),
            httpx.Response(200, json=job("succeeded", result={"ok": True})),
        ]
    )
    finished = v2.wait_for_job({"id": "job_1"}, interval=0.5)
    assert finished["status"] == "succeeded"
    assert waits == [0.5, 4.0]
    assert route.call_count == 3


@respx.mock
def test_wait_for_job_follows_the_job_of_an_operation_answer(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/jobs/job_1").mock(
        return_value=httpx.Response(200, json=job("succeeded"))
    )
    answer = {"id": "op_1", "status": "confirmed", "job": {"id": "job_1"}}
    assert v2.wait_for_job(answer)["status"] == "succeeded"
    assert route.call_count == 1


def test_wait_for_job_refuses_an_operation_answer_without_a_job(
    v2: V2Client,
) -> None:
    with pytest.raises(ZernioV2Error) as caught:
        v2.wait_for_job({"id": "op_1", "status": "pending", "job": None})
    assert caught.value.code == "invalid_job"


@respx.mock
def test_wait_for_job_raises_job_error_on_failure(v2: V2Client) -> None:
    failed = job("failed", errors=[{"code": "boom", "message": "the platform said no"}])
    respx.get(f"{BASE}/jobs/job_1").mock(return_value=httpx.Response(200, json=failed))
    with pytest.raises(ZernioV2JobError) as caught:
        v2.wait_for_job("job_1")
    assert caught.value.reason == "failed"
    assert caught.value.job == failed
    assert str(caught.value) == "Job job_1 failed: the platform said no"


@respx.mock
def test_wait_for_job_times_out_with_the_last_job_seen(v2: V2Client) -> None:
    running = job("running")
    route = respx.get(f"{BASE}/jobs/job_1").mock(
        return_value=httpx.Response(200, json=running)
    )
    with pytest.raises(ZernioV2JobError) as caught:
        v2.wait_for_job("job_1", timeout=0)
    assert caught.value.reason == "timeout"
    assert caught.value.job == running
    assert route.call_count == 1


@respx.mock
def test_wait_for_job_never_sends_a_tiny_or_negative_attempt(v2: V2Client) -> None:
    route = respx.get(f"{BASE}/jobs/job_1").mock(
        return_value=httpx.Response(200, json=job("running"))
    )
    with pytest.raises(ZernioV2JobError):
        v2.wait_for_job("job_1", timeout=0.001)
    with pytest.raises(ZernioV2JobError):
        v2.wait_for_job("job_1", timeout=-5, interval=1e9)
    assert timeouts_of(route) == [MIN_ATTEMPT_SECONDS, 60.0]


@respx.mock
def test_wait_for_job_turns_a_retry_cut_by_the_deadline_into_a_timeout(
    v2: V2Client, waits: list[float]
) -> None:
    respx.get(f"{BASE}/jobs/job_1").mock(
        return_value=httpx.Response(503, headers={"Retry-After": "5"}, json={})
    )
    with pytest.raises(ZernioV2JobError) as caught:
        v2.wait_for_job("job_1", timeout=1)
    assert caught.value.reason == "timeout"
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.status == 503
    assert waits == []


@respx.mock
def test_wait_for_job_without_deadline_waits_any_retry_after(
    v2: V2Client, waits: list[float]
) -> None:
    respx.get(f"{BASE}/jobs/job_1").mock(
        side_effect=[
            httpx.Response(200, headers={"Retry-After": "100000"}, json=job("running")),
            httpx.Response(200, json=job("succeeded")),
        ]
    )
    assert v2.wait_for_job("job_1", timeout=float("inf"))["status"] == "succeeded"
    assert waits == [100000.0]


@respx.mock
def test_wait_for_job_without_deadline_is_still_cancellable(v2: V2Client) -> None:
    cancel = threading.Event()

    def running_then_cancel(_request: httpx.Request) -> httpx.Response:
        cancel.set()
        return httpx.Response(200, json=job("running"))

    respx.get(f"{BASE}/jobs/job_1").mock(side_effect=running_then_cancel)
    with pytest.raises(ZernioV2Error) as caught:
        v2.wait_for_job("job_1", timeout=float("inf"), interval=3600, cancel=cancel)
    assert caught.value.code == "cancelled"


async def test_await_for_job_polls_until_success(waits: list[float]) -> None:
    with respx.mock:
        respx.get(f"{BASE}/jobs/job_1").mock(
            side_effect=[
                httpx.Response(200, json=job("running")),
                httpx.Response(200, json=job("succeeded")),
            ]
        )
        finished = await Zernio(api_key="k").v2.await_for_job("job_1", interval=1)
    assert finished["status"] == "succeeded"
    assert waits == [1]


def test_wait_for_job_refuses_a_job_without_id(v2: V2Client) -> None:
    with pytest.raises(ZernioV2Error) as caught:
        v2.wait_for_job({"status": "queued"})
    assert caught.value.code == "invalid_job"


def test_cancelled_sleep_raises_at_once() -> None:
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(ZernioV2Error) as caught:
        send_module.sleep(3600, cancel)
    assert caught.value.code == cancelled_error().code


def snake_case(operation_id: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", operation_id)
    return re.sub(r"([a-z\d])([A-Z])", r"\1_\2", name).lower()


def test_every_operation_has_its_methods_and_iterators(v2: V2Client) -> None:
    namespaces = [
        value
        for value in vars(v2).values()
        if type(value).__module__ == namespaces_module.__name__
    ]
    methods = {name for namespace in namespaces for name in dir(namespace)}
    assert namespaces
    for operation_id, spec in OPERATIONS.items():
        name = snake_case(operation_id)
        expected = {name, f"a{name}"}
        if spec.cursor is not None:
            expected |= {f"{name}_all", f"a{name}_all"}
        assert expected <= methods, operation_id


def test_v1_imports_and_exports_are_unchanged() -> None:
    assert zernio.Zernio is late.Zernio is late.Late
    assert not any("V2" in name or name == "v2" for name in late.__all__)
    assert zernio.__all__ == late.__all__


def test_importing_v1_does_not_load_v2() -> None:
    code = "import sys, late, zernio; late.Zernio(api_key='k'); print('late.v2' in sys.modules)"
    output = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert output.stdout.strip() == "False"


def test_v1_defaults_are_unchanged() -> None:
    client = Zernio(api_key="k")
    assert client.base_url == "https://zernio.com/api"
    assert client.timeout == 30.0
    assert client.max_retries == 3
    assert client._headers["User-Agent"] == f"late-python-sdk/{VERSION}"


@respx.mock
def test_v1_requests_and_errors_are_unchanged() -> None:
    route = respx.get("https://zernio.com/api/v1/accounts").mock(
        return_value=httpx.Response(400, json={"error": "bad", "code": "x"})
    )
    with pytest.raises(LateAPIError) as caught:
        Zernio(api_key="k").accounts.list_accounts()
    assert not isinstance(caught.value, ZernioV2Error)
    assert (
        route.calls.last.request.headers["User-Agent"] == f"late-python-sdk/{VERSION}"
    )


def timing_out_transport(calls: list[httpx.Request]) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        raise httpx.ReadTimeout("slow", request=request)

    return httpx.MockTransport(handler)


def test_wait_for_job_deadline_without_retries_left_is_a_job_timeout() -> None:
    calls: list[httpx.Request] = []
    client = Zernio(
        api_key="k", transport=timing_out_transport(calls), v2={"max_retries": 0}
    )
    with pytest.raises(ZernioV2JobError) as caught:
        client.v2.wait_for_job("job_1", timeout=0)
    assert caught.value.reason == "timeout"
    assert isinstance(caught.value.__cause__, ZernioV2Error)
    assert caught.value.__cause__.code == "timeout"
    assert len(calls) == 1


async def test_await_for_job_deadline_without_retries_left_is_a_job_timeout() -> None:
    with respx.mock:
        route = respx.get(f"{BASE}/jobs/job_1").mock(
            side_effect=httpx.ReadTimeout("slow")
        )
        client = Zernio(api_key="k", v2={"max_retries": 0}).v2
        with pytest.raises(ZernioV2JobError) as caught:
            await client.await_for_job("job_1", timeout=0)
    assert caught.value.reason == "timeout"
    assert route.call_count == 1


@respx.mock
def test_wait_for_job_keeps_a_refusal_that_no_retry_would_fix(v2: V2Client) -> None:
    respx.get(f"{BASE}/jobs/job_1").mock(
        return_value=httpx.Response(404, json=envelope("not_found"))
    )
    with pytest.raises(ZernioV2Error) as caught:
        v2.wait_for_job("job_1", timeout=0)
    assert caught.value.status == 404


async def test_await_for_job_stops_promptly_when_cancelled() -> None:
    cancel = threading.Event()
    with respx.mock:
        respx.get(f"{BASE}/jobs/job_1").mock(
            return_value=httpx.Response(200, json=job("running"))
        )
        loop = asyncio.get_running_loop()
        loop.call_later(0.1, cancel.set)
        started = loop.time()
        with pytest.raises(ZernioV2Error) as caught:
            await Zernio(api_key="k").v2.await_for_job(
                "job_1", timeout=float("inf"), interval=3600, cancel=cancel
            )
    assert caught.value.code == "cancelled"
    assert loop.time() - started < 1


def test_every_generated_type_resolves_at_runtime() -> None:
    hints = 0
    for name in v2_types.__all__:
        value = getattr(v2_types, name)
        if is_typeddict(value):
            get_type_hints(value, include_extras=True)
            hints += 1
    assert hints > 0
    for name in ("PostMetricRow", "PostMetricChange", "JobSucceededWebhookData", "Job"):
        TypeAdapter(getattr(v2_types, name))


def test_v2_errors_survive_pickle_and_copy() -> None:
    error = ZernioV2Error(
        status=400,
        code="unknown_field",
        type="invalid_request_error",
        message="no",
        retryable=False,
        param="bogus",
        issues=[{"path": "bogus", "code": "unknown_field", "message": "no"}],
        details={"field": "bogus"},
        request_id="req_1",
        headers=[
            ("Retry-After", "42"),
            ("RateLimit-Remaining", "0"),
            ("X-Multi", "a"),
            ("X-Multi", "b"),
        ],
    )
    job_error = ZernioV2JobError(job_id="job_1", reason="failed", job=None)
    for clone in (
        pickle.loads(pickle.dumps(error)),
        copy.copy(error),
        copy.deepcopy(error),
    ):
        assert type(clone) is ZernioV2Error
        assert vars(clone) == vars(error)
        assert isinstance(clone.headers, httpx.Headers)
        assert clone.headers.get("retry-after") == "42"
        assert clone.headers.get("Retry-After") == "42"
        assert clone.headers.get("RateLimit-Remaining") == "0"
        assert clone.headers.get_list("x-multi") == ["a", "b"]
        assert clone.retry_after == 42.0
        assert str(clone) == "no"
    for clone in (pickle.loads(pickle.dumps(job_error)), copy.copy(job_error)):
        assert type(clone) is ZernioV2JobError
        assert (clone.job_id, clone.reason, clone.job) == ("job_1", "failed", None)
        assert str(clone) == str(job_error)


@respx.mock
def test_v2_error_exposes_headers_and_retry_after_on_429_envelope_and_non_envelope(
    waits: list[float],
) -> None:
    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(
            429,
            headers={
                "Retry-After": "12",
                "RateLimit-Remaining": "0",
                "x-request-id": "req_429",
            },
            json=envelope(
                "rate_limited",
                status_type="rate_limit_error",
                retryable=True,
                details={"scope": "minute", "retryAfterSeconds": 99},
            ),
        )
    )
    with pytest.raises(ZernioV2Error) as caught:
        Zernio(api_key="k", v2={"max_retries": 0}).v2.accounts.list_accounts()
    err = caught.value
    assert isinstance(err.headers, httpx.Headers)
    assert err.headers.get("Retry-After") == "12"
    assert err.headers.get("retry-after") == "12"
    assert err.headers.get("RateLimit-Remaining") == "0"
    assert err.retry_after == 12.0
    assert waits == []

    # After retries exhaust, headers of the final response are attached
    respx.get(f"{BASE}/accounts").mock(
        side_effect=[
            httpx.Response(
                429,
                headers={"Retry-After": "1", "RateLimit-Remaining": "0"},
                json=envelope("rate_limited", retryable=True),
            ),
            httpx.Response(
                429,
                headers={"Retry-After": "7", "RateLimit-Remaining": "0"},
                json=envelope("rate_limited", retryable=True),
            ),
        ]
    )
    with pytest.raises(ZernioV2Error) as exhausted:
        Zernio(api_key="k", v2={"max_retries": 1}).v2.accounts.list_accounts()
    assert exhausted.value.headers.get("Retry-After") == "7"
    assert exhausted.value.retry_after == 7.0

    # Plain-text / HTML non-envelope responses also expose headers and retry_after
    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(
            503,
            headers={"Retry-After": "15", "X-Upstream": "edge"},
            text="<html>503</html>",
        )
    )
    with pytest.raises(ZernioV2Error) as plain:
        Zernio(api_key="k", v2={"max_retries": 0}).v2.accounts.list_accounts()
    assert plain.value.code == "http_503"
    assert plain.value.headers.get("Retry-After") == "15"
    assert plain.value.headers.get("x-upstream") == "edge"
    assert plain.value.retry_after == 15.0

    # Details fallback when Retry-After header is absent
    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(
            429,
            json=envelope(
                "rate_limited",
                retryable=True,
                details={"scope": "minute", "retryAfterSeconds": 9},
            ),
        )
    )
    with pytest.raises(ZernioV2Error) as details_only:
        Zernio(api_key="k", v2={"max_retries": 0}).v2.accounts.list_accounts()
    assert details_only.value.headers.get("Retry-After") is None
    assert details_only.value.retry_after == 9.0


@respx.mock
def test_v2_connection_error_has_empty_headers_and_deadline_preserves_cause_headers() -> (
    None
):
    respx.get(f"{BASE}/accounts").mock(side_effect=httpx.ConnectError("refused"))
    with pytest.raises(ZernioV2Error) as net:
        Zernio(api_key="k", v2={"max_retries": 0}).v2.accounts.list_accounts()
    assert net.value.status == 0
    assert isinstance(net.value.headers, httpx.Headers)
    assert len(net.value.headers) == 0
    assert net.value.retry_after is None

    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(
            429,
            headers={"Retry-After": "30", "RateLimit-Remaining": "0"},
            json=envelope("rate_limited", retryable=True),
        )
    )
    with pytest.raises(ZernioV2Error) as cut:
        Zernio(api_key="k").v2.accounts.list_accounts(deadline=1)
    assert cut.value.code == "deadline_exceeded"
    assert cut.value.headers.get("Retry-After") == "30"
    assert cut.value.headers.get("RateLimit-Remaining") == "0"
    assert cut.value.retry_after == 30.0
    assert isinstance(cut.value.__cause__, ZernioV2Error)
    assert cut.value.__cause__.headers.get("Retry-After") == "30"
    # Defensive copy: mutating outer error headers does not mutate cause headers
    cut.value.headers["Retry-After"] = "999"
    assert cut.value.__cause__.headers.get("Retry-After") == "30"

    # Deadline exceeded after details-only retryAfterSeconds still exposes retry_after
    respx.get(f"{BASE}/accounts").mock(
        return_value=httpx.Response(
            429,
            json=envelope(
                "rate_limited",
                retryable=True,
                details={"scope": "minute", "retryAfterSeconds": 30},
            ),
        )
    )
    with pytest.raises(ZernioV2Error) as details_cut:
        Zernio(api_key="k").v2.accounts.list_accounts(deadline=1)
    assert details_cut.value.code == "deadline_exceeded"
    assert details_cut.value.retry_after == 30.0

    # Non-finite Retry-After values return None rather than inf/nan
    for bad_header in ("inf", "nan", "-inf"):
        err = ZernioV2Error(
            status=429,
            code="rate_limited",
            type="rate_limit_error",
            message="slow down",
            retryable=True,
            headers={"Retry-After": bad_header},
        )
        assert err.retry_after is None

    for bad_detail in (float("inf"), float("nan"), -1, True):
        err = ZernioV2Error(
            status=429,
            code="rate_limited",
            type="rate_limit_error",
            message="slow down",
            retryable=True,
            details={"retryAfterSeconds": bad_detail},
        )
        assert err.retry_after is None


def load_generator(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("generate_v2")


FIXTURE_SPEC: dict[str, object] = {
    "paths": {
        "/widgets/{widgetId}": {
            "parameters": [
                {
                    "in": "path",
                    "name": "widgetId",
                    "required": True,
                    "schema": {"type": "string"},
                }
            ],
            "get": {
                "operationId": "getWidget",
                "tags": ["Widget shop"],
                "responses": {
                    "200": {
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/Widget"}
                            }
                        }
                    }
                },
            },
        },
        "/widgets": {
            "post": {
                "operationId": "createWidget",
                "tags": ["Widget shop"],
                "x-idempotency": "required",
                "x-cost-class": "job",
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "properties": {"from": {"type": "string"}},
                            }
                        }
                    },
                },
                "responses": {"202": {"content": {"application/json": {"schema": {}}}}},
            },
            "get": {
                "operationId": "listWidgets",
                "tags": ["Widget shop"],
                "x-pagination": "cursor",
                "parameters": [
                    {"in": "query", "name": "cursor", "schema": {"type": "string"}}
                ],
                "responses": {
                    "200": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "data": {
                                            "type": "array",
                                            "items": {
                                                "$ref": "#/components/schemas/Widget"
                                            },
                                        }
                                    },
                                }
                            }
                        }
                    }
                },
            },
        },
    },
    "components": {
        "schemas": {
            "Widget": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "size": {
                        "anyOf": [
                            {"$ref": "#/components/schemas/Size"},
                            {"type": "null"},
                        ]
                    },
                },
                "required": ["id"],
            },
            "Size": {"type": "object", "additionalProperties": {"type": "number"}},
        }
    },
}


def test_generator_renders_a_fixture_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    generator = load_generator(monkeypatch)
    operations, files = generator.build(FIXTURE_SPEC)
    for name, source in files.items():
        compile(source, name, "exec")
    assert [operation.namespace for operation in operations] == ["widget_shop"] * 3
    assert 'method="GET", path="/widgets/{widgetId}"' in files["operations.py"]
    assert "idempotency_required=True" in files["operations.py"]
    assert "job=True" in files["operations.py"]
    assert 'cursor="query"' in files["operations.py"]
    assert "def get_widget(self, *, widget_id: str," in files["namespaces.py"]
    assert "def list_widgets_all(" in files["namespaces.py"]
    assert "self.widget_shop = WidgetShopNamespace(transport)" in files["namespaces.py"]
    assert (
        'CreateWidgetBody = TypedDict(\n    "CreateWidgetBody",\n    {\n        "from":'
        in files["types.py"]
    )
    assert "Size: TypeAlias = dict[str, float]" in files["types.py"]
    assert "size: Size | None" in files["types.py"]


def test_generator_stops_on_a_reference_it_cannot_resolve(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    generator = load_generator(monkeypatch)
    spec = copy.deepcopy(FIXTURE_SPEC)
    spec["paths"]["/widgets"]["get"]["parameters"] = [
        {"$ref": "#/components/parameters/Cursor"}
    ]
    with pytest.raises(SystemExit):
        generator.build(spec)


@pytest.mark.skipif(
    not (ROOT / "openapi-v2.yaml").exists(),
    reason="openapi-v2.yaml is fetched by the regeneration workflow",
)
def test_committed_operations_match_the_v2_spec(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    generator = load_generator(monkeypatch)
    operations = generator.collect_operations(
        generator.load_spec(ROOT / "openapi-v2.yaml")
    )
    expected = {
        operation.operation_id: (
            operation.method,
            operation.path,
            operation.spec.get("x-idempotency") == "required",
            generator.cursor_location(operation),
            operation.spec.get("x-cost-class") == "job",
            generator.is_binary(operation),
        )
        for operation in operations
    }
    committed = {
        operation_id: (
            spec.method,
            spec.path,
            spec.idempotency_required,
            spec.cursor,
            spec.job,
            spec.binary,
        )
        for operation_id, spec in OPERATIONS.items()
    }
    assert committed == expected
