from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class Session:
    token: str
    csrf: str
    authenticated: datetime
    expires: datetime
    book_id: UUID
    version: int
    session_id: UUID
    last_seen: datetime
    release_blocked: bool


class Identity(Protocol):
    def login(self, password: str, previous: str, book: UUID) -> str: ...
    def revoke(self, token: str) -> None: ...
    def select(self, session: Session, book: UUID) -> Session: ...
