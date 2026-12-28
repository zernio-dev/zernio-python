"""Fills in content_type for media_get_media_presigned_url, and names what is missing.

POST /v1/media/presign needs filename and contentType. Agents left out one or
both, or sent a bare extension ("png") or a type outside the enum, and got
pydantic's validation dump: 236 users in 14 days (Axiom zernio-mcp, 2026-12).

content_type is inferred from filename's extension when it is missing or not
one the API accepts, and a bare extension or near-miss ("jpg", "video/mov") is
mapped to the accepted type. filename is never invented: it names the stored
file. When the call still fails validation, the error says which of the two is
missing, with examples, or which content types are accepted.

Runs inside ArgumentNamesMiddleware, so aliases (mime_type, file_name) are
renamed already, and FastMCP runs it again for the tool call_tool dispatches.
"""

from collections.abc import Sequence
from typing import Any

from fastmcp.exceptions import ToolError
from fastmcp.exceptions import ValidationError as InvalidArgumentsError
from fastmcp.server.middleware import CallNext, Middleware, MiddlewareContext
from mcp.types import CallToolRequestParams
from pydantic import ValidationError as PydanticValidationError

PRESIGNED_URL_TOOL = "media_get_media_presigned_url"
_UPLOAD_FIELDS = ("filename", "content_type")

# Other names agents send for the upload's fields.
UPLOAD_ALIASES = {
    "file_name": "filename",
    "name": "filename",
    "mime_type": "content_type",
    "mimeType": "content_type",
    "mime": "content_type",
    "file_type": "content_type",
    "fileType": "content_type",
    "type": "content_type",
    "file_size": "size",
    "fileSize": "size",
    "file_size_bytes": "size",
    "size_bytes": "size",
}

# Extension -> content type. Only types the operation accepts are ever used.
_BY_EXTENSION = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
    "gif": "image/gif",
    "mp4": "video/mp4",
    "mpeg": "video/mpeg",
    "mpg": "video/mpeg",
    "mov": "video/quicktime",
    "quicktime": "video/quicktime",
    "avi": "video/x-msvideo",
    "webm": "video/webm",
    "m4v": "video/x-m4v",
    "pdf": "application/pdf",
    "mp3": "audio/mpeg",
    "m4a": "audio/mp4",
    "aac": "audio/aac",
    "ogg": "audio/ogg",
    "wav": "audio/wav",
    "srt": "application/x-subrip",
    "vtt": "text/vtt",
    "txt": "text/plain",
    "zip": "application/zip",
    "doc": "application/msword",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xls": "application/vnd.ms-excel",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "ppt": "application/vnd.ms-powerpoint",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}


class PresignedUploadMiddleware(Middleware):
    def __init__(self, *, tool: str = PRESIGNED_URL_TOOL) -> None:
        self._tool = tool
        self._content_types: tuple[str, ...] | None = None

    async def on_call_tool(
        self,
        context: MiddlewareContext[CallToolRequestParams],
        call_next: CallNext[CallToolRequestParams, Any],
    ) -> Any:
        params = context.message
        if params.name != self._tool:
            return await call_next(context)
        accepted = await self._accepted_content_types(context)
        arguments = dict(params.arguments or {})
        repaired = with_content_type(arguments, accepted)
        if repaired is not arguments:
            context = context.copy(
                message=params.model_copy(update={"arguments": repaired})
            )
        try:
            return await call_next(context)
        except InvalidArgumentsError as exc:
            message = invalid_upload_message(repaired, accepted, _other_errors(exc))
            if message is None:
                raise
            raise ToolError(message) from exc

    async def _accepted_content_types(
        self, context: MiddlewareContext[CallToolRequestParams]
    ) -> tuple[str, ...]:
        if self._content_types is not None:
            return self._content_types
        ctx = context.fastmcp_context
        if ctx is None:
            return ()
        try:
            tool = await ctx.fastmcp.get_tool(self._tool)
        except Exception:
            return ()
        schema = ((tool.parameters or {}).get("properties") or {}).get(
            "content_type"
        ) or {}
        self._content_types = tuple(schema.get("enum") or ())
        return self._content_types


def _extension(value: str) -> str:
    name = value.split("?", 1)[0].rsplit("/", 1)[-1]
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def with_content_type(
    arguments: dict[str, Any], accepted: Sequence[str]
) -> dict[str, Any]:
    """The arguments with an accepted content_type filled in, or the same dict when none could be."""
    if not accepted:
        return arguments
    given = arguments.get("content_type")
    if isinstance(given, str) and given in accepted:
        return arguments
    guess = None
    if isinstance(given, str) and given.strip():
        normalized = given.strip().lower()
        # "image/PNG", "png", ".png", "video/mov", "audio/mp3".
        guess = (
            normalized
            if normalized in accepted
            else _BY_EXTENSION.get(normalized.rsplit("/", 1)[-1].lstrip("."))
        )
    filename = arguments.get("filename")
    if guess not in accepted and isinstance(filename, str):
        guess = _BY_EXTENSION.get(_extension(filename.strip()))
    # A .webm or .mp4 sent as audio ("audio/x-webm") is audio/webm, not video/webm.
    if isinstance(given, str) and isinstance(guess, str) and "/" in given:
        kind = given.strip().lower().split("/", 1)[0]
        same_kind = f"{kind}/{guess.split('/', 1)[1]}"
        if same_kind in accepted:
            guess = same_kind
    if guess in accepted:
        return {**arguments, "content_type": guess}
    return arguments


def _other_errors(exc: InvalidArgumentsError) -> list[str]:
    """Validation errors on arguments other than filename and content_type, without input values."""
    cause = exc.__cause__
    if not isinstance(cause, PydanticValidationError):
        return []
    others = []
    for error in cause.errors():
        field = next(
            (part for part in error.get("loc", ()) if isinstance(part, str)), ""
        )
        if field not in _UPLOAD_FIELDS:
            others.append(f"{field or 'arguments'}: {error.get('msg', 'invalid')}")
    return others


def invalid_upload_message(
    arguments: dict[str, Any],
    accepted: Sequence[str],
    other_errors: Sequence[str] = (),
) -> str | None:
    """What is wrong with filename/content_type, or None when neither is the problem.

    Errors on other arguments (a bad size) are appended, never hidden.
    """
    message = _upload_fields_message(arguments, accepted)
    if message is None:
        return None
    if other_errors:
        message += f" Also invalid: {'; '.join(other_errors)}."
    return message


def _upload_fields_message(
    arguments: dict[str, Any], accepted: Sequence[str]
) -> str | None:
    missing = [
        name
        for name in _UPLOAD_FIELDS
        if not (isinstance(arguments.get(name), str) and arguments[name].strip())
    ]
    supported = f" Supported content types: {', '.join(accepted)}." if accepted else ""
    if missing == ["content_type"]:
        return (
            f"{PRESIGNED_URL_TOOL} needs content_type, the file's MIME type (e.g. image/jpeg), "
            f"and it could not be worked out from filename {arguments['filename']!r}.{supported}"
        )
    if missing:
        return (
            f"{PRESIGNED_URL_TOOL} needs filename and content_type; missing: "
            f"{', '.join(missing)}. filename is the file's name with its extension "
            "(e.g. photo.jpg); content_type is its MIME type (e.g. image/jpeg), worked out "
            "from filename's extension when left out. Media already at a public URL needs "
            "no upload: pass the URL in media_urls."
        )
    content_type = arguments["content_type"]
    if accepted and content_type not in accepted:
        return f"content_type {content_type!r} is not supported.{supported}"
    return None
