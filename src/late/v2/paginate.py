from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from .errors import ZernioV2Error

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Awaitable, Callable, Iterator

    from .operation import CursorLocation, OperationSpec
    from .send_request import RequestInput


@dataclass(frozen=True)
class Page:
    items: list[object]
    next_cursor: str | None


def paginate(
    *,
    operation: OperationSpec,
    request: RequestInput,
    fetch_page: Callable[[RequestInput], object],
) -> Iterator[object]:
    location = operation.cursor or "query"
    page_request = request
    sent_cursors = {cursor_of(request, location)}
    while True:
        page = read_page(fetch_page(page_request))
        yield from page.items
        if page.next_cursor is None:
            return
        check_cursor_moved(
            operation=operation, sent=sent_cursors, received=page.next_cursor
        )
        sent_cursors.add(page.next_cursor)
        page_request = with_cursor(
            request=request, location=location, cursor=page.next_cursor
        )


async def apaginate(
    *,
    operation: OperationSpec,
    request: RequestInput,
    fetch_page: Callable[[RequestInput], Awaitable[object]],
) -> AsyncIterator[object]:
    location = operation.cursor or "query"
    page_request = request
    sent_cursors = {cursor_of(request, location)}
    while True:
        page = read_page(await fetch_page(page_request))
        for item in page.items:
            yield item
        if page.next_cursor is None:
            return
        check_cursor_moved(
            operation=operation, sent=sent_cursors, received=page.next_cursor
        )
        sent_cursors.add(page.next_cursor)
        page_request = with_cursor(
            request=request, location=location, cursor=page.next_cursor
        )


def read_page(page: object) -> Page:
    if not isinstance(page, dict):
        return Page([], None)
    data = page.get("data")
    pagination = page.get("pagination")
    items = list(data) if isinstance(data, list) else []
    if not isinstance(pagination, dict) or pagination.get("hasMore") is not True:
        return Page(items, None)
    next_cursor = pagination.get("nextCursor")
    return Page(
        items, next_cursor if isinstance(next_cursor, str) and next_cursor else None
    )


def check_cursor_moved(
    *, operation: OperationSpec, sent: set[object], received: str
) -> None:
    if received in sent:
        raise ZernioV2Error(
            status=0,
            code="repeated_cursor",
            type="api_error",
            message=f"{operation.method} {operation.path} answered a cursor it was already sent "
            f"({received}); stopping to avoid an endless loop.",
            retryable=False,
            param="cursor",
        )


def cursor_of(request: RequestInput, location: CursorLocation) -> object:
    source = request.body if location == "body" else request.query
    return source.get("cursor") if isinstance(source, dict) else None


def with_cursor(
    *, request: RequestInput, location: CursorLocation, cursor: str
) -> RequestInput:
    if location == "body":
        body = request.body if isinstance(request.body, dict) else {}
        return replace(request, body={**body, "cursor": cursor})
    return replace(request, query={**(request.query or {}), "cursor": cursor})
