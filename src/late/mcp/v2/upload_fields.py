from __future__ import annotations

from typing import TYPE_CHECKING

from late.mcp.middleware.presigned_upload import UPLOAD_ALIASES, with_content_type
from late.mcp.v2.input_schema import BODY_ARGUMENT

if TYPE_CHECKING:
    from late.mcp.v2.spec import JsonObject, Operation

UPLOAD_OPERATION = "createMediaUpload"
_CONTENT_TYPE = "contentType"
_ALIASES = {
    alias: _CONTENT_TYPE if field == "content_type" else field
    for alias, field in {**UPLOAD_ALIASES, "content_type": "content_type"}.items()
}


def with_upload_fields(operation: Operation, arguments: JsonObject) -> JsonObject:
    """The arguments of a media upload with misnamed fields renamed and
    contentType worked out from the filename, as the v1 upload tool does."""
    body = arguments.get(BODY_ARGUMENT)
    if operation.operation_id != UPLOAD_OPERATION or not isinstance(body, dict):
        return arguments
    renamed = _renamed(body)
    guessed = with_content_type(
        {
            "filename": renamed.get("filename"),
            "content_type": renamed.get(_CONTENT_TYPE),
        },
        _accepted_content_types(operation),
    )["content_type"]
    if guessed is not None:
        renamed[_CONTENT_TYPE] = guessed
    return {**arguments, BODY_ARGUMENT: renamed}


def _renamed(body: JsonObject) -> JsonObject:
    renamed = {name: value for name, value in body.items() if name not in _ALIASES}
    for name, value in body.items():
        if name in _ALIASES:
            field = _ALIASES[name]
            # A field sent twice keeps its odd name, which validation refuses.
            renamed[name if field in renamed else field] = value
    return renamed


def _accepted_content_types(operation: Operation) -> tuple[str, ...]:
    properties = (operation.request_body or {}).get("properties") or {}
    return tuple((properties.get(_CONTENT_TYPE) or {}).get("enum") or ())
