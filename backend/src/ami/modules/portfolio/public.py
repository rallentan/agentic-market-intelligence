from datetime import datetime
from typing import Literal, Protocol, TypedDict
from uuid import UUID


class Book(TypedDict):
    id: UUID
    label: str


class Line(TypedDict):
    instrument: str
    name: str
    kind: Literal["stock", "etf", "crypto"]
    units: str
    mark: str | None
    value: str | None


class Snapshot(TypedDict):
    snapshot_id: UUID
    book_id: UUID
    source: str
    as_of: datetime
    currency: Literal["USD"]
    lines: list[Line]
    cash: str
    committed: str
    debt: str
    invested: str | None
    equity: str | None
    reason: str | None


class Books(Protocol):
    def prepare(self, book: UUID | None = None) -> list[Book]: ...
    def list(self) -> list[Book]: ...
    def read(self, book: UUID, snapshot_id: UUID | None = None) -> Snapshot: ...
