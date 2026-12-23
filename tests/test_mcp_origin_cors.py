"""Origin allowlist and CORS handling for browser-based MCP clients (e.g. Shopify Shell)."""

from __future__ import annotations

import httpx
import pytest
from starlette.requests import Request

from late.mcp.auth import is_allowed_origin
from late.mcp.constants import MCP_PUBLIC_URL
from late.mcp.http_server import build_app

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


def _request(origin: str | None = None) -> Request:
    headers = [] if origin is None else [(b"origin", origin.encode())]
    return Request({"type": "http", "method": "POST", "path": "/v2/mcp", "headers": headers})


@pytest.mark.parametrize(
    "origin",
    [
        None,
        "https://claude.ai",
        "https://chatgpt.com",
        "https://shell.shopify.com",
        "https://app.shell.shopify.com",
        "https://shell.app",
        "https://sub.shell.app",
        "http://localhost:3000",
    ],
)
def test_allowed_origins(origin: str | None) -> None:
    assert is_allowed_origin(_request(origin))


@pytest.mark.parametrize(
    "origin",
    [
        "https://example.invalid",
        "https://shop.shopify.com",
        "https://admin.shopify.com",
        "https://evil-shell.shopify.com",
        "https://shell.shopify.com.evil.com",
        "https://not-shell.app",
        "null",
    ],
)
def test_disallowed_origins(origin: str) -> None:
    assert not is_allowed_origin(_request(origin))


@pytest.mark.parametrize("path", ["/v2/mcp", "/mcp"])
@pytest.mark.parametrize("origin", ["https://shell.shopify.com", "https://shell.app"])
async def test_cors_preflight_allows_shopify_shell_and_exposes_headers(
    path: str, origin: str
) -> None:
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client,
    ):
        response = await client.options(
            path,
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "authorization, content-type, mcp-session-id",
            },
        )
    assert response.status_code == 204
    assert response.headers["access-control-allow-origin"] == origin
    assert "POST" in response.headers["access-control-allow-methods"]
    assert response.headers["access-control-allow-headers"] == (
        "authorization, content-type, mcp-session-id"
    )
    exposed = {h.strip() for h in response.headers["access-control-expose-headers"].split(",")}
    assert {"WWW-Authenticate", "Mcp-Session-Id"}.issubset(exposed)
    assert "Origin" in response.headers["vary"]


@pytest.mark.parametrize("path", ["/v2/mcp", "/mcp"])
@pytest.mark.parametrize("origin", ["https://shell.shopify.com", "https://shell.app"])
async def test_unauthenticated_post_from_shopify_shell_returns_401_with_cors(
    path: str, origin: str
) -> None:
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client,
    ):
        response = await client.post(
            path,
            json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            headers={"Origin": origin, "Accept": "application/json, text/event-stream"},
        )
    assert response.status_code == 401
    assert (
        f'resource_metadata="{MCP_PUBLIC_URL}/.well-known/oauth-protected-resource{path}"'
        in response.headers["www-authenticate"]
    )
    assert response.headers["access-control-allow-origin"] == origin
    exposed = {h.strip() for h in response.headers["access-control-expose-headers"].split(",")}
    assert {"WWW-Authenticate", "Mcp-Session-Id"}.issubset(exposed)
    assert "Origin" in response.headers["vary"]


@pytest.mark.parametrize("method", ["OPTIONS", "POST"])
async def test_disallowed_origin_is_rejected_with_403_and_no_cors(method: str) -> None:
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client,
    ):
        response = await client.request(
            method,
            "/v2/mcp",
            headers={
                "Origin": "https://evil.example",
                "Access-Control-Request-Method": "POST",
            },
        )
    assert response.status_code == 403
    assert response.json() == {"error": "Origin not allowed"}
    assert "access-control-allow-origin" not in response.headers


async def test_post_without_origin_has_no_cors_headers() -> None:
    app = build_app()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client,
    ):
        response = await client.post(
            "/v2/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            headers={"Accept": "application/json, text/event-stream"},
        )
    assert response.status_code == 401
    assert "access-control-allow-origin" not in response.headers
