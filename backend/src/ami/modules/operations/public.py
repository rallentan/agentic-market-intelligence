from datetime import datetime
from typing import Literal, Protocol, TypedDict
from uuid import UUID


class Terms(TypedDict):
    id: UUID
    operation: Literal["stop", "release"]
    preview_id: UUID | None
    deployment: UUID


class Receipt(Terms):
    generation: int


class Pulse(TypedDict):
    singleton: bool
    started: datetime
    last_seen: datetime
    last_success: datetime | None
    failed_at: datetime | None
    gap_start: datetime | None
    gap_end: datetime | None


class Health(TypedDict):
    now: datetime
    pulse: Pulse | None
    worker: Literal["Waiting", "Current", "Delayed", "Failed"]


class Records(Protocol):
    def audit(self, event: str, ref: UUID, evidence: dict) -> None: ...
    def previous(self, command: UUID) -> Receipt | None: ...
    def record(self, receipt: Receipt, evidence: dict) -> None: ...


class RefreshJobs(Protocol):
    def prior(self, s, key: UUID, terms: str) -> dict | None: ...
    def record(self, s, key: UUID, terms: str, result: dict, now: datetime) -> None: ...
    def admit(
        self, base: int, scenario: str, now: datetime, resume_id: UUID | None = None
    ) -> dict: ...
    def validate(self, job: dict, clock) -> None: ...
    def finish(
        self,
        job: dict,
        state: str,
        clock,
        result: int | None = None,
        reason: str | None = None,
        gap: dict | None = None,
    ) -> None: ...
