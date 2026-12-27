from __future__ import annotations

import gzip
import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

JsonObject = dict[str, Any]

SPEC_URL_ENV = "ZERNIO_V2_SPEC_URL"
DEFAULT_SPEC_URL = "https://zernio.com/openapi-v2.json"
SNAPSHOT_PATH = Path(__file__).with_name("openapi-v2.json.gz")
SNAPSHOT_SOURCE = "snapshot"
_FETCH_TIMEOUT_SECONDS = 10.0
_HTTP_METHODS = ("get", "post", "put", "patch", "delete")
_JSON_CONTENT = "application/json"
# A run can outlive its request, and a retry after a lost answer can start a second one.
_RUN_STARTS = frozenset({"startAutomationRun", "startAutomationManualRun"})

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Operation:
    operation_id: str
    method: str
    path: str
    summary: str
    tag: str
    cost_class: str
    pagination: str
    idempotency: str
    replaces_v1: tuple[str, ...]
    oauth_scopes: tuple[str, ...]
    parameters: tuple[JsonObject, ...]
    request_body: JsonObject | None
    body_required: bool
    # The groups (or admin-plane/public class) the API checks, any one of them enough:
    # x-resource-group-any-of, else the single x-resource-group. Empty when it varies per request.
    resource_groups: tuple[str, ...] = ()
    # x-api-key-only: the API refuses every OAuth token (the billing plan and card operations).
    api_key_only: bool = False

    @property
    def needs_idempotency_key(self) -> bool:
        return self.idempotency == "required"

    @property
    def starts_run(self) -> bool:
        return self.operation_id in _RUN_STARTS


@dataclass(frozen=True)
class LoadedSpec:
    source: str
    operations: dict[str, Operation]
    schemas: dict[str, JsonObject]


def load_spec() -> LoadedSpec:
    url = os.getenv(SPEC_URL_ENV, DEFAULT_SPEC_URL).strip()
    document = _fetch_document(url) if url else None
    if document is not None:
        try:
            return index_spec(document, source=url)
        except (KeyError, TypeError, AttributeError) as exc:
            logger.warning(
                "v2 spec at %s is malformed (%s), using the snapshot", url, exc
            )
    return index_spec(read_snapshot(), source=SNAPSHOT_SOURCE)


def read_snapshot() -> JsonObject:
    archive = SNAPSHOT_PATH.with_suffix(".xz")
    if archive.exists():
        import lzma

        with lzma.open(archive) as stream:
            packed: JsonObject = json.load(stream)
        return packed
    with gzip.open(SNAPSHOT_PATH, "rb") as snapshot:
        document: JsonObject = json.load(snapshot)
    return document


def _fetch_document(url: str) -> JsonObject | None:
    try:
        response = httpx.get(url, timeout=_FETCH_TIMEOUT_SECONDS, follow_redirects=True)
    except httpx.HTTPError as exc:
        logger.warning(
            "v2 spec fetch from %s failed (%s), using the snapshot",
            url,
            type(exc).__name__,
        )
        return None
    if response.status_code != 200:
        logger.warning(
            "v2 spec fetch from %s answered HTTP %s, using the snapshot",
            url,
            response.status_code,
        )
        return None
    try:
        document = response.json()
    except ValueError:
        logger.warning("v2 spec at %s is not JSON, using the snapshot", url)
        return None
    if not isinstance(document, dict) or not isinstance(document.get("paths"), dict):
        logger.warning("v2 spec at %s has no paths, using the snapshot", url)
        return None
    return document


def index_spec(document: JsonObject, *, source: str) -> LoadedSpec:
    operations: dict[str, Operation] = {}
    for path, path_item in document["paths"].items():
        for method in _HTTP_METHODS:
            raw = path_item.get(method)
            if isinstance(raw, dict):
                operation = _operation_from(raw, method=method, path=path)
                operations[operation.operation_id] = operation
    schemas = document.get("components", {}).get("schemas", {})
    return LoadedSpec(source=source, operations=operations, schemas=schemas)


def _operation_from(raw: JsonObject, *, method: str, path: str) -> Operation:
    body = raw.get("requestBody") or {}
    body_schema = body.get("content", {}).get(_JSON_CONTENT, {}).get("schema")
    tags = raw.get("tags") or [""]
    return Operation(
        operation_id=raw["operationId"],
        method=method.upper(),
        path=path,
        summary=raw.get("summary", ""),
        tag=tags[0],
        cost_class=raw.get("x-cost-class", ""),
        pagination=raw.get("x-pagination", "none"),
        idempotency=raw.get("x-idempotency", "none"),
        replaces_v1=tuple(raw.get("x-replaces-v1") or ()),
        oauth_scopes=tuple(raw.get("x-oauth-scopes") or ()),
        parameters=tuple(p for p in raw.get("parameters") or () if "in" in p),
        request_body=body_schema if isinstance(body_schema, dict) else None,
        body_required=bool(body.get("required")) and isinstance(body_schema, dict),
        resource_groups=_resource_groups_of(raw),
        api_key_only=raw.get("x-api-key-only") is True,
    )


def _resource_groups_of(raw: JsonObject) -> tuple[str, ...]:
    any_of = raw.get("x-resource-group-any-of")
    declared = any_of if isinstance(any_of, list) else [raw.get("x-resource-group")]
    return tuple(group for group in declared if isinstance(group, str) and group)
