"""A v2 call refused by the operation's schema logs which arguments were wrong,
as v1 does, and never what the caller sent in them."""

from __future__ import annotations

import json
import logging

import pytest
from fastmcp import Client

from late.mcp.http_server import v2_mcp


async def _logged_call(caplog, tool: str, arguments: dict) -> dict:
    caplog.set_level(logging.INFO, logger="late.mcp.tools")
    # The hosted server stops propagation once its stdout handler is on.
    logging.getLogger("late.mcp.tools").addHandler(caplog.handler)
    try:
        async with Client(v2_mcp) as client:
            result = await client.call_tool(tool, arguments, raise_on_error=False)
    finally:
        logging.getLogger("late.mcp.tools").removeHandler(caplog.handler)
    assert result.is_error
    assert result.structured_content["code"] == "invalid_arguments"
    return next(
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "late.mcp.tools"
    )


@pytest.mark.parametrize(
    ("operation_id", "arguments", "logged"),
    [
        ("listAutomations", {}, "kind: required"),
        ("listAutomations", {"kind": "secret text"}, "kind: enum"),
        (
            "listAutomations",
            {"kind": "comment", "platform": "secret text"},
            "platform: additionalProperties",
        ),
        (
            "listAutomations",
            {"kind": "comment", "secret text": 1},
            "(other): additionalProperties",
        ),
        (
            "updatePost",
            {"postId": "p1", "body": {"platforms": "secret text"}},
            "body.platforms: type",
        ),
    ],
)
async def test_call_operation_logs_the_fields_and_not_the_values(
    caplog, operation_id, arguments, logged
) -> None:
    line = await _logged_call(
        caplog,
        "call_operation",
        {"operation_id": operation_id, "arguments": arguments},
    )

    assert line["error_type"] == "InvalidArgumentsError"
    assert line["invalid_arguments"] == logged
    assert "secret text" not in json.dumps(line)


async def test_a_named_tool_logs_them_too(caplog) -> None:
    line = await _logged_call(caplog, "get_post", {"post": "p1"})

    assert line["invalid_arguments"] == (
        "post: additionalProperties, postId: required"
    )
