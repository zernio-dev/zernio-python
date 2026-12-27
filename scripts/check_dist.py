"""Verify both published names in separate clean environments, offline at runtime."""

import asyncio
import gzip
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def smoke(name):
    from importlib.metadata import distribution

    import httpx
    import sentry_sdk

    import late
    import zernio
    from late.client.base import BaseClient
    from late.mcp.v2.spec import index_spec, read_snapshot

    dist = distribution(name)
    assert late.__all__ == zernio.__all__
    assert all(getattr(late, k) is getattr(zernio, k) for k in late.__all__)
    assert (
        late.__version__ == zernio.__version__ == dist.version == BaseClient.SDK_VERSION
    )
    assert late.Late is zernio.Zernio
    # The telemetry middleware calls this on every MCP request.
    assert callable(sentry_sdk.start_transaction)
    original = (
        Path(__file__).resolve().parents[1] / "src/late/mcp/v2/openapi-v2.json.gz"
    )
    with gzip.open(original) as stream:
        expected = index_spec(json.load(stream), source="test")
    assert (
        expected.operations and index_spec(read_snapshot(), source="test") == expected
    )
    assert {e.name for e in dist.entry_points} == {
        "late-mcp",
        "zernio-mcp",
        "late-mcp-http",
        "zernio-mcp-http",
    }
    for entry in dist.entry_points:
        assert callable(entry.load())

    calls = []

    def respond(request):
        calls.append((request.method, request.url.path))
        return httpx.Response(200, json={"data": [{"id": "test"}]})

    transport = httpx.MockTransport(respond)
    sync = zernio.Zernio(api_key="mock", transport=transport)
    result = sync.v2.accounts.list_accounts()
    assert result["data"] == [{"id": "test"}]

    async def check_async():
        async with late.Late(api_key="mock", async_transport=transport) as client:
            assert await client.v2.accounts.alist_accounts() == result

    asyncio.run(check_async())
    assert calls == [("GET", "/v2/accounts")] * 2
    print(
        f"{name} {dist.version}: exports, entry points, offline snapshot and sync/async OK"
    )


def check():
    import tomllib

    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    for name in ("zernio-sdk", "late-sdk"):
        wheel = Path("dist", name.replace("-", "_") + f"-{version}-py3-none-any.whl")
        with tempfile.TemporaryDirectory() as env:
            python = Path(env) / "bin/python"
            subprocess.run(["uv", "venv", "--python", "3.11", env], check=True)
            subprocess.run(
                [
                    "uv",
                    "pip",
                    "install",
                    "--python",
                    str(python),
                    f"{wheel.resolve()}[mcp]",
                ],
                check=True,
            )
            subprocess.run(
                [str(python), "-I", str(Path(__file__).resolve()), name],
                cwd=env,
                env={**os.environ, "ZERNIO_V2_SPEC_URL": ""},
                check=True,
            )


if __name__ == "__main__":
    if len(sys.argv) > 1:
        smoke(sys.argv[1])
    else:
        check()
