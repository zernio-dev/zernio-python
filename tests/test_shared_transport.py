import threading

import httpx
import pytest

from late import Late, Zernio
from late.mcp import server


class RecordingTransport(httpx.MockTransport):
    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self.closed = False
        super().__init__(self._respond)

    def _respond(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return httpx.Response(200, json={"ok": True})

    def close(self) -> None:
        self.closed = True


class RecordingAsyncTransport(httpx.AsyncBaseTransport):
    def __init__(self, responder=None) -> None:
        self.requests: list[httpx.Request] = []
        self.closed = False
        self._responder = responder

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self._responder is not None:
            return self._responder(request)
        return httpx.Response(200, json={"ok": True})

    async def aclose(self) -> None:
        self.closed = True


class TrackingAsyncClient(httpx.AsyncClient):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.aclose_called = False

    async def aclose(self) -> None:
        self.aclose_called = True
        await super().aclose()


def test_requests_reuse_a_shared_transport_without_closing_it():
    transport = RecordingTransport()
    client = Late(api_key="sk_one", transport=transport)

    client._get("/v1/posts")
    client._post("/v1/posts", data={"content": "hi"})

    assert len(transport.requests) == 2
    assert not transport.closed


def test_clients_sharing_a_transport_keep_their_own_api_key():
    transport = RecordingTransport()

    Late(api_key="sk_one", transport=transport)._get("/v1/posts")
    Late(api_key="sk_two", transport=transport)._get("/v1/posts")

    assert [r.headers["Authorization"] for r in transport.requests] == [
        "Bearer sk_one",
        "Bearer sk_two",
    ]


def test_file_uploads_go_through_the_shared_transport_as_multipart():
    transport = RecordingTransport()
    client = Late(api_key="sk_one", transport=transport)

    client._post("/v1/media", files={"file": ("a.png", b"png", "image/png")})

    (request,) = transport.requests
    assert request.headers["Content-Type"].startswith("multipart/form-data")
    assert not transport.closed


def test_mcp_tool_calls_reuse_one_transport_per_thread(monkeypatch):
    monkeypatch.setenv("ZERNIO_API_KEY", "sk_env")
    other_thread: list[httpx.BaseTransport | None] = []
    worker = threading.Thread(
        target=lambda: other_thread.append(server._get_client()._transport)
    )

    first, second = server._get_client(), server._get_client()
    worker.start()
    worker.join()

    assert first._transport is not None
    assert first._transport is second._transport
    assert other_thread[0] is not first._transport


async def test_v1_async_requests_reuse_shared_async_transport_without_closing_it():
    transport = RecordingAsyncTransport()
    client = Zernio(api_key="sk_one", async_transport=transport)

    await client._aget("/v1/posts")
    await client._apost("/v1/posts", data={"content": "hi"})
    await client._apost("/v1/media", files={"file": ("a.png", b"png", "image/png")})

    assert len(transport.requests) == 3
    assert transport.requests[0].headers["Authorization"] == "Bearer sk_one"
    assert transport.requests[2].headers["Content-Type"].startswith(
        "multipart/form-data"
    )
    assert not transport.closed


async def test_v1_async_requests_reuse_bare_shared_async_client_without_closing_it():
    transport = RecordingAsyncTransport()
    shared = TrackingAsyncClient(transport=transport)

    c1 = Zernio(api_key="sk_one", async_client=shared)
    c2 = Zernio(
        api_key="sk_two", base_url="https://custom.example/api", async_client=shared
    )

    await c1._aget("/v1/posts")
    await c2._apost("/v1/posts", data={"content": "hi"})
    await c1._apost("/v1/media", files={"file": ("a.png", b"png", "image/png")})
    await c1.atrack("Purchase", profile_id="prof_1")

    assert len(transport.requests) == 4
    assert [str(r.url) for r in transport.requests] == [
        "https://zernio.com/api/v1/posts",
        "https://custom.example/api/v1/posts",
        "https://zernio.com/api/v1/media",
        "https://zernio.com/api/v1/events",
    ]
    assert [r.headers["Authorization"] for r in transport.requests] == [
        "Bearer sk_one",
        "Bearer sk_two",
        "Bearer sk_one",
        "Bearer sk_one",
    ]
    assert transport.requests[2].headers["Content-Type"].startswith(
        "multipart/form-data"
    )
    assert not shared.aclose_called
    assert not shared.is_closed
    assert not transport.closed
    await shared.aclose()


async def test_v1_async_multipart_upload_ignores_default_content_type_on_shared_client():
    transport = RecordingAsyncTransport()
    shared = TrackingAsyncClient(
        transport=transport, headers={"Content-Type": "application/json"}
    )
    client = Zernio(api_key="sk_one", async_client=shared)

    await client._apost("/v1/media", files={"file": ("a.png", b"png", "image/png")})

    (request,) = transport.requests
    assert request.headers["Content-Type"].startswith("multipart/form-data")
    assert shared.headers["Content-Type"] == "application/json"
    assert not shared.aclose_called
    await shared.aclose()


async def test_v2_async_reuses_shared_async_transport_across_calls_and_clients():
    responses = [
        httpx.Response(
            200,
            json={"data": [{"id": "a1"}], "pagination": {"nextCursor": "c1", "hasMore": True}},
        ),
        httpx.Response(
            200,
            json={"data": [{"id": "a2"}], "pagination": {"nextCursor": None, "hasMore": False}},
        ),
        httpx.Response(200, json={"id": "job_1", "status": "succeeded", "errors": []}),
        httpx.Response(
            200,
            json={"data": [], "pagination": {"nextCursor": None, "hasMore": False}},
        ),
    ]
    it = iter(responses)
    transport = RecordingAsyncTransport(lambda _req: next(it))

    c1 = Zernio(api_key="sk_one", async_transport=transport)
    c2 = Zernio(api_key="sk_two", v2={"async_transport": transport})

    items = [item["id"] async for item in c1.v2.posts.alist_posts_all()]
    job = await c1.v2.await_for_job("job_1")
    await c2.v2.accounts.alist_accounts()

    assert items == ["a1", "a2"]
    assert job["status"] == "succeeded"
    assert len(transport.requests) == 4
    assert [r.headers["Authorization"] for r in transport.requests] == [
        "Bearer sk_one",
        "Bearer sk_one",
        "Bearer sk_one",
        "Bearer sk_two",
    ]
    assert not transport.closed


async def test_v2_async_reuses_shared_async_client_across_calls_and_clients():
    transport = RecordingAsyncTransport(
        lambda _req: httpx.Response(
            200,
            json={"data": [], "pagination": {"nextCursor": None, "hasMore": False}},
        )
    )
    shared = TrackingAsyncClient(transport=transport)

    c1 = Zernio(api_key="sk_one", async_client=shared)
    c2 = Zernio(api_key="sk_two", v2={"async_client": shared})

    await c1.v2.accounts.alist_accounts()
    await c2.v2.accounts.alist_accounts()

    assert len(transport.requests) == 2
    assert [r.headers["Authorization"] for r in transport.requests] == [
        "Bearer sk_one",
        "Bearer sk_two",
    ]
    assert not shared.aclose_called
    assert not shared.is_closed
    assert not transport.closed
    await shared.aclose()


async def test_v2_options_override_top_level_async_client_and_transport():
    top_transport = RecordingAsyncTransport(
        lambda _req: httpx.Response(
            200,
            json={"data": [{"id": "top"}], "pagination": {"nextCursor": None, "hasMore": False}},
        )
    )
    v2_transport = RecordingAsyncTransport(
        lambda _req: httpx.Response(
            200,
            json={"data": [{"id": "v2"}], "pagination": {"nextCursor": None, "hasMore": False}},
        )
    )
    top_client = TrackingAsyncClient(transport=top_transport)
    v2_client = TrackingAsyncClient(transport=v2_transport)

    client = Zernio(
        api_key="sk_one",
        async_client=top_client,
        v2={"async_client": v2_client},
    )
    await client._aget("/v1/posts")
    result = await client.v2.accounts.alist_accounts()

    assert len(top_transport.requests) == 1
    assert len(v2_transport.requests) == 1
    assert result["data"] == [{"id": "v2"}]
    assert not top_client.aclose_called
    assert not v2_client.aclose_called

    switched = Zernio(
        api_key="sk_one",
        async_client=top_client,
        v2={"async_client": None, "async_transport": v2_transport},
    )
    await switched.v2.accounts.alist_accounts()
    assert len(v2_transport.requests) == 2
    assert not v2_transport.closed

    await top_client.aclose()
    await v2_client.aclose()


async def test_passing_both_async_client_and_async_transport_raises():
    transport = RecordingAsyncTransport()
    shared = TrackingAsyncClient(transport=transport)
    try:
        with pytest.raises(ValueError, match="Pass either async_client or async_transport, not both"):
            Zernio(api_key="sk_one", async_client=shared, async_transport=transport)

        with pytest.raises(ValueError, match="Pass either async_client or async_transport, not both"):
            Zernio(
                api_key="sk_one",
                v2={"async_client": shared, "async_transport": transport},
            )

        with pytest.raises(ValueError, match="Pass either async_client or async_transport, not both"):
            Zernio(
                api_key="sk_one",
                async_client=shared,
                v2={"async_transport": transport},
            )
    finally:
        await shared.aclose()


async def test_v2_default_async_call_creates_and_closes_per_call_client(monkeypatch):
    closed: list[bool] = []
    real_async_client = httpx.AsyncClient

    class SpyAsyncClient(real_async_client):
        async def aclose(self) -> None:
            closed.append(True)
            await super().aclose()

    monkeypatch.setattr("late.v2.send_request.httpx.AsyncClient", SpyAsyncClient)

    import respx

    with respx.mock:
        respx.get("https://api.zernio.com/v2/accounts").mock(
            return_value=httpx.Response(
                200,
                json={"data": [], "pagination": {"nextCursor": None, "hasMore": False}},
            )
        )
        await Zernio(api_key="sk_one").v2.accounts.alist_accounts()

    assert closed == [True]
