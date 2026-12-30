from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, TypedDict
from uuid import UUID


@dataclass(frozen=True)
class Scope:
    token: str
    book_id: UUID
    version: int
    authenticated: datetime
    expires: datetime
    last_seen: datetime
    release_blocked: bool


class State(TypedDict):
    deployment: UUID
    stopped: bool
    generation: int
    verified_at: datetime


class Preview(State):
    preview_id: UUID
    expires: datetime
    book_id: UUID
    version: int


class Controls(Protocol):
    def state(self, lock: bool = False) -> State: ...
    def prepare(self, scope: Scope) -> Preview: ...
    def apply(self, state: State, scope: Scope, preview: UUID | None) -> dict: ...
