from __future__ import annotations

import copy
import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.v2 import execute, server
from late.mcp.v2.spec import index_spec, read_snapshot

API = execute.DEFAULT_API_URL
SPEC_URL = "https://spec.test/openapi-v2.json"
NEW_OPERATION = "getBrandNewThing"


def _document_with_new_operation(version: str) -> dict:
    document = copy.deepcopy(read_snapshot())
    document["info"]["version"] = version
    document["paths"]["/brand-new-things/{thingId}"] = {
        "get": {
            "operationId": NEW_OPERATION,
            "summary": "Get a brand new thing",
            "tags": ["Things"],
            "parameters": [
                {
                    "in": "path",
                    "name": "thingId",
                    "required": True,
                    "schema": {"type": "string"},
                }
            ],
            "responses": {"200": {"description": "OK"}},
        }
    }
    return document


class FakeSpecHost:
    def __init__(self, document: dict | None) -> None:
        self.document = document
        self.fetches = 0

    def fetch(self, url: str):
        assert url == SPEC_URL
        self.fetches += 1
        return None if self.document is None else index_spec(self.document, source=url)


@pytest.fixture(autouse=True)
def _signed_in(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "sk_test")


@pytest.fixture
def clock(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(server.time, "monotonic", lambda: now[0])
    return now


def _serve(monkeypatch, host: FakeSpecHost):
    monkeypatch.setattr(server, "fetch_spec", host.fetch)
    return server.build_v2_server(
        index_spec(read_snapshot(), source="snapshot"), refresh_url=SPEC_URL
    )


async def _call(mcp, name: str, arguments: dict):
    async with Client(mcp) as client:
        return await client.call_tool(name, arguments, raise_on_error=False)


@respx.mock
@pytest.mark.usefixtures("clock")
async def test_an_operation_newer_than_the_loaded_spec_is_found_by_refreshing_once(
    monkeypatch,
):
    host = FakeSpecHost(_document_with_new_operation("2.99990101.000000"))
    mcp = _serve(monkeypatch, host)
    route = respx.get(f"{API}/brand-new-things/t1").mock(
        return_value=httpx.Response(200, json={"id": "t1"})
    )

    result = await _call(
        mcp,
        "call_operation",
        {"operation_id": NEW_OPERATION, "arguments": {"thingId": "t1"}},
    )

    assert not result.is_error
    assert json.loads(result.content[0].text) == {"id": "t1"}
    assert route.call_count == 1
    assert host.fetches == 1


@respx.mock
async def test_unknown_operations_refresh_at_most_once_a_minute(monkeypatch, clock):
    host = FakeSpecHost(None)
    mcp = _serve(monkeypatch, host)

    first = await _call(mcp, "call_operation", {"operation_id": "noSuchThing"})
    clock[0] += 30
    second = await _call(mcp, "call_operation", {"operation_id": "noSuchThing"})
    clock[0] += 31
    third = await _call(mcp, "call_operation", {"operation_id": "noSuchThing"})

    assert first.is_error and second.is_error and third.is_error
    assert host.fetches == 2


@respx.mock
@pytest.mark.usefixtures("clock")
async def test_a_failed_refresh_keeps_serving_the_loaded_spec(monkeypatch):
    host = FakeSpecHost(None)
    mcp = _serve(monkeypatch, host)
    route = respx.get(f"{API}/posts/p1").mock(
        return_value=httpx.Response(200, json={"id": "p1"})
    )

    await _call(mcp, "call_operation", {"operation_id": "noSuchThing"})
    result = await _call(
        mcp,
        "call_operation",
        {"operation_id": "getPost", "arguments": {"postId": "p1"}},
    )

    assert not result.is_error
    assert route.call_count == 1


@pytest.mark.usefixtures("clock")
async def test_a_spec_with_the_same_version_is_not_swapped_in(monkeypatch):
    snapshot = read_snapshot()
    live = server.LiveSpec(index_spec(snapshot, source="snapshot"), url=SPEC_URL)
    monkeypatch.setattr(
        server,
        "fetch_spec",
        lambda url: index_spec(
            _document_with_new_operation(snapshot["info"]["version"]), source=url
        ),
    )
    before = live.executor

    await live.refresh_now()

    assert live.executor is before


async def test_a_spec_older_than_five_minutes_refreshes_in_the_background(
    monkeypatch, clock
):
    host = FakeSpecHost(_document_with_new_operation("2.99990101.000000"))
    monkeypatch.setattr(server, "fetch_spec", host.fetch)
    live = server.LiveSpec(index_spec(read_snapshot(), source="snapshot"), url=SPEC_URL)

    live.refresh_in_background()
    assert host.fetches == 0

    clock[0] += server.REFRESH_AFTER_SECONDS
    live.refresh_in_background()
    live.refresh_in_background()
    await live._background

    assert host.fetches == 1
    assert NEW_OPERATION in live.executor.spec.operations


async def test_without_a_spec_url_nothing_is_ever_fetched(monkeypatch, clock):
    host = FakeSpecHost(_document_with_new_operation("2.99990101.000000"))
    monkeypatch.setattr(server, "fetch_spec", host.fetch)
    live = server.LiveSpec(index_spec(read_snapshot(), source="snapshot"), url="")

    clock[0] += server.REFRESH_AFTER_SECONDS
    live.refresh_in_background()
    await live.refresh_now()

    assert host.fetches == 0


@respx.mock
@pytest.mark.usefixtures("clock")
async def test_search_refreshes_when_the_catalog_lists_an_operation_the_loaded_spec_lacks(
    monkeypatch,
):
    host = FakeSpecHost(_document_with_new_operation("2.99990101.000000"))
    mcp = _serve(monkeypatch, host)
    newer = {
        "operationId": NEW_OPERATION,
        "method": "GET",
        "path": "/v2/brand-new-things/{thingId}",
    }
    respx.get(f"{API}/operations").mock(
        return_value=httpx.Response(200, json={"data": [newer]})
    )

    result = await _call(mcp, "search_operations", {"query": "brand new"})

    assert "callable" not in json.loads(result.content[0].text)["data"][0]
    assert host.fetches == 1


async def test_an_older_served_version_replaces_the_loaded_one_so_a_rollback_is_followed(
    monkeypatch,
):
    live = server.LiveSpec(
        index_spec(_document_with_new_operation("2.99990101.000000"), source="newer"),
        url=SPEC_URL,
    )
    monkeypatch.setattr(
        server, "fetch_spec", lambda url: index_spec(read_snapshot(), source=url)
    )

    await live.refresh_now()

    assert NEW_OPERATION not in live.executor.spec.operations


@pytest.mark.usefixtures("clock")
async def test_an_unexpected_refresh_error_keeps_the_loaded_spec_and_the_unknown_operation_answer(
    monkeypatch,
):
    def broken(_url):
        raise RuntimeError("boom")

    monkeypatch.setattr(server, "fetch_spec", broken)
    mcp = server.build_v2_server(
        index_spec(read_snapshot(), source="snapshot"), refresh_url=SPEC_URL
    )

    result = await _call(mcp, "call_operation", {"operation_id": "noSuchThing"})

    assert result.is_error
    assert "search_operations" in result.content[0].text


async def test_an_on_demand_refresh_that_waited_on_a_background_one_does_not_fetch_again(
    monkeypatch, clock
):
    host = FakeSpecHost(None)
    monkeypatch.setattr(server, "fetch_spec", host.fetch)
    live = server.LiveSpec(index_spec(read_snapshot(), source="snapshot"), url=SPEC_URL)

    clock[0] += server.REFRESH_AFTER_SECONDS
    live.refresh_in_background()
    await live.refresh_now()
    await live._background

    assert host.fetches == 1
