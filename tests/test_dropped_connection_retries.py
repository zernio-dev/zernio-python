"""A connection that drops while the API answers: a read is sent again, a create
is not, because the API may already have done the work."""

from __future__ import annotations

import asyncio
import time

import httpx
import pytest
import respx

from late import Late
from late.client.exceptions import LateConnectionError

DROPPED = [
    httpx.RemoteProtocolError("peer closed connection"),
    httpx.ReadError("connection reset"),
]


@pytest.fixture(autouse=True)
def skip_backoff(monkeypatch) -> None:
    monkeypatch.setattr(time, "sleep", lambda _: None)

    async def no_wait(_: float) -> None:
        return None

    monkeypatch.setattr(asyncio, "sleep", no_wait)


@pytest.fixture
def client() -> Late:
    return Late(api_key="test_api_key", base_url="https://api.test.com")


@pytest.fixture
def api():
    with respx.mock as router:
        yield router.route()


@pytest.mark.parametrize("use_async", [False, True], ids=["sync", "async"])
@pytest.mark.parametrize("max_retries, attempts", [(0, 1), (1, 1), (3, 3)])
@pytest.mark.parametrize("succeeds", [True, False], ids=["success", "failure"])
async def test_v1_request_attempts(api_key, use_async, max_retries, attempts, succeeds):
    calls = 0

    def handle(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if succeeds and calls == attempts:
            return httpx.Response(200, json={"ok": True})
        raise httpx.ReadError("connection reset", request=request)

    transport = httpx.MockTransport(handle)
    client = Late(
        api_key=api_key,
        max_retries=max_retries,
        transport=transport,
        async_transport=transport,
    )

    async def read():
        if use_async:
            return await client._aget("/v1/posts")
        return client._get("/v1/posts")

    if succeeds:
        assert await read() == {"ok": True}
    else:
        with pytest.raises(LateConnectionError, match="connection reset"):
            await read()
    assert calls == attempts


@pytest.mark.parametrize("dropped", DROPPED)
async def test_a_read_is_sent_again(client, api, dropped) -> None:
    answer = httpx.Response(200, json={"ok": True})
    api.mock(side_effect=[dropped, answer, dropped, answer])
    assert client._get("/v1/metrics/catalog") == {"ok": True}
    assert await client._aget("/v1/metrics/catalog") == {"ok": True}
    assert api.call_count == 4


@pytest.mark.parametrize("dropped", DROPPED)
async def test_a_create_is_not_sent_again(client, api, dropped) -> None:
    api.mock(side_effect=dropped)
    with pytest.raises(LateConnectionError, match="was NOT retried"):
        client._post("/v1/posts", data={"content": "Hi"})
    with pytest.raises(LateConnectionError, match="was NOT retried"):
        await client._apost("/v1/posts", data={"content": "Hi"})
    assert api.call_count == 2


def test_an_update_that_publishes_is_not_sent_again(client, api) -> None:
    api.mock(side_effect=DROPPED[0])
    with pytest.raises(LateConnectionError, match="was NOT retried"):
        client._put("/v1/posts/p1", data={"publishNow": True})
    assert api.call_count == 1


def test_a_read_that_keeps_dropping_says_so(client, api) -> None:
    api.mock(side_effect=DROPPED[0])
    with pytest.raises(LateConnectionError, match="Connection lost"):
        client._get("/v1/posts")
    assert api.call_count == client.max_retries
