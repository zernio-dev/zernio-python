from __future__ import annotations

import json
import re
from functools import lru_cache
from typing import TYPE_CHECKING

from jsonschema import Draft202012Validator

if TYPE_CHECKING:
    from collections.abc import Iterable

    from jsonschema.exceptions import ValidationError

    from late.mcp.v2.spec import JsonObject, LoadedSpec, Operation

IDEMPOTENCY_HEADER = "idempotency-key"
IDEMPOTENCY_ARGUMENT = "idempotencyKey"
BODY_ARGUMENT = "body"
_COMPONENT_REF = "#/components/schemas/"
_DEFS_REF = "#/$defs/"
_MAX_PROBLEMS = 10
_MAX_PROBLEM_CHARS = 300
_MAX_LISTED_CHOICES = 12
_MAX_LISTED_FIELDS = 12
_FIELD_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_-]{0,63}")
_DESTINATIONS_PROPERTY = "platforms"
_SLIM_DESTINATION_DESCRIPTION = (
    "One destination: platform and accountId, plus that platform's own fields "
    "(customContent, customMedia, scheduledFor, platformOptions), checked on call. "
    "A refused field is named in the answer, and nothing is published."
)
_IDEMPOTENCY_KEY_DESCRIPTION = (
    "Optional. Generated when omitted. Send the key of an earlier attempt to retry it "
    "without doing the work twice."
)
_RUN_START_KEY_DESCRIPTION = (
    "Optional. Generated when omitted. When the answer to a start is lost, check the "
    "automation's runs before starting again, even with the same key."
)


def argument_name(parameter: JsonObject) -> str:
    name: str = parameter["name"]
    if parameter["in"] != "header":
        return name
    head, *rest = name.lower().split("-")
    return head + "".join(part.capitalize() for part in rest)


def with_body_fields_folded(operation: Operation, arguments: JsonObject) -> JsonObject:
    if operation.request_body is None:
        return arguments
    body = _parsed_body(arguments.get(BODY_ARGUMENT))
    top_level = {argument_name(parameter) for parameter in operation.parameters}
    top_level |= {IDEMPOTENCY_ARGUMENT, BODY_ARGUMENT}
    stray = {name: value for name, value in arguments.items() if name not in top_level}
    folded = {name: value for name, value in arguments.items() if name in top_level}
    if body is not None:
        folded[BODY_ARGUMENT] = body
    if not stray or not isinstance(body, dict | None):
        return {**folded, **stray}
    present = body or {}
    colliding = {name: value for name, value in stray.items() if name in present}
    movable = {name: value for name, value in stray.items() if name not in present}
    return {**folded, BODY_ARGUMENT: {**present, **movable}, **colliding}


def _parsed_body(body: object) -> object:
    if not isinstance(body, str):
        return body
    try:
        parsed = json.loads(body)
    except ValueError:
        return body
    return parsed if isinstance(parsed, dict | list) else body


def tool_name(operation_id: str) -> str:
    spaced = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", operation_id)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", spaced).lower()


def build_input_schema(operation: Operation, spec: LoadedSpec) -> JsonObject:
    properties, required = _input_properties(operation)
    return _assemble(properties=properties, required=required, spec=spec)


def build_listed_schema(operation: Operation, spec: LoadedSpec) -> JsonObject:
    properties, required = _input_properties(operation)
    body = properties.get(BODY_ARGUMENT)
    if isinstance(body, dict):
        properties[BODY_ARGUMENT] = _with_slim_destinations(body, spec)
    return _assemble(properties=properties, required=required, spec=spec)


def top_level_arguments(schema: JsonObject) -> list[str]:
    required = set(schema.get("required", ()))
    return [
        f"{name} (required)" if name in required else name
        for name in schema.get("properties", {})
    ]


def required_arguments(schema: JsonObject) -> list[str]:
    """What a call cannot leave out, with the allowed values of a short enum:
    `kind (comment | sequence)`, `body.content`, or `body (content, title)` when
    no field of the body is required on its own."""
    properties = schema.get("properties", {})
    listed: list[str] = []
    for name in schema.get("required", ()):
        argument = _resolved(properties.get(name), schema)
        if name != BODY_ARGUMENT:
            listed.append(_with_choices(name, argument))
            continue
        fields = argument.get("properties", {})
        needed = [
            _with_choices(f"{name}.{field}", _resolved(fields.get(field), schema))
            for field in argument.get("required", ())
        ]
        listed.extend(needed or [_with_field_names(name, list(fields))])
    return listed


def _resolved(node: object, schema: JsonObject) -> JsonObject:
    ref = node.get("$ref") if isinstance(node, dict) else None
    if isinstance(ref, str) and ref.startswith(_DEFS_REF):
        node = schema.get("$defs", {}).get(ref[len(_DEFS_REF) :])
    return node if isinstance(node, dict) else {}


def _with_choices(name: str, value: JsonObject) -> str:
    choices = value.get("enum")
    if not isinstance(choices, list) or len(choices) > _MAX_LISTED_CHOICES:
        return name
    return f"{name} ({' | '.join(str(choice) for choice in choices)})"


def _with_field_names(name: str, fields: list[str]) -> str:
    if not fields:
        return name
    more = ", ..." if len(fields) > _MAX_LISTED_FIELDS else ""
    return f"{name} ({', '.join(fields[:_MAX_LISTED_FIELDS])}{more})"


def _input_properties(operation: Operation) -> tuple[JsonObject, list[str]]:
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
            "description": _RUN_START_KEY_DESCRIPTION
            if operation.starts_run
            else _IDEMPOTENCY_KEY_DESCRIPTION,
        }
    if operation.request_body is not None:
        properties[BODY_ARGUMENT] = operation.request_body
        if operation.body_required:
            required.append(BODY_ARGUMENT)
    return properties, required


def _assemble(
    *, properties: JsonObject, required: list[str], spec: LoadedSpec
) -> JsonObject:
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


def _with_slim_destinations(body: JsonObject, spec: LoadedSpec) -> JsonObject:
    destinations = body.get("properties", {}).get(_DESTINATIONS_PROPERTY)
    items = destinations.get("items") if isinstance(destinations, dict) else None
    branches = items.get("oneOf") if isinstance(items, dict) else None
    if not isinstance(branches, list):
        return body
    platforms = [_destination_platform(branch, spec) for branch in branches]
    slim_items: JsonObject = {
        "type": "object",
        "description": _SLIM_DESTINATION_DESCRIPTION,
        "properties": {
            "platform": {"type": "string", "enum": [p for p in platforms if p]},
            "accountId": {"type": "string"},
        },
        "required": ["platform", "accountId"],
        "additionalProperties": True,
    }
    slim_destinations = {**destinations, "items": slim_items}
    return {
        **body,
        "properties": {**body["properties"], _DESTINATIONS_PROPERTY: slim_destinations},
    }


def _destination_platform(branch: object, spec: LoadedSpec) -> str | None:
    ref = branch.get("$ref") if isinstance(branch, dict) else None
    if not isinstance(ref, str) or not ref.startswith(_COMPONENT_REF):
        return None
    schema = spec.schemas.get(ref[len(_COMPONENT_REF) :], {})
    platform = schema.get("properties", {}).get("platform", {}).get("const")
    return platform if isinstance(platform, str) else None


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

    def listed_schema(self, operation_id: str) -> JsonObject:
        return build_listed_schema(self._spec.operations[operation_id], self._spec)

    def errors(
        self, operation_id: str, arguments: JsonObject
    ) -> list[ValidationError]:
        validator = self._validator_of(operation_id)
        leaves = [
            leaf
            for error in validator.iter_errors(arguments)
            for leaf in _leaves(error)
        ]
        errors = sorted(leaves, key=lambda error: [str(p) for p in error.absolute_path])
        return errors[:_MAX_PROBLEMS]

    def _build(self, operation_id: str) -> JsonObject:
        return build_input_schema(self._spec.operations[operation_id], self._spec)

    def _build_validator(self, operation_id: str) -> Draft202012Validator:
        return Draft202012Validator(self._build(operation_id))


def _leaves(error: ValidationError) -> list[ValidationError]:
    if not error.context:
        return [error]
    branches: dict[object, list[ValidationError]] = {}
    for sub_error in error.context:
        branch = (
            sub_error.relative_schema_path[0]
            if sub_error.relative_schema_path
            else None
        )
        branches.setdefault(branch, []).append(sub_error)
    matching = [
        errors
        for errors in branches.values()
        if not any(sub_error.validator == "const" for sub_error in errors)
    ]
    if len(matching) != 1:
        return [error]
    return [leaf for sub_error in matching[0] for leaf in _leaves(sub_error)]


def problems_of(errors: Iterable[ValidationError]) -> list[JsonObject]:
    return [_argument_problem(error) for error in errors]


def _argument_problem(error: ValidationError) -> JsonObject:
    # tools/list omits the per-platform branches to fit the tool budget.
    # On a refusal, surface only the relevant part of the full schema.
    path = list(error.absolute_path)
    if (
        path[:2] != [BODY_ARGUMENT, _DESTINATIONS_PROPERTY]
        or len(path) < 3
        or not isinstance(path[2], int)
        or (len(path) == 3 and error.schema.get("type") != "object")
    ):
        return _problem(path, error.message)

    if len(path) == 3 and error.validator == "type":
        return _problem(path, "Expected a destination object.")

    if len(path) == 3 and error.validator == "oneOf":
        choices = [
            child.validator_value
            for child in error.context
            if child.validator == "const"
            and isinstance(child.validator_value, str)
            and list(child.relative_path) == ["platform"]
        ]
        if choices:
            return _problem([*path, "platform"], "Use one of " + ", ".join(choices))
        if not isinstance(error.instance, dict) or "platform" not in error.instance:
            needs_account = bool(error.context) and all(
                "accountId" in child.schema.get("required", ())
                for child in error.context
            )
            if not isinstance(error.instance, dict):
                fields = "platform and accountId" if needs_account else "platform"
                return _problem(path, f"Specify {fields} for this destination.")
            suffix = " alongside accountId" if needs_account else ""
            return _problem(
                [*path, "platform"], f"Specify the destination platform{suffix}."
            )

    if error.validator == "additionalProperties" and path[3:] in (
        [],
        ["platformOptions"],
    ):
        fields = list(error.schema.get("properties", {}))[:_MAX_LISTED_FIELDS]
        while fields:
            message = f"{error.message}. Supported fields include {', '.join(fields)}."
            if len(message) <= _MAX_PROBLEM_CHARS:
                return _problem(path, message)
            fields.pop()
    return _problem(path, error.message)


def errors_without_input(errors: Iterable[ValidationError]) -> str:
    """Which fields failed and how, for the logs: never a value, and no key
    that does not look like a field name, since a caller can send any text."""
    found: dict[str, None] = {}
    for error in errors:
        path = [
            "*" if isinstance(part, int) else _loggable(part)
            for part in error.absolute_path
        ]
        for name in _named_fields(error):
            found[f"{'.'.join([*path, *name]) or '(arguments)'}: {error.validator}"] = (
                None
            )
    return ", ".join(found)


def _named_fields(error: ValidationError) -> list[list[str]]:
    sent = error.instance if isinstance(error.instance, dict) else {}
    if error.validator == "required":
        return [[name] for name in error.validator_value if name not in sent]
    if error.validator == "additionalProperties":
        known = error.schema.get("properties", {})
        return [[_loggable(name)] for name in sent if name not in known]
    return [[]]


def _loggable(name: str) -> str:
    return name if _FIELD_NAME.fullmatch(name) else "(other)"


def _problem(path: Iterable[str | int], message: str) -> JsonObject:
    location = ".".join(str(segment) for segment in path)
    return {"path": location or "(arguments)", "message": message[:_MAX_PROBLEM_CHARS]}
