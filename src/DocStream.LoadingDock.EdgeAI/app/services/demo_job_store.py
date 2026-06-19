import asyncio
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

JobType = Literal["video", "youtube"]
JobStatus = Literal["pending", "running", "completed", "failed"]


@dataclass
class DemoJob:
    id: str
    type: JobType
    status: JobStatus
    created_at: str
    frames_processed: int = 0
    total_frames: int = 0
    results: list[dict[str, Any]] = field(default_factory=list)
    error: str | None = None


class DemoJobStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[str, DemoJob] = {}
        self._processing = asyncio.Semaphore(1)

    @property
    def processing_semaphore(self) -> asyncio.Semaphore:
        return self._processing

    def create(self, job_type: JobType) -> DemoJob:
        job = DemoJob(
            id=str(uuid.uuid4()),
            type=job_type,
            status="pending",
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        with self._lock:
            self._jobs[job.id] = job
        return job

    def get(self, job_id: str) -> DemoJob | None:
        with self._lock:
            return self._jobs.get(job_id)

    def list_recent(self, limit: int = 20) -> list[DemoJob]:
        with self._lock:
            jobs = sorted(self._jobs.values(), key=lambda item: item.created_at, reverse=True)
            return jobs[:limit]

    def update(self, job_id: str, **kwargs: Any) -> DemoJob | None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            for key, value in kwargs.items():
                setattr(job, key, value)
            return job

    def append_result(self, job_id: str, result: dict[str, Any]) -> None:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is not None:
                job.results.append(result)


demo_job_store = DemoJobStore()
