"""Single-process offline dispatch barrier (R08).
The lock serializes fixture calls and cancellation. A call already started
may complete; cancellation must not be interpreted as remote rollback.
Production must implement the same contract with durable job/outbox fencing.
"""
from __future__ import annotations

from threading import RLock
from .contracts import require
from .workflow import Job
from .store import FixtureQueue, Lease

class FixtureDispatchGuard:
    def __init__(self, job, queue, lease):
        require(type(job) is Job and type(queue) is FixtureQueue and type(lease) is Lease,
                "fixture job, queue and lease required")
        require(job.job_id == lease.job_id and job.revision == lease.revision,
                "lease belongs to another job revision")
        self._job = job
        self._queue = queue
        self._lease = lease
        self._lock = RLock()
        self._inflight = False

    @property
    def job(self):
        with self._lock:
            return self._job

    def dispatch(self, now, operation):
        """Fixture-only callable; no external transport is supplied by this module."""
        with self._lock:
            require(callable(operation) and not self._inflight, "invalid/concurrent dispatch")
            require(self._job.can_dispatch(now)
                    and self._queue.can_dispatch(self._lease, now), "dispatch denied")
            self._inflight = True
            try:
                return operation()
            finally:
                self._inflight = False

    def pause(self, now):
        with self._lock:
            self._job = self._job.pause(now)
            return self._job

    def cancel(self):
        with self._lock:
            updated = self._job.cancel()
            self._queue.cancel(updated.job_id, updated.revision)
            self._job = updated
            return updated
