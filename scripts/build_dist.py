"""Build both standalone distributions from one temporary source tree."""

import ast
import gzip
import json
import lzma
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path


def compact_snapshot(path: Path) -> None:
    # v2.spec.index_spec uses request metadata and component schemas. Response
    # bodies, examples of responses and webhooks are never used by the server.
    with gzip.open(path) as stream:
        spec = json.load(stream)
    for methods in spec["paths"].values():
        for operation in methods.values():
            if isinstance(operation, dict):
                for key in ("responses", "description", "externalDocs", "examples"):
                    operation.pop(key, None)
    data = {
        "paths": spec["paths"],
        "components": {"schemas": spec["components"]["schemas"]},
    }
    write_data(path.with_suffix(".xz"), data)
    path.unlink()


def write_data(path: Path, data: object) -> None:
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
    path.write_bytes(lzma.compress(raw))


def compact_tools(path: Path) -> None:
    # FastMCP reads the nested handlers' docstrings at decoration time. Store
    # their text together and restore it *before* each @mcp.tool runs.
    source = path.read_text()
    lines = source.splitlines(keepends=True)
    docs = {}
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not any(
            isinstance(d, ast.Call) and ast.unparse(d.func) == "mcp.tool"
            for d in node.decorator_list
        ):
            continue
        doc = ast.get_docstring(node, clean=False)
        if doc is None:
            continue
        if node.name in docs:
            raise ValueError(f"Duplicate tool: {node.name}")
        docs[node.name] = doc
        lines[node.lineno - 1] = (
            " " * node.col_offset + "@_with_doc\n" + lines[node.lineno - 1]
        )
        expr = node.body[0]
        for i in range(expr.lineno - 1, expr.end_lineno):
            lines[i] = ""
    if not docs:
        raise ValueError("No generated MCP tools found")
    write_data(path.with_name("tool_docs.json.xz"), docs)
    path.write_text(
        "".join(lines).replace(
            "def register_generated_tools(",
            "from ._tool_docs import with_doc as _with_doc\n\ndef register_generated_tools(",
            1,
        )
    )


def compact_models(source: str) -> str:
    # datamodel-codegen emits inert string expressions after field declarations.
    # Preserve real class docstrings (Pydantic reads those for JSON Schema).
    lines = source.splitlines(keepends=True)
    for cls in ast.walk(ast.parse(source)):
        if isinstance(cls, ast.ClassDef):
            for node in cls.body[1:]:
                if (
                    isinstance(node, ast.Expr)
                    and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)
                ):
                    for i in range(node.lineno - 1, node.end_lineno):
                        lines[i] = ""
    return "".join(lines)


def share_builders(resources: Path) -> None:
    # Each generated resource repeats the same four private wire-format helpers.
    # Bind them as ordinary instance methods. Only replace exact copies.
    start = "    def _build_query("
    last = "    def _build_payload("
    template = (resources / "accounts.py").read_text()
    if start not in template or last not in template:
        return
    offset = template.index(start)
    end = template.find("\n    def ", template.index(last))
    if end == -1:
        return
    block = template[offset:end]
    functions = textwrap.dedent(block)
    names = [
        node.name
        for node in ast.parse(functions).body
        if isinstance(node, ast.FunctionDef)
    ]
    if names != ["_build_query", "_build_body", "_build_params", "_build_payload"]:
        return
    for path in resources.glob("*.py"):
        text = path.read_text()
        if block in text:
            path.write_text(
                text.replace(
                    block, "    from ._builders import " + ", ".join(names) + "\n"
                )
            )
    (resources / "_builders.py").write_text(
        "from __future__ import annotations\nfrom typing import Any\n\n" + functions
    )


def prepare(root: Path) -> None:
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy(name, root)
    shutil.copytree(
        "src", root / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
    )
    late = root / "src/late"
    share_builders(late / "resources/_generated")
    models = late / "models/_generated/models.py"
    models.write_text(compact_models(models.read_text()))
    mcp = late / "mcp"
    compact_snapshot(mcp / "v2/openapi-v2.json.gz")
    compact_tools(mcp / "generated_tools.py")
    apps = mcp / "apps"
    bundles = list(apps.glob("bundle*/mcp-app.html"))
    write_data(
        apps / "bundles.json.xz",
        {p.parent.name: p.read_text() for p in sorted(bundles)},
    )
    for bundle in bundles:
        bundle.unlink()
    # Link the generated v1 method table rather than repeating it in metadata.
    readme = root / "README.md"
    intro, _, reference = readme.read_text().partition("## SDK Reference\n")
    _, marker, rest = reference.partition("## MCP Server (Claude Desktop)")
    if marker:
        readme.write_text(
            intro
            + "[Full SDK reference](https://github.com/zernio-dev/zernio-python#sdk-reference)\n\n"
            + marker
            + rest
        )


def main() -> None:
    output = Path("dist").resolve()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        prepare(root)
        project = root / "pyproject.toml"
        for name in ("zernio-sdk", "late-sdk"):
            project.write_text(
                project.read_text().replace(
                    'name = "zernio-sdk"', f'name = "{name}"', 1
                )
            )
            subprocess.run(
                ["uv", "build", "--out-dir", str(output)], cwd=root, check=True
            )


if __name__ == "__main__":
    main()
