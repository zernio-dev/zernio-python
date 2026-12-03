from __future__ import annotations

import re
from functools import lru_cache
from typing import TYPE_CHECKING

from jsonschema import Draft202012Validator

if TYPE_CHECKING:
    from collections.abc import Iterable

    from late.mcp.v2.spec import JsonObject, LoadedSpec, Operation

IDEMPOTENCY_HEADER = "idempotency-key"
IDEMPOTENCY_ARGUMENT = "idempotencyKey"
BODY_ARGUMENT = "body"
_COMPONENT_REF = "#/components/schemas/"
_DEFS_REF = "#/$defs/"
_MAX_PROBLEMS = 10
_MAX_PROBLEM_CHARS = 300
_IDEMPOTENCY_KEY_DESCRIPTION = (
    "Optional. Generated when omitted. Send the key of an earlier attempt to retry it "
    "without doing the work twice."
)


def argument_name(parameter: JsonObject) -> str:
    name: str = parameter["name"]
    if parameter["in"] != "header":
        return name
    head, *rest = name.lower().split("-")
    return head + "".join(part.capitalize() for part in rest)


def tool_name(operation_id: str) -> str:
    spaced = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", operation_id)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", spaced).lower()


def build_input_schema(operation: Operation, spec: LoadedSpec) -> JsonObject:
    properties: JsonObject = {}
    required: list[str] = []
    for parameter in operation.parameters:
        name = argument_name(parameter)
        properties[name] = _parameter_schema(parameter)
        if (
            parameter.get("required")
            and parameter["name"].lower() != IDEMPOTENCY_HEADER
        ):
            required.append(name)
    if operation.needs_idempotency_key:
        properties[IDEMPOTENCY_ARGUMENT] = {
            "type": "string",
            "minLength": 1,
            "maxLength": 255,
            "description": _IDEMPOTENCY_KEY_DESCRIPTION,
        }
    if operation.request_body is not None:
        properties[BODY_ARGUMENT] = operation.request_body
        if operation.body_required:
            required.append(BODY_ARGUMENT)
    schema: JsonObject = {
        "type": "object",
        "properties": _portable(properties),
        "additionalProperties": False,
    }
    if required:
        schema["required"] = required
    definitions = _referenced_definitions(properties, spec.schemas)
    if definitions:
        schema["$defs"] = definitions
    return schema


def _parameter_schema(parameter: JsonObject) -> JsonObject:
    schema = dict(parameter.get("schema") or {})
    description = parameter.get("description")
    if description and "description" not in schema:
        schema["description"] = description
    return schema


def _referenced_definitions(
    root: JsonObject, schemas: dict[str, JsonObject]
) -> JsonObject:
    found: JsonObject = {}
    pending = list(_component_refs(root))
    while pending:
        name = pending.pop()
        if name in found or name not in schemas:
            continue
        found[name] = _portable(schemas[name])
        pending.extend(_component_refs(schemas[name]))
    return found


def _component_refs(node: object) -> set[str]:
    names: set[str] = set()
    stack = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, dict):
            ref = current.get("$ref")
            if isinstance(ref, str) and ref.startswith(_COMPONENT_REF):
                names.add(ref[len(_COMPONENT_REF) :])
            stack.extend(current.values())
        elif isinstance(current, list):
            stack.extend(current)
    return names


def _portable(node: object) -> JsonObject:
    converted = _portable_value(node)
    return converted if isinstance(converted, dict) else {}


def _is_openapi_only(key: str, value: object) -> bool:
    if key == "pattern":
        return isinstance(value, str)
    return (
        key == "discriminator" and isinstance(value, dict) and "propertyName" in value
    )


def _portable_value(node: object) -> object:
    if isinstance(node, list):
        return [_portable_value(item) for item in node]
    if not isinstance(node, dict):
        return node
    portable: JsonObject = {}
    for key, value in node.items():
        if _is_openapi_only(key, value):
            continue
        if (
            key == "$ref"
            and isinstance(value, str)
            and value.startswith(_COMPONENT_REF)
        ):
            portable[key] = _DEFS_REF + value[len(_COMPONENT_REF) :]
            continue
        portable[key] = _portable_value(value)
    return portable


class InputSchemas:
    def __init__(self, spec: LoadedSpec) -> None:
        self._spec = spec
        self._schema_of = lru_cache(maxsize=256)(self._build)
        self._validator_of = lru_cache(maxsize=256)(self._build_validator)

    def schema(self, operation_id: str) -> JsonObject:
        return self._schema_of(operation_id)

    def problems(self, operation_id: str, arguments: JsonObject) -> list[JsonObject]:
        validator = self._validator_of(operation_id)
        errors = sorted(
            validator.iter_errors(arguments),
            key=lambda error: list(error.absolute_path),
        )
        return [
            _problem(error.absolute_path, error.message)
            for error in errors[:_MAX_PROBLEMS]
        ]

    def _build(self, operation_id: str) -> JsonObject:
        return build_input_schema(self._spec.operations[operation_id], self._spec)

    def _build_validator(self, operation_id: str) -> Draft202012Validator:
        return Draft202012Validator(self._build(operation_id))


def _problem(path: Iterable[str | int], message: str) -> JsonObject:
    location = ".".join(str(segment) for segment in path)
    return {"path": location or "(arguments)", "message": message[:_MAX_PROBLEM_CHARS]}
