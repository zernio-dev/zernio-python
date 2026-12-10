"""Which requests the Zernio API's resource-group gate counts as reads.

Port of isReadOnlyPost / READ_ONLY_POSTS (Schedule-Posts-API
libs/api/resource-groups.ts): keep the two in step. A GET reads; a POST to one
of these paths, or to a path ending in `validations`, reads too. Everything
else is a write, refused to a read-only key or a group it may only read.

Deliberately separate from a tool's readOnlyHint, which also decides client
approval: this only decides whether a credential that cannot write would be
refused the call.
"""

from __future__ import annotations

_READ_ONLY_POSTS = (
    "/v1/calendar/free-busy",
    "/v1/calendar/availability",
    "/v1/analytics/googleanalytics/report",
    "/v1/analytics/googleanalytics/realtime",
    "/v1/analytics/googlesearchconsole/search-analytics",
    "/v1/analytics/googlesearchconsole/url-inspection",
    "/v1/metrics/platform-queries/google-analytics",
    "/v1/automations/preview",
    "/v1/automations/*/preview",
    "/v1/automations/backtest",
    "/v1/automations/*/backtest",
    "/v1/tools/validate/post",
    "/v1/tools/validate/post-length",
    "/v1/tools/validate/media",
)
_SIDE_EFFECT_FREE_LAST_SEGMENT = "validations"
_READ_METHODS = frozenset({"GET", "HEAD"})


def _segments(path: str) -> list[str]:
    segments = [s for s in path.split("?")[0].split("/") if s]
    return segments[1:] if segments[:1] == ["api"] else segments


def _matches(pattern: str, segments: list[str]) -> bool:
    """Only a pattern's `*` matches a spec path's `{param}`, as the API matches real paths."""
    wanted = _segments(pattern)
    return len(wanted) == len(segments) and all(
        w == "*" or w == s for w, s in zip(wanted, segments, strict=True)
    )


def is_read_post(path: str) -> bool:
    segments = _segments(path)
    return bool(segments) and (
        segments[-1] == _SIDE_EFFECT_FREE_LAST_SEGMENT
        or any(_matches(p, segments) for p in _READ_ONLY_POSTS)
    )


def api_reads(method: str, path: str) -> bool:
    """Whether the API's gate counts `method path` (a v1 path) as a read."""
    method = method.upper()
    return method in _READ_METHODS or (method == "POST" and is_read_post(path))


def replaced_v1_reads(replaces_v1: tuple[str, ...] | list[str]) -> bool:
    """For a v2 operation: whether every v1 route it replaces is a read (`"POST /v1/..."` keys)."""
    routes = [r.split(" ", 1) for r in replaces_v1 if " " in r]
    return bool(routes) and all(api_reads(method, path) for method, path in routes)
