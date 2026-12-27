"""Restore packaged MCP descriptions before FastMCP inspects handlers."""

import json
import lzma
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import TypeVar

_F = TypeVar("_F", bound=Callable)


@cache
def _descriptions() -> dict[str, str]:
    with lzma.open(Path(__file__).with_name("tool_docs.json.xz")) as stream:
        return json.load(stream)


def with_doc(fn: _F) -> _F:
    fn.__doc__ = _descriptions()[fn.__name__]
    return fn
