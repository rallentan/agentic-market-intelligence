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


OBSERVATION = UUID("02000000-0000-4000-8000-000000000002")


class Trade(TypedDict):
    id: str
    order: str
    instrument: str
    at: str
    units: str
    price: str
    fee: str
    fee_asset: str
    fee_ref: str


class Acquisition(Trade):
    observed_at: str


class Commitment(TypedDict):
    asset: str
    original: str
    filled: str
    remaining: str
    status: str
    confirmed_at: str


class Positions(TypedDict):
    debt: str
    credit: str
    credit_used: str
    receivables: str
    unpaid_charges: str
    unsupported: list[str]
    external_movements: list[str]


class Cash(TypedDict):
    cash: str
    held: str
    available: str
    units: str


class Spot(Cash):
    account: str
    source_revision: int
    pair: str
    opening: str
    currency: str
    instrument: str
    as_of: str
    history_start: str
    orders: dict[str, Commitment]
    liabilities: Positions
    acquisitions: list[Acquisition]
    fills: list[Acquisition]
    fees: str
    basis_gap: str
    acquisition_history: str
    coverage: str
    fixture: str
    boundaries: dict[str, str]
    external_movements: list[str]
    unpaid_charges: str
    receivables: str
    mark: None


class StatementLine(TypedDict):
    version: str
    statement_id: str
    source_row: str
    as_of: str
    scope: str
    kind: str
    instrument_id: str
    units: str
    basis_usd: str | None


class Statement(TypedDict):
    statement_id: str
    scope: str
    as_of: str
    rows: list[StatementLine]
    basis_gaps: int


class Revision(TypedDict):
    revision: int
    scope: str
    evidence: Spot | Statement
    published: datetime


class ObservationView(TypedDict):
    revision: int
    spot: Spot | None
    statements: list[Statement]
    history: list[Revision]


class ObservationStore(Protocol):
    def lock(self) -> int: ...
    def view(self, at: int | None = None) -> ObservationView: ...
    def publish(
        self, base: int, scope: str, facts: Spot | Statement, source: UUID, now: datetime
    ) -> int: ...
    def preview(self, s, base: int, facts: Statement, now: datetime) -> dict: ...
    def confirm(self, s, base: int, key: UUID, now: datetime) -> dict: ...
