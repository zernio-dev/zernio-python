from __future__ import annotations

import gzip
import json
import sys

import httpx

from late.mcp.v2.spec import SNAPSHOT_PATH, index_spec


def main(url: str) -> None:
    response = httpx.get(url, timeout=60.0, follow_redirects=True)
    response.raise_for_status()
    document = response.json()
    spec = index_spec(document, source=url)
    with (
        SNAPSHOT_PATH.open("wb") as raw,
        gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, compresslevel=9) as snapshot,
    ):
        snapshot.write(
            json.dumps(document, separators=(",", ":"), ensure_ascii=False).encode()
        )
    print(f"v2 MCP snapshot: {spec.version}, {len(spec.operations)} operations")


if __name__ == "__main__":
    main(sys.argv[1])
