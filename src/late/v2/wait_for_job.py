from __future__ import annotations

import math
import time
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

from ..client.base import _retry_after_seconds
from .errors import ZernioV2Error, ZernioV2JobError
from .send_request import Deadline, SentResponse, asleep, raise_if_cancelled, sleep

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from ._generated.types import Job
    from .options import CancelToken

DEFAULT_WAIT_TIMEOUT_SECONDS = 600.0
DEFAULT_INTERVAL_SECONDS = 2.0


@dataclass(frozen=True, kw_only=True)
class WaitSettings:
    timeout: float
    interval: float
    cancel: CancelToken | None


@dataclass(kw_only=True)
class JobWait:
    job_id: str
    deadline_at: float
    interval: float
    last_seen: Job | None = None

    @classmethod
    def start(cls, job: str | Mapping[str, object], settings: WaitSettings) -> JobWait:
        timeout = non_negative_or(settings.timeout, DEFAULT_WAIT_TIMEOUT_SECONDS)
        return cls(
            job_id=job_id_of(job),
            deadline_at=time.monotonic() + timeout,
            interval=non_negative_or(settings.interval, DEFAULT_INTERVAL_SECONDS),
        )

    def deadline(self) -> Deadline | None:
        if math.isinf(self.deadline_at):
            return None
        return Deadline(at=self.deadline_at, error=self.timeout_error)

    def timeout_error(self, cause: ZernioV2Error | None = None) -> ZernioV2JobError:
        error = ZernioV2JobError(
            job_id=self.job_id, reason="timeout", job=self.last_seen
        )
        error.__cause__ = cause
        return error

    def wait_after(self, sent: SentResponse) -> float | None:
        job = cast("Job", sent.data)
        self.last_seen = job
        status = job.get("status") if isinstance(job, dict) else None
        if status == "succeeded":
            return None
        if status == "failed":
            raise ZernioV2JobError(job_id=self.job_id, reason="failed", job=job)
        wait = _retry_after_seconds(sent.headers.get("Retry-After"))
        wait = self.interval if wait is None else wait
        if time.monotonic() + wait > self.deadline_at:
            raise self.timeout_error()
        return wait


def wait_for_job(
    *,
    job: str | Mapping[str, object],
    settings: WaitSettings,
    fetch_job: Callable[[str, Deadline | None], SentResponse],
) -> Job:
    state = JobWait.start(job, settings)
    while True:
        raise_if_cancelled(settings.cancel)
        wait = state.wait_after(fetch_job(state.job_id, state.deadline()))
        if wait is None:
            return cast("Job", state.last_seen)
        sleep(wait, settings.cancel)


async def await_for_job(
    *,
    job: str | Mapping[str, object],
    settings: WaitSettings,
    fetch_job: Callable[[str, Deadline | None], Awaitable[SentResponse]],
) -> Job:
    state = JobWait.start(job, settings)
    while True:
        raise_if_cancelled(settings.cancel)
        wait = state.wait_after(await fetch_job(state.job_id, state.deadline()))
        if wait is None:
            return cast("Job", state.last_seen)
        await asleep(wait, settings.cancel)


def job_id_of(job: str | Mapping[str, object]) -> str:
    source = job.get("job") if not isinstance(job, str) and "job" in job else job
    job_id = source.get("id") if isinstance(source, Mapping) else source
    if not isinstance(job_id, str) or not job_id:
        raise ZernioV2Error(
            status=0,
            code="invalid_job",
            type="invalid_request_error",
            message="wait_for_job needs a job id or a job with an id.",
            retryable=False,
            param="job",
        )
    return job_id


def non_negative_or(value: float, fallback: float) -> float:
    return value if value >= 0 else fallback
