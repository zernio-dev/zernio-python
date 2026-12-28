"""The API copies a post's files before it answers, over a minute for a video of
a few GB: a create or update with media must wait for it, and a timeout must
not send it again."""

from __future__ import annotations

import httpx
import pytest
import respx
from fastmcp import Client

from late import Late
from late.client.exceptions import LateTimeoutError
from late.mcp import http_server

API = "https://api.test.com"
VIDEO = [{"type": "video", "url": "https://cdn.test.com/long.mp4"}]
WITH_MEDIA = [
    {"content": "Hi", "mediaItems": VIDEO},
    {"platforms": [{"platform": "tiktok", "accountId": "a", "customMedia": VIDEO}]},
]
WITHOUT_MEDIA = [
    {"content": "Hi"},
    {"content": "Hi", "mediaItems": []},
    {"platforms": [{"platform": "twitter", "accountId": "a"}]},
]


@pytest.fixture
def client() -> Late:
    return Late(api_key="test_api_key", base_url=API)


@pytest.fixture
def api():
    with respx.mock as router:
        yield router.route().mock(return_value=httpx.Response(200, json={}))


def _read_timeout(route: respx.Route) -> float:
    return route.calls.last.request.extensions["timeout"]["read"]


@pytest.mark.parametrize("data", WITH_MEDIA)
async def test_a_post_with_media_waits_for_the_copy(client, api, data) -> None:
    client._post("/v1/posts", data=data)
    assert _read_timeout(api) == client.publish_timeout
    client._put("/v1/posts/p1", data=data)
    assert _read_timeout(api) == client.publish_timeout
    await client._apost("/v1/posts", data=data)
    assert _read_timeout(api) == client.publish_timeout


@pytest.mark.parametrize("data", WITHOUT_MEDIA)
def test_a_post_without_media_keeps_the_short_timeout(client, api, data) -> None:
    client._post("/v1/posts", data=data)
    assert _read_timeout(api) == client.timeout
    client._put("/v1/posts/p1", data=data)
    assert _read_timeout(api) == client.timeout


def test_media_on_another_endpoint_keeps_the_short_timeout(client, api) -> None:
    client._post("/v1/tools/validate/post", data=WITH_MEDIA[0])
    assert _read_timeout(api) == client.timeout


def test_an_update_with_media_that_times_out_is_not_sent_again(client, api) -> None:
    api.mock(side_effect=httpx.ReadTimeout("slow"))
    with pytest.raises(LateTimeoutError, match="was NOT retried"):
        client._put("/v1/posts/p1", data=WITH_MEDIA[0])
    assert api.call_count == 1


async def test_the_mcp_tool_waits_for_a_scheduled_video(monkeypatch, api) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", API)
    async with Client(http_server.mcp) as mcp_client:
        await mcp_client.call_tool(
            "posts_create_post",
            {
                "content": "Hi",
                "media_items": VIDEO,
                "platforms": [{"platform": "tiktok", "accountId": "a"}],
                "scheduled_for": "2027-01-01T10:00:00Z",
            },
            raise_on_error=False,
        )
    assert _read_timeout(api) == Late.DEFAULT_PUBLISH_TIMEOUT
