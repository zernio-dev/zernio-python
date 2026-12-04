from __future__ import annotations

import json
import keyword
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "openapi-v2.yaml"
OUTPUT_DIR = ROOT / "src" / "late" / "v2" / "_generated"
HTTP_METHODS = ("get", "post", "put", "patch", "delete")
RESERVED_NAMESPACES = frozenset({"wait_for_job", "await_for_job"})
NAMES_USED_IN_ANNOTATIONS = frozenset(
    {
        "str",
        "int",
        "float",
        "bool",
        "bytes",
        "list",
        "dict",
        "None",
        "Literal",
        "Required",
        "TypedDict",
        "TypeAlias",
        "JsonValue",
    }
)
TYPING_KEYS = (
    "$ref",
    "type",
    "properties",
    "required",
    "items",
    "prefixItems",
    "anyOf",
    "oneOf",
    "enum",
    "const",
    "additionalProperties",
)
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
PRIMITIVES = {
    "null": "None",
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "bool",
}

Schema = dict[str, object]


@dataclass
class TypedDictBlock:
    name: str
    fields: list[tuple[str, str]]


@dataclass
class AliasBlock:
    name: str
    annotation: str


@dataclass(kw_only=True)
class OperationTypes:
    query: str | None = None
    query_required: bool = False
    body: str | None = None
    body_required: bool = False
    response: str = "None"
    item: str | None = None


@dataclass(kw_only=True)
class Operation:
    operation_id: str
    namespace: str
    method: str
    path: str
    spec: Schema
    types: OperationTypes = field(default_factory=OperationTypes)


def camel_to_snake(name: str) -> str:
    name = name.replace("-", "_")
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub(r"([a-z\d])([A-Z])", r"\1_\2", name)
    snake = name.lower()
    return f"{snake}_" if keyword.iskeyword(snake) else snake


def pascal(name: str) -> str:
    words = re.split(r"[^A-Za-z0-9]+", name)
    joined = "".join(word[:1].upper() + word[1:] for word in words if word)
    return f"T{joined}" if joined[:1].isdigit() else joined


def namespace_of(tag: str) -> str:
    name = "_".join(word.lower() for word in re.split(r"[^A-Za-z0-9]+", tag) if word)
    if keyword.iskeyword(name):
        return f"{name}_"
    if not name.isidentifier():
        raise SystemExit(f"Tag {tag!r} does not give a Python namespace name")
    return name


def as_schema(value: object) -> Schema:
    return value if isinstance(value, dict) else {}


def as_list(value: object) -> list[object]:
    return value if isinstance(value, list) else []


def canonical(schema: object) -> object:
    if isinstance(schema, list):
        return [canonical(value) for value in schema]
    if not isinstance(schema, dict):
        return schema
    kept: dict[str, object] = {}
    for key in TYPING_KEYS:
        if key not in schema:
            continue
        value = schema[key]
        if key == "properties" and isinstance(value, dict):
            kept[key] = {name: canonical(sub) for name, sub in value.items()}
        else:
            kept[key] = canonical(value)
    return kept


def union(members: list[str]) -> str:
    unique = list(dict.fromkeys(members))
    if "JsonValue" in unique:
        return "JsonValue"
    ordered = [member for member in unique if member != "None"]
    if "None" in unique:
        ordered.append("None")
    return " | ".join(ordered) if ordered else "JsonValue"


def literal(values: list[object]) -> str:
    members: list[str] = []
    literals: list[str] = []
    for value in values:
        if value is None:
            members.append("None")
        elif isinstance(value, bool):
            literals.append("True" if value else "False")
        elif isinstance(value, (int, str)):
            literals.append(json.dumps(value))
        else:
            members.append("float")
    if literals:
        members.insert(0, f"Literal[{', '.join(dict.fromkeys(literals))}]")
    return union(members)


class TypeWriter:
    def __init__(self, components: dict[str, Schema]) -> None:
        self.components = components
        self.blocks: list[TypedDictBlock | AliasBlock] = []
        self.taken: set[str] = set()
        self.reserved: set[str] = {pascal(name) for name in components}
        self.by_shape: dict[str, str] = {}

    def reserve(self, name: str) -> None:
        self.reserved.add(name)

    def unique(self, hint: str) -> str:
        name = hint
        counter = 2
        while name in self.taken or name in self.reserved:
            name = f"{hint}{counter}"
            counter += 1
        self.taken.add(name)
        return name

    def define(self, name: str, schema: Schema) -> str:
        if name in self.taken:
            raise SystemExit(f"Two v2 types are both named {name}")
        self.taken.add(name)
        if self.is_typed_dict(schema):
            key = json.dumps(canonical({**schema, "type": "object"}), sort_keys=True)
            existing = self.by_shape.get(key)
            if existing is None:
                self.by_shape[key] = name
                self.add_typed_dict(name, schema)
                return name
            self.blocks.append(AliasBlock(name, existing))
            return name
        self.blocks.append(AliasBlock(name, self.annotation(schema, name)))
        return name

    def is_typed_dict(self, schema: Schema) -> bool:
        if "$ref" in schema or "anyOf" in schema or "oneOf" in schema:
            return False
        if "enum" in schema or "const" in schema:
            return False
        types = self.types_of(schema)
        return types == ["object"] and bool(as_schema(schema.get("properties")))

    def add_typed_dict(self, name: str, schema: Schema) -> None:
        required = {str(item) for item in as_list(schema.get("required"))}
        fields: list[tuple[str, str]] = []
        for prop, sub in as_schema(schema.get("properties")).items():
            annotation = self.annotation(as_schema(sub), name + pascal(prop))
            fields.append(
                (prop, f"Required[{annotation}]" if prop in required else annotation)
            )
        self.blocks.append(TypedDictBlock(name, fields))

    def ref_name(self, ref: str) -> str:
        return pascal(ref.rsplit("/", 1)[-1])

    def types_of(self, schema: Schema) -> list[str]:
        raw = schema.get("type")
        if isinstance(raw, str):
            return [raw]
        if isinstance(raw, list):
            return [str(item) for item in raw]
        if "properties" in schema or "additionalProperties" in schema:
            return ["object"]
        if "items" in schema or "prefixItems" in schema:
            return ["array"]
        return []

    def annotation(self, schema: Schema, hint: str) -> str:
        ref = schema.get("$ref")
        if isinstance(ref, str):
            return self.ref_name(ref)
        variants = as_list(schema.get("anyOf")) or as_list(schema.get("oneOf"))
        if variants:
            return union(
                [
                    self.annotation(as_schema(variant), f"{hint}Option{index}")
                    for index, variant in enumerate(variants, start=1)
                ]
            )
        if "const" in schema:
            return literal([schema["const"]])
        if "enum" in schema:
            return literal(as_list(schema["enum"]))
        types = self.types_of(schema)
        if not types:
            return "JsonValue"
        return union(
            [
                self.type_annotation(kind=kind, schema=schema, hint=hint)
                for kind in types
            ]
        )

    def type_annotation(self, *, kind: str, schema: Schema, hint: str) -> str:
        if kind in PRIMITIVES:
            return PRIMITIVES[kind]
        if kind == "array":
            return f"list[{self.items_annotation(schema, hint)}]"
        if kind == "object":
            return self.object_annotation(schema, hint)
        return "JsonValue"

    def items_annotation(self, schema: Schema, hint: str) -> str:
        prefix = as_list(schema.get("prefixItems"))
        if prefix:
            return union(
                [self.annotation(as_schema(item), f"{hint}Item") for item in prefix]
            )
        items = schema.get("items")
        if isinstance(items, dict):
            return self.annotation(items, f"{hint}Item")
        return "JsonValue"

    def object_annotation(self, schema: Schema, hint: str) -> str:
        if as_schema(schema.get("properties")):
            object_schema = {**schema, "type": "object"}
            key = json.dumps(canonical(object_schema), sort_keys=True)
            existing = self.by_shape.get(key)
            if existing is not None:
                return existing
            name = self.unique(hint)
            self.by_shape[key] = name
            self.add_typed_dict(name, object_schema)
            return name
        extra = schema.get("additionalProperties")
        if isinstance(extra, dict) and extra:
            return f"dict[str, {self.annotation(extra, f'{hint}Value')}]"
        return "dict[str, JsonValue]"

    def resolve(self, schema: Schema) -> Schema:
        ref = schema.get("$ref")
        if isinstance(ref, str):
            return self.resolve(as_schema(self.components.get(ref.rsplit("/", 1)[-1])))
        return schema


def collect_operations(spec: Schema) -> list[Operation]:
    operations: list[Operation] = []
    for path, item in as_schema(spec.get("paths")).items():
        for method in HTTP_METHODS:
            operation = as_schema(as_schema(item).get(method))
            if not operation:
                continue
            operation_id = operation.get("operationId")
            if not isinstance(operation_id, str):
                raise SystemExit(f"{method.upper()} {path} has no operationId")
            operation = {
                **operation,
                "parameters": merge_parameters(
                    as_list(as_schema(item).get("parameters")),
                    as_list(operation.get("parameters")),
                ),
            }
            refuse_references(operation, f"{method.upper()} {path}")
            tags = as_list(operation.get("tags")) or ["Other"]
            namespace = namespace_of(str(tags[0]))
            if namespace in RESERVED_NAMESPACES:
                raise SystemExit(
                    f"Tag namespace {namespace} collides with a client.v2 helper"
                )
            operations.append(
                Operation(
                    operation_id=operation_id,
                    namespace=namespace,
                    method=method.upper(),
                    path=path,
                    spec=operation,
                )
            )
    return operations


def merge_parameters(shared: list[object], own: list[object]) -> list[object]:
    overridden = {
        (as_schema(parameter).get("name"), as_schema(parameter).get("in"))
        for parameter in own
    }
    inherited = [
        parameter
        for parameter in shared
        if (as_schema(parameter).get("name"), as_schema(parameter).get("in"))
        not in overridden
    ]
    return inherited + own


def refuse_references(operation: Schema, label: str) -> None:
    parts = [
        *as_list(operation.get("parameters")),
        operation.get("requestBody"),
        *as_schema(operation.get("responses")).values(),
    ]
    if any("$ref" in as_schema(part) for part in parts):
        raise SystemExit(f"{label} uses a $ref parameter, body or response")


def parameters_of(operation: Operation, location: str) -> list[Schema]:
    return [
        as_schema(parameter)
        for parameter in as_list(operation.spec.get("parameters"))
        if as_schema(parameter).get("in") == location
    ]


def cursor_location(operation: Operation) -> str | None:
    if operation.spec.get("x-pagination") != "cursor":
        return None
    in_query = any(p.get("name") == "cursor" for p in parameters_of(operation, "query"))
    return "query" if in_query else "body"


def success_responses(operation: Operation) -> list[tuple[str, Schema]]:
    return [
        (status, as_schema(response))
        for status, response in as_schema(operation.spec.get("responses")).items()
        if str(status).startswith("2")
    ]


def is_binary(operation: Operation) -> bool:
    return any(
        "application/octet-stream" in as_schema(response.get("content"))
        for _, response in success_responses(operation)
    )


def json_body_schema(container: Schema) -> Schema | None:
    content = as_schema(container.get("content"))
    if "application/json" not in content:
        return None
    return as_schema(as_schema(content["application/json"]).get("schema"))


def assign_types(writer: TypeWriter, operation: Operation) -> None:
    base = pascal(operation.operation_id)
    types = operation.types
    query = parameters_of(operation, "query")
    if query:
        schema: Schema = {
            "type": "object",
            "properties": {str(p["name"]): as_schema(p.get("schema")) for p in query},
            "required": [str(p["name"]) for p in query if p.get("required") is True],
        }
        types.query = writer.define(f"{base}Query", schema)
        types.query_required = any(p.get("required") is True for p in query)
    request_body = as_schema(operation.spec.get("requestBody"))
    body = json_body_schema(request_body)
    if body is not None:
        types.body = writer.define(f"{base}Body", body)
        types.body_required = request_body.get("required") is True
    types.response = response_type(writer=writer, operation=operation, base=base)
    if cursor_location(operation) is not None:
        types.item = writer.define(f"{base}Item", page_item_schema(writer, operation))


def response_type(*, writer: TypeWriter, operation: Operation, base: str) -> str:
    if is_binary(operation):
        return "bytes"
    schemas = [
        schema
        for _, response in success_responses(operation)
        if (schema := json_body_schema(response)) is not None
    ]
    if not schemas:
        return "None"
    merged: Schema = schemas[0] if len(schemas) == 1 else {"anyOf": schemas}
    return "t." + writer.define(f"{base}Response", merged)


def page_item_schema(writer: TypeWriter, operation: Operation) -> Schema:
    for _, response in success_responses(operation):
        schema = json_body_schema(response)
        if schema is None:
            continue
        data = as_schema(
            as_schema(writer.resolve(schema).get("properties")).get("data")
        )
        items = data.get("items")
        if isinstance(items, dict):
            return items
    return {}


def render_types(writer: TypeWriter) -> str:
    names = {block.name for block in writer.blocks}
    lines = [
        "from __future__ import annotations",
        "",
        "from typing import Literal, TypeAlias",
        "",
        "from typing_extensions import Required, TypedDict",
        "",
        "from ..json_value import JsonValue",
        "",
    ]
    typed_dicts = [
        block for block in writer.blocks if isinstance(block, TypedDictBlock)
    ]
    aliases = [block for block in writer.blocks if isinstance(block, AliasBlock)]
    for block in typed_dicts:
        lines.append("")
        lines.extend(render_block(block, names))
    ordered, cyclic = order_aliases(aliases)
    for alias in ordered:
        lines.append(f"{alias.name}: TypeAlias = {alias.annotation}")
    for alias in cyclic:
        lines.append(f"{alias.name}: TypeAlias = {alias.annotation!r}")
    exported = sorted(names | {"JsonValue"})
    lines.append("")
    lines.append("__all__ = [")
    lines.extend(f'    "{name}",' for name in exported)
    lines.append("]")
    return "\n".join(lines) + "\n"


def order_aliases(
    aliases: list[AliasBlock],
) -> tuple[list[AliasBlock], list[AliasBlock]]:
    pending = {alias.name: alias for alias in aliases}
    ordered: list[AliasBlock] = []
    progressed = True
    while pending and progressed:
        progressed = False
        for name, alias in list(pending.items()):
            references = set(IDENTIFIER.findall(alias.annotation)) - {name}
            if references.isdisjoint(pending):
                ordered.append(alias)
                del pending[name]
                progressed = True
    return ordered, list(pending.values())


def class_syntax_allowed(fields: list[tuple[str, str]], names: set[str]) -> bool:
    return all(
        prop.isidentifier()
        and not keyword.iskeyword(prop)
        and prop not in NAMES_USED_IN_ANNOTATIONS
        and prop not in names
        for prop, _ in fields
    )


def render_block(block: TypedDictBlock, names: set[str]) -> list[str]:
    if class_syntax_allowed(block.fields, names):
        lines = [f"class {block.name}(TypedDict, total=False):"]
        lines.extend(f"    {prop}: {annotation}" for prop, annotation in block.fields)
        return lines
    lines = [f"{block.name} = TypedDict(", f'    "{block.name}",', "    {"]
    lines.extend(
        f"        {json.dumps(prop)}: {annotation!r},"
        for prop, annotation in block.fields
    )
    lines.extend(["    },", "    total=False,", ")"])
    return lines


def render_operations(operations: list[Operation]) -> str:
    lines = [
        "from __future__ import annotations",
        "",
        "from ..operation import OperationSpec",
        "",
        "OPERATIONS: dict[str, OperationSpec] = {",
    ]
    for operation in operations:
        fields = [f'method="{operation.method}"', f'path="{operation.path}"']
        if operation.spec.get("x-idempotency") == "required":
            fields.append("idempotency_required=True")
        cursor = cursor_location(operation)
        if cursor:
            fields.append(f'cursor="{cursor}"')
        if operation.spec.get("x-cost-class") == "job":
            fields.append("job=True")
        if is_binary(operation):
            fields.append("binary=True")
        lines.append(
            f'    "{operation.operation_id}": OperationSpec({", ".join(fields)}),'
        )
    lines.append("}")
    return "\n".join(lines) + "\n"


@dataclass
class MethodParts:
    parameters: list[str]
    arguments: list[str]


def method_parts(operation: Operation) -> MethodParts:
    parameters = ["self", "*"]
    path_arguments: list[str] = []
    for parameter in parameters_of(operation, "path"):
        wire = str(parameter["name"])
        name = camel_to_snake(wire)
        parameters.append(f"{name}: str")
        path_arguments.append(f'"{wire}": {name}')
    arguments = [f'operation_id="{operation.operation_id}"']
    if path_arguments:
        arguments.append(f"path={{{', '.join(path_arguments)}}}")
    types = operation.types
    if types.query:
        suffix = "" if types.query_required else " | None = None"
        parameters.append(f"query: t.{types.query}{suffix}")
        arguments.append("query=query")
    if types.body:
        suffix = "" if types.body_required else " | None = None"
        parameters.append(f"body: t.{types.body}{suffix}")
        arguments.append("body=body")
    if parameters[-1] == "*":
        parameters.pop()
    parameters.append("**options: Unpack[CallOptions]")
    arguments.append("options=options")
    return MethodParts(parameters, arguments)


def render_methods(operation: Operation) -> list[str]:
    parts = method_parts(operation)
    signature = ", ".join(parts.parameters)
    call = ", ".join(parts.arguments)
    name = camel_to_snake(operation.operation_id)
    response = operation.types.response
    lines = [
        f"    def {name}({signature}) -> {response}:",
        returned(response, f"self._transport.send({call})"),
        "",
        f"    async def a{name}({signature}) -> {response}:",
        returned(response, f"await self._transport.asend({call})"),
    ]
    item = operation.types.item
    if item is not None:
        lines.extend(
            [
                "",
                f"    def {name}_all({signature}) -> Iterator[t.{item}]:",
                f'        return cast("Iterator[t.{item}]", self._transport.paginate({call}))',
                "",
                f"    def a{name}_all({signature}) -> AsyncIterator[t.{item}]:",
                f'        return cast("AsyncIterator[t.{item}]", self._transport.apaginate({call}))',
            ]
        )
    return lines


def returned(response: str, expression: str) -> str:
    if response == "None":
        return f"        {expression}"
    return f'        return cast("{response}", {expression})'


def method_names(operation: Operation) -> list[str]:
    name = camel_to_snake(operation.operation_id)
    names = [name, f"a{name}"]
    if operation.types.item is not None:
        names.extend([f"{name}_all", f"a{name}_all"])
    return names


def group_by_namespace(operations: list[Operation]) -> dict[str, list[Operation]]:
    grouped: dict[str, list[Operation]] = {}
    for operation in operations:
        grouped.setdefault(operation.namespace, []).append(operation)
    for namespace, members in grouped.items():
        names = [name for member in members for name in method_names(member)]
        duplicates = {name for name in names if names.count(name) > 1}
        if duplicates:
            raise SystemExit(
                f"Namespace {namespace} has colliding methods: {duplicates}"
            )
    return grouped


def render_namespaces(operations: list[Operation]) -> str:
    grouped = group_by_namespace(operations)
    lines = [
        "from __future__ import annotations",
        "",
        "from typing import TYPE_CHECKING, cast",
        "",
        "if TYPE_CHECKING:",
        "    from collections.abc import AsyncIterator, Iterator",
        "",
        "    from typing_extensions import Unpack",
        "",
        "    from ..options import CallOptions",
        "    from ..transport import Transport",
        "    from . import types as t",
    ]
    for namespace, members in grouped.items():
        lines.extend(["", "", f"class {pascal(namespace)}Namespace:"])
        lines.append("    def __init__(self, transport: Transport) -> None:")
        lines.append("        self._transport = transport")
        for member in members:
            lines.append("")
            lines.extend(render_methods(member))
    lines.extend(["", "", "class V2Namespaces:"])
    lines.append("    def __init__(self, transport: Transport) -> None:")
    lines.extend(
        f"        self.{namespace} = {pascal(namespace)}Namespace(transport)"
        for namespace in grouped
    )
    return "\n".join(lines) + "\n"


def build(spec: Schema) -> tuple[list[Operation], dict[str, str]]:
    components = {
        str(name): as_schema(schema)
        for name, schema in as_schema(
            as_schema(spec.get("components")).get("schemas")
        ).items()
    }
    operations = collect_operations(spec)
    writer = TypeWriter(components)
    for operation in operations:
        base = pascal(operation.operation_id)
        for suffix in ("Query", "Body", "Response", "Item"):
            writer.reserve(f"{base}{suffix}")
    for name, schema in components.items():
        writer.define(pascal(name), schema)
    for operation in operations:
        assign_types(writer, operation)
    files = {
        "__init__.py": "",
        "types.py": render_types(writer),
        "operations.py": render_operations(operations),
        "namespaces.py": render_namespaces(operations),
    }
    return operations, files


def load_spec(path: Path) -> Schema:
    return as_schema(yaml.safe_load(path.read_text()))


def main() -> int:
    if not SPEC_PATH.exists():
        print(
            f"OpenAPI v2 spec not found at {SPEC_PATH}. Fetch it with: "
            "curl -f -o openapi-v2.yaml https://zernio.com/openapi-v2.yaml",
            file=sys.stderr,
        )
        return 1
    operations, files = build(load_spec(SPEC_PATH))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (OUTPUT_DIR / name).write_text(content)
    subprocess.run(["ruff", "format", "--quiet", str(OUTPUT_DIR)], check=True)
    namespaces = {operation.namespace for operation in operations}
    print(
        f"Generated client.v2: {len(operations)} operations in {len(namespaces)} namespaces"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
