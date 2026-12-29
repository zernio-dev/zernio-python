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


@pytest.fixture
def client(monkeypatch) -> Late:
    monkeypatch.setattr(time, "sleep", lambda _: None)

    async def no_wait(_: float) -> None:
        return None

    monkeypatch.setattr(asyncio, "sleep", no_wait)
    return Late(api_key="test_api_key", base_url="https://api.test.com")


@pytest.fixture
def api():
    with respx.mock as router:
        yield router.route()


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
