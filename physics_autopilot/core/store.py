"""SQLite OFFLINE fixture implementation of durable queue/fencing port (R09).
Production uses PostgreSQL with atomic stage/artifact/outbox transactions.
This fixture does not establish exactly-once external side effects.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import sqlite3
from typing import Protocol
from .contracts import require, ident, integer, digest

@dataclass(frozen=True, slots=True)
class Lease:
    job_id: str
    revision: int
    worker: str
    token: int
    issued_at: int
    expires_at: int

    def __post_init__(self):
        ident(self.job_id)
        ident(self.worker)
        integer(1, 1_000_000)(self.revision)
        integer(1)(self.token)
        integer()(self.issued_at)
        integer()(self.expires_at)
        require(self.issued_at < self.expires_at, "invalid lease lifetime")

class QueuePort(Protocol):
    def enqueue(self, job_id, revision, input_digest): ...
    def claim(self, job_id, revision, worker, now, ttl) -> Lease | None: ...
    def complete(self, lease: Lease, output_digest, now): ...
    def cancel(self, job_id, revision): ...

class FixtureQueue:
    def __init__(self, path: Path):
        require(isinstance(path, Path) and path.name not in ("", ":memory:")
                and not path.is_symlink(), "persistent fixture file required")
        self.path = path
        with self._tx() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS fixture_jobs(
                job_id TEXT NOT NULL, revision INTEGER NOT NULL,
                input_digest TEXT NOT NULL, state TEXT NOT NULL,
                token INTEGER NOT NULL DEFAULT 0, worker TEXT,
                issued_at INTEGER, expires_at INTEGER, output_digest TEXT,
                PRIMARY KEY(job_id, revision))""")

    @contextmanager
    def _tx(self):
        db = sqlite3.connect(self.path, timeout=5, isolation_level=None)
        db.row_factory = sqlite3.Row
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    @staticmethod
    def _identity(job_id, revision):
        ident(job_id)
        integer(1, 1_000_000)(revision)

    @staticmethod
    def _row(db, job_id, revision):
        return db.execute("SELECT * FROM fixture_jobs WHERE job_id=? AND revision=?",
                          (job_id, revision)).fetchone()

    @staticmethod
    def _matches(row, lease, now):
        return (row is not None and row["state"] == "LEASED"
                and row["token"] == lease.token and row["worker"] == lease.worker
                and row["issued_at"] == lease.issued_at and row["expires_at"] == lease.expires_at
                and lease.issued_at <= now < lease.expires_at)

    def enqueue(self, job_id, revision, input_digest):
        self._identity(job_id, revision)
        digest(input_digest)
        with self._tx() as db:
            row = self._row(db, job_id, revision)
            if row:
                require(row["input_digest"] == input_digest, "conflicting replay")
                return False
            db.execute("INSERT INTO fixture_jobs(job_id,revision,input_digest,state) VALUES(?,?,?,'QUEUED')",
                       (job_id, revision, input_digest))
            return True

    def claim(self, job_id, revision, worker, now, ttl):
        self._identity(job_id, revision)
        ident(worker)
        integer()(now)
        integer(1, 3600)(ttl)
        integer()(now + ttl)
        with self._tx() as db:
            row = self._row(db, job_id, revision)
            if row is None or not (row["state"] == "QUEUED" or
                (row["state"] == "LEASED" and row["expires_at"] <= now)):
                return None
            lease = Lease(job_id, revision, worker, row["token"]+1, now, now+ttl)
            db.execute("""UPDATE fixture_jobs SET state='LEASED', token=?,worker=?,
                       issued_at=?,expires_at=? WHERE job_id=? AND revision=?""",
                       (lease.token, worker, now, now+ttl, job_id, revision))
            return lease

    def can_dispatch(self, lease, now):
        require(type(lease) is Lease, "lease required")
        integer()(now)
        with self._tx() as db:
            return self._matches(self._row(db, lease.job_id, lease.revision), lease, now)

    def complete(self, lease, output_digest, now):
        require(type(lease) is Lease, "lease required")
        digest(output_digest)
        integer()(now)
        with self._tx() as db:
            row = self._row(db, lease.job_id, lease.revision)
            if row and row["state"] == "COMPLETED":
                require(row["token"] == lease.token and row["worker"] == lease.worker
                        and row["issued_at"] == lease.issued_at and row["expires_at"] == lease.expires_at
                        and row["output_digest"] == output_digest, "conflicting completion replay")
                return "REPLAY"
            require(self._matches(row, lease, now), "stale or cancelled lease")
            db.execute("""UPDATE fixture_jobs SET state='COMPLETED', output_digest=?
                        WHERE job_id=? AND revision=?""",
                       (output_digest, lease.job_id, lease.revision))
            return "COMPLETED"

    def cancel(self, job_id, revision):
        self._identity(job_id, revision)
        with self._tx() as db:
            row = self._row(db, job_id, revision)
            require(row is not None and row["state"] in ("QUEUED", "LEASED", "CANCELLED"),
                    "job not cancellable")
            if row["state"] != "CANCELLED":
                db.execute("UPDATE fixture_jobs SET state='CANCELLED' WHERE job_id=? AND revision=?",
                           (job_id, revision))
            return True

    def snapshot(self, job_id, revision):
        self._identity(job_id, revision)
        with self._tx() as db:
            row = self._row(db, job_id, revision)
            return dict(row) if row else None
