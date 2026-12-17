"""Immutable offline state transitions, bounded attempts and cancellation (R03/R08)."""
from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from .contracts import ContractError, ident, integer, digest, require

class Stage(str, Enum):
    PLANNED = "PLANNED"
    RESEARCHED = "RESEARCHED"
    SCRIPT_REVIEWED = "SCRIPT_REVIEWED"
    SCENES_VALIDATED = "SCENES_VALIDATED"
    RENDERED = "RENDERED"
    AUDIO_REVIEWED = "AUDIO_REVIEWED"
    ASSEMBLED = "ASSEMBLED"
    QA_PASSED = "QA_PASSED"
    PRIVATE_UPLOADING = "PRIVATE_UPLOADING"
    PRIVATE_PROCESSING = "PRIVATE_PROCESSING"
    PRIVATE_VERIFIED = "PRIVATE_VERIFIED"
    RELEASE_AUTHORIZED = "RELEASE_AUTHORIZED"
    VISIBILITY_UPDATING = "VISIBILITY_UPDATING"
    PUBLISHED_VERIFIED = "PUBLISHED_VERIFIED"
    WAIT_QUOTA = "WAIT_QUOTA"
    WAIT_RETRY = "WAIT_RETRY"
    PAUSED = "PAUSED"
    QUARANTINED = "QUARANTINED"
    CANCELLED = "CANCELLED"

OFFLINE_PATH = (Stage.PLANNED, Stage.RESEARCHED, Stage.SCRIPT_REVIEWED,
                Stage.SCENES_VALIDATED, Stage.RENDERED, Stage.AUDIO_REVIEWED,
                Stage.ASSEMBLED, Stage.QA_PASSED)
ACTIVE = frozenset(OFFLINE_PATH[:-1])
WAITING = frozenset((Stage.WAIT_QUOTA, Stage.WAIT_RETRY, Stage.PAUSED))
TERMINAL = frozenset((Stage.QUARANTINED, Stage.CANCELLED, Stage.QA_PASSED))
MAX_ATTEMPTS = 3

@dataclass(frozen=True, slots=True)
class StageEvidence:
    job_id: str
    revision: int
    from_stage: Stage
    attempt: int
    status: str
    evidence_digest: str

    def __post_init__(self):
        ident(self.job_id)
        integer(1, 1_000_000)(self.revision)
        integer(1, MAX_ATTEMPTS)(self.attempt)
        require(type(self.from_stage) is Stage and self.from_stage in ACTIVE,
                "invalid evidence stage")
        require(type(self.status) is str and self.status in ("PASS", "FAIL", "UNKNOWN"),
                "invalid evidence status")
        digest(self.evidence_digest)

@dataclass(frozen=True, slots=True)
class Job:
    job_id: str
    revision: int
    deadline: int
    stage: Stage = Stage.PLANNED
    attempt: int = 1
    resume_stage: Stage | None = None

    def __post_init__(self):
        ident(self.job_id)
        integer(1, 1_000_000)(self.revision)
        integer(1)(self.deadline)
        integer(1, MAX_ATTEMPTS)(self.attempt)
        require(type(self.stage) is Stage and self.stage in ACTIVE | WAITING | TERMINAL,
                "external publication state unavailable in offline core")
        if self.stage in WAITING:
            require(type(self.resume_stage) is Stage and self.resume_stage in ACTIVE,
                    "missing resumable stage")
        else:
            require(self.resume_stage is None, "unexpected resume stage")

    def can_dispatch(self, now):
        integer()(now)
        return self.stage in ACTIVE and now < self.deadline

    def _bind(self, evidence):
        require(type(evidence) is StageEvidence and evidence.job_id == self.job_id
                and evidence.revision == self.revision and evidence.from_stage == self.stage
                and evidence.attempt == self.attempt, "stale/mismatched stage evidence")

    def advance(self, evidence, now):
        require(self.can_dispatch(now), "stage is not dispatchable")
        self._bind(evidence)
        require(evidence.status == "PASS", "non-PASS evidence cannot advance")
        next_stage = OFFLINE_PATH[OFFLINE_PATH.index(self.stage)+1]
        return replace(self, stage=next_stage, attempt=1)

    def fail(self, evidence, now):
        integer()(now)
        require(self.stage in ACTIVE, "not an active stage")
        self._bind(evidence)
        require(evidence.status in ("FAIL", "UNKNOWN"), "retry requires failure evidence")
        if self.attempt >= MAX_ATTEMPTS or now >= self.deadline:
            return replace(self, stage=Stage.QUARANTINED, resume_stage=None)
        return replace(self, stage=Stage.WAIT_RETRY, resume_stage=self.stage)

    def wait_for_quota(self, now):
        require(self.can_dispatch(now), "cannot wait from inactive stage")
        return replace(self, stage=Stage.WAIT_QUOTA, resume_stage=self.stage)

    def pause(self, now):
        require(self.can_dispatch(now), "cannot pause from inactive stage")
        return replace(self, stage=Stage.PAUSED, resume_stage=self.stage)

    def resume(self, now):
        integer()(now)
        require(self.stage in WAITING, "not resumable")
        if now >= self.deadline:
            return replace(self, stage=Stage.QUARANTINED, resume_stage=None)
        new_attempt = self.attempt + int(self.stage is Stage.WAIT_RETRY)
        return replace(self, stage=self.resume_stage, resume_stage=None, attempt=new_attempt)

    def cancel(self):
        require(self.stage not in TERMINAL, "terminal job cannot be cancelled")
        return replace(self, stage=Stage.CANCELLED, resume_stage=None)
