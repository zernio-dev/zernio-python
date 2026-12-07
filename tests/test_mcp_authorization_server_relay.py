"""Authorization-server metadata relayed at the MCP origin (for HubSpot's connector)."""

import httpx
import pytest
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.testclient import TestClient

from late.mcp import http_server
from late.mcp.constants import OAUTH_AUTHORIZATION_SERVER

_PATH = "/.well-known/oauth-authorization-server"
_UPSTREAM = {
    "issuer": OAUTH_AUTHORIZATION_SERVER,
    "authorization_endpoint": f"{OAUTH_AUTHORIZATION_SERVER}/oauth/authorize",
    "token_endpoint": f"{OAUTH_AUTHORIZATION_SERVER}/api/oauth/token",
    "code_challenge_methods_supported": ["S256"],
}


@pytest.fixture(autouse=True)
def _reset_cache() -> None:
    http_server._as_metadata_cache = (0.0, None)


def _client() -> TestClient:
    app = Starlette(routes=[Route(_PATH, http_server.handle_oauth_authorization_server)])
    return TestClient(app)


def _mock_upstream(monkeypatch: pytest.MonkeyPatch, handler) -> list[int]:
    calls: list[int] = []

    def wrapped(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        return handler(request)

    real_client = httpx.AsyncClient

    def factory(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(wrapped)
        return real_client(*args, **kwargs)

    monkeypatch.setattr(http_server.httpx, "AsyncClient", factory)
    return calls


def test_relays_upstream_document_verbatim_and_caches(monkeypatch: pytest.MonkeyPatch) -> None:
    calls = _mock_upstream(monkeypatch, lambda _r: httpx.Response(200, json=_UPSTREAM))
    client = _client()
    for _ in range(2):
        response = client.get(_PATH)
        assert response.status_code == 200
        assert response.json() == _UPSTREAM
    assert len(calls) == 1


def test_redirects_when_upstream_down_and_nothing_cached(monkeypatch: pytest.MonkeyPatch) -> None:
    _mock_upstream(monkeypatch, lambda _r: httpx.Response(503))
    response = _client().get(_PATH, follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == f"{OAUTH_AUTHORIZATION_SERVER}{_PATH}"


def test_route_is_registered_on_the_mcp_app() -> None:
    paths = {getattr(r, "path", None) for r in http_server.build_app().routes}
    assert _PATH in paths
