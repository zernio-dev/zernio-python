from __future__ import annotations

import gzip
import json
import sys
import time

import httpx

from late.mcp.v2.spec import SNAPSHOT_PATH, index_spec

ATTEMPTS = 3


def fetch_document(url: str) -> dict | None:
    for attempt in range(1, ATTEMPTS + 1):
        try:
            response = httpx.get(url, timeout=60.0, follow_redirects=True)
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            print(
                f"::warning::v2 spec fetch {attempt}/{ATTEMPTS} from {url} failed: {exc}"
            )
            if attempt < ATTEMPTS:
                time.sleep(2 * attempt)
    return None


def main(url: str) -> None:
    document = fetch_document(url)
    if document is None:
        print("::warning::Keeping the committed v2 MCP snapshot.")
        return
    try:
        spec = index_spec(document, source=url)
    except (KeyError, TypeError, AttributeError) as exc:
        print(
            f"::warning::The v2 spec at {url} is malformed ({exc}); keeping the committed v2 MCP snapshot."
        )
        return
    if not spec.operations:
        print(
            f"::warning::The v2 spec at {url} has no operations; keeping the committed v2 MCP snapshot."
        )
        return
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
