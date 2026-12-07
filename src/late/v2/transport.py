from __future__ import annotations

from typing import TYPE_CHECKING

from ._generated.operations import OPERATIONS
from .paginate import apaginate, paginate
from .send_request import RequestInput, asend_request, send_request

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Iterator, Mapping

    from .options import CallOptions
    from .send_request import Connection


class Transport:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def send(
        self,
        *,
        operation_id: str,
        path: Mapping[str, str] | None = None,
        query: Mapping[str, object] | None = None,
        body: object = None,
        options: CallOptions,
    ) -> object:
        request = RequestInput(path=path, query=query, body=body, options=options)
        return self._send(operation_id, request)

    async def asend(
        self,
        *,
        operation_id: str,
        path: Mapping[str, str] | None = None,
        query: Mapping[str, object] | None = None,
        body: object = None,
        options: CallOptions,
    ) -> object:
        request = RequestInput(path=path, query=query, body=body, options=options)
        return await self._asend(operation_id, request)

    def paginate(
        self,
        *,
        operation_id: str,
        path: Mapping[str, str] | None = None,
        query: Mapping[str, object] | None = None,
        body: object = None,
        options: CallOptions,
    ) -> Iterator[object]:
        return paginate(
            operation=OPERATIONS[operation_id],
            request=RequestInput(path=path, query=query, body=body, options=options),
            fetch_page=lambda request: self._send(operation_id, request),
        )

    def apaginate(
        self,
        *,
        operation_id: str,
        path: Mapping[str, str] | None = None,
        query: Mapping[str, object] | None = None,
        body: object = None,
        options: CallOptions,
    ) -> AsyncIterator[object]:
        return apaginate(
            operation=OPERATIONS[operation_id],
            request=RequestInput(path=path, query=query, body=body, options=options),
            fetch_page=lambda request: self._asend(operation_id, request),
        )

    def _send(self, operation_id: str, request: RequestInput) -> object:
        operation = OPERATIONS[operation_id]
        return send_request(
            connection=self.connection, operation=operation, request=request
        ).data

    async def _asend(self, operation_id: str, request: RequestInput) -> object:
        operation = OPERATIONS[operation_id]
        sent = await asend_request(
            connection=self.connection, operation=operation, request=request
        )
        return sent.data
