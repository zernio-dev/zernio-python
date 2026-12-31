"""An empty URL in an API response reads as not set, instead of failing the call."""

from __future__ import annotations

import httpx
import pytest
import respx
from pydantic import ValidationError

from late import Late
from late.mcp import server as mcp_server
from late.models import MediaItem

API = "https://api.test.com"

POST = {
    "_id": "post_1",
    "content": "Launch day",
    "status": "failed",
    "platforms": [{"platform": "youtube", "accountId": "acc_1"}],
    "mediaItems": [
        {"type": "video", "url": "https://cdn.test.com/a.mp4", "thumbnail": ""}
    ],
}


@pytest.fixture(autouse=True)
def _api_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", API)


@respx.mock
def test_post_tools_read_a_post_with_an_empty_thumbnail() -> None:
    respx.get(f"{API}/v1/posts").mock(
        return_value=httpx.Response(200, json={"posts": [POST]})
    )
    respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": POST})
    )

    assert "ID: post_1" in mcp_server.posts_list()
    assert "Post ID: post_1" in mcp_server.posts_get("post_1")
    assert "post_1" in mcp_server.posts_list_failed()


@respx.mock
def test_sdk_returns_none_for_an_empty_url() -> None:
    respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": POST})
    )

    post = Late(api_key="test_api_key", base_url=API).posts.get("post_1").post

    assert post is not None and post.mediaItems is not None
    assert post.mediaItems[0].thumbnail is None
    assert str(post.mediaItems[0].url) == "https://cdn.test.com/a.mp4"


def test_a_malformed_url_is_still_rejected() -> None:
    with pytest.raises(ValidationError):
        MediaItem(thumbnail="not a url")
