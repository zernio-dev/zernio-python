from __future__ import annotations

import math
from typing import TYPE_CHECKING

from ..client.base import BaseClient
from ._generated.namespaces import V2Namespaces
from .send_request import (
    Connection,
    RequestInput,
    asend_request,
    normalize_timeout,
    send_request,
)
from .transport import Transport
from .wait_for_job import (
    DEFAULT_INTERVAL_SECONDS,
    DEFAULT_WAIT_TIMEOUT_SECONDS,
    WaitSettings,
    await_for_job,
    wait_for_job,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    import httpx

    from ._generated.types import Job
    from .options import CallOptions, CancelToken, V2Options
    from .send_request import Deadline, SentResponse

DEFAULT_BASE_URL = "https://api.zernio.com/v2"
DEFAULT_TIMEOUT_SECONDS = 60.0
DEFAULT_MAX_RETRIES = 3


class V2Client(V2Namespaces):
    def __init__(self, connection: Connection) -> None:
        super().__init__(Transport(connection))
        self._connection = connection

    def wait_for_job(
        self,
        job: str | Mapping[str, object],
        *,
        timeout: float = DEFAULT_WAIT_TIMEOUT_SECONDS,
        interval: float = DEFAULT_INTERVAL_SECONDS,
        cancel: CancelToken | None = None,
    ) -> Job:
        settings = WaitSettings(timeout=timeout, interval=interval, cancel=cancel)

        def fetch_job(job_id: str, deadline: Deadline | None) -> SentResponse:
            return send_request(
                connection=self._connection,
                operation_id="getJob",
                request=_job_request(job_id, cancel),
                deadline=deadline,
            )

        return wait_for_job(job=job, settings=settings, fetch_job=fetch_job)

    async def await_for_job(
        self,
        job: str | Mapping[str, object],
        *,
        timeout: float = DEFAULT_WAIT_TIMEOUT_SECONDS,
        interval: float = DEFAULT_INTERVAL_SECONDS,
        cancel: CancelToken | None = None,
    ) -> Job:
        settings = WaitSettings(timeout=timeout, interval=interval, cancel=cancel)

        async def fetch_job(job_id: str, deadline: Deadline | None) -> SentResponse:
            return await asend_request(
                connection=self._connection,
                operation_id="getJob",
                request=_job_request(job_id, cancel),
                deadline=deadline,
            )

        return await await_for_job(job=job, settings=settings, fetch_job=fetch_job)


def _job_request(job_id: str, cancel: CancelToken | None) -> RequestInput:
    options: CallOptions = {} if cancel is None else {"cancel": cancel}
    return RequestInput(path={"jobId": job_id}, options=options)


def create_v2_client(
    *,
    api_key: Callable[[], str],
    user_agent: str | None,
    transport: httpx.BaseTransport | None,
    async_transport: httpx.AsyncBaseTransport | None = None,
    async_client: httpx.AsyncClient | None = None,
    options: V2Options | None,
) -> V2Client:
    settings: V2Options = options or {}
    resolved_async_transport = settings.get("async_transport", async_transport)
    resolved_async_client = settings.get("async_client", async_client)
    sdk_token = f"late-python-sdk/{BaseClient.SDK_VERSION} (v2)"
    return V2Client(
        Connection(
            api_key=api_key,
            base_url=settings.get("base_url", DEFAULT_BASE_URL),
            headers={"User-Agent": " ".join(filter(None, [user_agent, sdk_token]))},
            timeout=normalize_timeout(settings.get("timeout", DEFAULT_TIMEOUT_SECONDS)),
            max_retries=_max_retries(settings.get("max_retries")),
            transport=transport,
            async_transport=resolved_async_transport,
            async_client=resolved_async_client,
            deadline=normalize_timeout(settings.get("deadline")),
            on_attempt=settings.get("on_attempt"),
        )
    )


def _max_retries(value: int | None) -> int:
    if value is None or not math.isfinite(value) or value < 0:
        return DEFAULT_MAX_RETRIES
    return int(value)
