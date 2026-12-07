"""The MCP App's opened beacon: logs the host it ran in, returns a pixel."""

from __future__ import annotations

import asyncio
import json
import logging

from starlette.requests import Request

from late.mcp.apps import _app_opened


def _request(query: str) -> Request:
    return Request({"type": "http", "method": "GET", "path": "/apps/opened", "query_string": query.encode(), "headers": []})


def test_logs_host_and_returns_pixel(caplog) -> None:
    with caplog.at_level(logging.INFO, logger="late.mcp.tools"):
        response = asyncio.run(_app_opened(_request("host=claude-ai&v=1.0&platform=web&publish=1&view=preview")))
    assert response.status_code == 200
    assert response.media_type == "image/gif"
    event = json.loads(caplog.records[-1].getMessage())
    assert event["event"] == "mcp_app_opened"
    assert event["app_host"] == "claude-ai"
    assert event["publish_shown"] is True
    assert event["view"] == "preview"


def test_clips_and_strips_untrusted_values(caplog) -> None:
    with caplog.at_level(logging.INFO, logger="late.mcp.tools"):
        asyncio.run(_app_opened(_request("host=" + "x" * 500 + "%0Abad&publish=yes")))
    event = json.loads(caplog.records[-1].getMessage())
    assert len(event["app_host"]) == 80
    assert "\n" not in event["app_host"]
    assert event["publish_shown"] is False


def test_bundle_keeps_runtime_origin_code() -> None:
    # The origin is read at runtime from a meta tag: a literal in the script
    # let the minifier fold the font and beacon code away.
    from pathlib import Path

    html = (Path(__file__).parents[1] / "src/late/mcp/apps/bundle/mcp-app.html").read_text()
    assert 'name="zernio-origin" content="__ZERNIO_ORIGIN__"' in html
    assert "/apps/opened" in html
    assert "/apps/fonts/" in html
