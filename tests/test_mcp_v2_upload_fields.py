"""The v2 media upload works out contentType from the filename and takes the
field names agents send, as the v1 upload tool does."""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.v2 import server
from late.mcp.v2.server import v2_mcp


@pytest.fixture
def upload(monkeypatch):
    monkeypatch.setattr(server, "caller_bearer", lambda: "sk_test")
    with respx.mock(assert_all_called=False) as router:
        yield router.route().mock(return_value=httpx.Response(201, json={"id": "up_1"}))


async def _call(tool: str, arguments: dict):
    async with Client(v2_mcp) as client:
        return await client.call_tool(tool, arguments, raise_on_error=False)


@pytest.mark.parametrize(
    ("body", "content_type"),
    [
        ({"filename": "photo.png"}, "image/png"),
        ({"filename": "PHOTO.JPG"}, "image/jpeg"),
        ({"filename": "clip", "contentType": "mp4"}, "video/mp4"),
        ({"filename": "clip.mov", "contentType": "video/mov"}, "video/quicktime"),
        ({"file_name": "photo.png", "mime_type": "image/PNG"}, "image/png"),
        ({"filename": "a.png", "content_type": "image/webp"}, "image/webp"),
        (
            {"filename": "report.docx"},
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
    ],
)
async def test_the_content_type_is_worked_out(upload, body, content_type) -> None:
    result = await _call("create_media_upload", {"body": body})

    assert not result.is_error
    sent = json.loads(upload.calls.last.request.content)
    assert sent == {
        "filename": body.get("filename") or body["file_name"],
        "contentType": content_type,
    }


@pytest.mark.parametrize(
    ("tool", "arguments"),
    [
        ("create_media_upload", {"filename": "photo.png", "fileSize": 12}),
        (
            "call_operation",
            {
                "operation_id": "createMediaUpload",
                "arguments": {"body": {"filename": "photo.png", "size": 12}},
            },
        ),
    ],
)
async def test_flat_fields_and_call_operation_get_it_too(
    upload, tool, arguments
) -> None:
    result = await _call(tool, arguments)

    assert not result.is_error
    sent = json.loads(upload.calls.last.request.content)
    assert sent == {"filename": "photo.png", "contentType": "image/png", "size": 12}


async def test_an_accepted_content_type_is_sent_as_given(upload) -> None:
    body = {"filename": "photo.png", "contentType": "image/webp"}
    await _call("create_media_upload", {"body": body})

    assert json.loads(upload.calls.last.request.content) == body


@pytest.mark.parametrize(
    "body",
    [
        {"filename": "photo"},
        {"filename": "photo.heic"},
        {"contentType": "image/png"},
        {"filename": "a.png", "file_name": "b.png"},
    ],
)
async def test_what_cannot_be_worked_out_is_still_refused(upload, body) -> None:
    result = await _call("create_media_upload", {"body": body})

    assert result.structured_content["code"] == "invalid_arguments"
    assert upload.call_count == 0
