from dataclasses import dataclass
from typing import Literal, TypedDict
from uuid import UUID

from ami.modules.identity.public import Identity, Session
from ami.modules.operations.public import Receipt, Records, Terms
from ami.modules.policy.public import Controls, Scope, State
from ami.modules.portfolio.public import Book, Books, Snapshot
from ami.shared import Refused


class Context(TypedDict):
    book_id: UUID
    version: int
    mode: Literal["paper"]
    books: list[Book]
    csrf: str


class Portfolio(Snapshot):
    version: int
    mode: Literal["paper"]


class ControlResult(TypedDict):
    receipt: Receipt
    current: State


def context(s: Session, choices: list[Book]) -> Context:
    return {
        "book_id": s.book_id,
        "version": s.version,
        "mode": "paper",
        "books": choices,
        "csrf": s.csrf,
    }


def snapshot(books: Books, s: Session, book: UUID | None, snapshot: UUID | None) -> Portfolio:
    if book and s.book_id != book:
        raise Refused("Wrong book")
    result = books.read(s.book_id, snapshot) if snapshot else books.read(s.book_id)
    return {**result, "version": s.version, "mode": "paper"}


@dataclass
class Actions:
    identity: Identity
    books: Books
    policy: Controls
    records: Records

    def evidence(self, s: Session):
        return {
            "session_id": s.session_id,
            "book_id": s.book_id,
            "context_version": s.version,
            "authenticated": s.authenticated,
        }

    def switch(self, s: Session, book: UUID, version: int, choices: list[Book]) -> Context:
        if s.version != version or book not in [b["id"] for b in choices]:
            raise Refused("Book context changed")
        selected = self.identity.select(s, book)
        self.records.audit("select", book, self.evidence(selected))
        return context(selected, choices)

    def scope(self, s: Session):
        return Scope(
            s.token,
            s.book_id,
            s.version,
            s.authenticated,
            s.expires,
            s.last_seen,
            s.release_blocked,
        )

    def control(self, s: Session, command: UUID, preview: UUID | None) -> ControlResult:
        state = self.policy.state(True)
        terms: Terms = {
            "id": command,
            "operation": "stop" if preview is None else "release",
            "preview_id": preview,
            "deployment": state["deployment"],
        }
        receipt = self.records.previous(command)
        if receipt:
            if receipt != {**terms, "generation": receipt["generation"]}:
                raise Refused("Command ID already used")
        else:
            confirmation = self.policy.apply(state, self.scope(s), preview)
            receipt = {**terms, "generation": state["generation"] + 1}
            self.records.record(receipt, {**self.evidence(s), **confirmation})
            state = self.policy.state()
        return {"receipt": receipt, "current": state}
