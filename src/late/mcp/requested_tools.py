from __future__ import annotations

import difflib
import re
from typing import TYPE_CHECKING

from fastmcp.server.dependencies import get_http_request

if TYPE_CHECKING:
    from collections.abc import Sequence

TOOLS_QUERY_PARAM = "tools"
ALL_TOOLS = "all"
MAX_TOOL_SUGGESTIONS = 3


def requested_tools() -> list[str] | None:
    try:
        request = get_http_request()
    except RuntimeError:
        return None
    raw = request.query_params.get(TOOLS_QUERY_PARAM, "")
    names = [name.strip() for name in raw.split(",") if name.strip()]
    return list(dict.fromkeys(names)) or None


def names_sharing_words(guess: str, names: Sequence[str]) -> list[str]:
    split_camel_case = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", guess)
    guess_words = set(re.findall(r"[a-z0-9]+", split_camel_case.lower()))
    shared = {name: len(guess_words & set(name.split("_"))) for name in names}
    ranked = sorted(
        (n for n, count in shared.items() if count >= 2), key=lambda n: -shared[n]
    )
    return ranked[:MAX_TOOL_SUGGESTIONS]


def closest_names(name: str, names: Sequence[str]) -> list[str]:
    by_spelling = difflib.get_close_matches(name, names, n=MAX_TOOL_SUGGESTIONS)
    by_words = names_sharing_words(name, names)
    return list(dict.fromkeys(by_spelling + by_words))[:MAX_TOOL_SUGGESTIONS]


def unknown_tools_message(unknown: Sequence[str], names: Sequence[str]) -> str:
    parts = []
    for name in unknown:
        closest = closest_names(name, names)
        hint = f" (closest: {', '.join(closest)})" if closest else ""
        parts.append(f"{name}{hint}")
    return (
        f"Unknown tools in ?{TOOLS_QUERY_PARAM}=: {'; '.join(parts)}. "
        f"Use ?{TOOLS_QUERY_PARAM}={ALL_TOOLS} to list every tool."
    )
