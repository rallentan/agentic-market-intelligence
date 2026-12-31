from dataclasses import dataclass
from typing import Literal, TypedDict
from uuid import UUID

from ami.modules.identity.public import Identity, Session
from ami.modules.operations.public import Receipt, Records, RefreshJobs, Terms
from ami.modules.policy.public import Controls, Scope, State
from ami.modules.portfolio.public import OBSERVATION, Book, Books, ObservationStore, Snapshot
from ami.shared import Refused


class Context(TypedDict):
    book_id: UUID
    version: int
    mode: Literal["paper", "observation"]
    books: list[Book]
    csrf: str


class Portfolio(Snapshot):
    version: int
    mode: Literal["paper"]


class ControlResult(TypedDict):
    receipt: Receipt
    current: State


def context(s: Session, choices: list[Book], include_observation=False) -> Context:
    observing = s.book_id == OBSERVATION
    return {
        "book_id": s.book_id,
        "version": s.version,
        "mode": "observation" if observing else "paper",
        "books": choices
        if observing or include_observation
        else [b for b in choices if b["id"] != OBSERVATION],
        "csrf": s.csrf,
    }


def snapshot(books: Books, s: Session, book: UUID | None, snapshot: UUID | None) -> Portfolio:
    if s.book_id == OBSERVATION:
        raise Refused("Select account sources")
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

    def switch(
        self, s: Session, book: UUID, version: int, choices: list[Book], include_observation=False
    ) -> Context:
        if s.version != version or book not in [b["id"] for b in choices]:
            raise Refused("Book context changed")
        selected = self.identity.select(s, book)
        self.records.audit("select", book, self.evidence(selected))
        return context(selected, choices, include_observation)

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


def account_scope(session, version):
    if session.book_id != OBSERVATION or session.version != version:
        raise Refused("Select the current observation book")


def account_change(
    s: Session,
    version: int,
    store: ObservationStore,
    jobs: RefreshJobs,
    base: int,
    clock,
    operation,
    command_id,
    value,
    resume_id=None,
):
    account_scope(s, version)
    terms = f"{operation}:{value}"
    if resume_id is not None:
        terms += f":{resume_id}"
    if command_id is not None:
        previous = jobs.prior(s, command_id, terms)
        if previous:
            return previous
    now = clock()
    if operation == "preview":
        return store.preview(s, base, value, now)
    if operation == "confirm":
        result = store.confirm(s, base, value, now)
    elif operation == "refresh":
        result = jobs.admit(base, value, now, resume_id)
    else:
        raise Refused("Invalid operation")
    jobs.record(s, command_id, terms, result, clock())
    return result


def publish_spot(store: ObservationStore, jobs: RefreshJobs, job, clock, facts, check_capability):
    head = store.lock()
    jobs.validate(job, clock)
    if head != job["base"]:
        raise Refused("Observation changed during refresh")
    check_capability()
    if store.view(head)["spot"] != facts:
        head = store.publish(head, "spot", facts, job["id"], clock())
    jobs.finish(job, "complete", clock, head)
