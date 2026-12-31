from typing import Literal
from uuid import UUID

from fastapi import Request
from pydantic import BaseModel, ConfigDict, Field

from ami.modules.identity.infrastructure import Credential
from ami.modules.identity.infrastructure import Repository as Sessions
from ami.modules.market_data.infrastructure import Catalogue
from ami.modules.operations.infrastructure import Refreshes
from ami.modules.portfolio.application import statement
from ami.modules.portfolio.infrastructure import Observations
from ami.modules.portfolio.public import OBSERVATION
from ami.shared import Refused
from ami.workflows import account_change, account_scope

from .runtime import guarded


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Change(Strict):
    version: int = Field(gt=0, strict=True)
    book_id: UUID


class Refresh(Change):
    command_id: UUID
    resume_id: UUID | None = None
    scenario: Literal[
        "normal",
        "interrupt",
        "resume",
        "missing",
        "excess",
        "unknown",
        "paid",
        "malformed",
        "unsupported",
        "liability",
        "vanished",
        "alias",
        "rate",
        "cursor",
        "provider",
        "rotated",
    ] = "normal"


class Row(Strict):
    version: Literal["1"]
    statement_id: Literal["S1", "S2"]
    source_row: str = Field(pattern=r"^[1-9][0-9]{0,2}$")
    as_of: str = Field(max_length=40)
    scope: Literal["holdings", "commitments"]
    kind: Literal["stock", "etf"]
    instrument_id: Literal["fixture:protected-share", "fixture:tech-fund"]
    units: str = Field(max_length=24)
    basis_usd: str = Field(max_length=24)


class Preview(Change):
    account: Literal["synthetic-securities"]
    rows: list[Row] = Field(min_length=1, max_length=100)


class Confirm(Change):
    command_id: UUID
    preview_id: UUID
    confirm: Literal["import"]


def verify_confirmations(db, command_id=None):
    """Check the recorded decision at its original base, even after later publications."""
    if db.execute(
        """SELECT 1 FROM account_receipt c
        LEFT JOIN statement_preview p ON c.terms='confirm:'||p.id::text
        JOIN observation b ON b.book_id=c.book_id
        LEFT JOIN observed_revision v ON v.source_id=p.id
        WHERE starts_with(c.terms,'confirm:') AND (%s::uuid IS NULL OR c.id=%s)
        AND (
          p.book_id=c.book_id AND p.session_id=c.session_id
          AND p.context_version=c.context_version AND p.context_version>0
          AND p.base BETWEEN 0 AND b.revision
          AND p.issued<=c.created AND c.created<p.expires
          AND p.expires<=p.issued+interval '2 minutes'
          AND CASE WHEN v.source_id IS NULL THEN
            c.outcome=jsonb_build_object('revision',p.base,'duplicate',true)
            AND EXISTS (SELECT 1 FROM observed_revision original
              WHERE original.book_id=p.book_id AND original.revision<=p.base
              AND original.scope='statement' AND original.evidence=p.evidence)
          ELSE
            v.book_id=p.book_id AND v.scope='statement' AND v.evidence=p.evidence
            AND v.revision=p.base+1 AND v.revision<=b.revision
            AND p.issued<=v.published AND v.published<=c.created
            AND c.outcome=jsonb_build_object('revision',v.revision,'duplicate',false)
          END
        ) IS NOT TRUE LIMIT 1""",
        (command_id, command_id),
    ).fetchone():
        raise Refused("Unverified statement confirmation")


def mount_account(app, api, queries, clock):
    def mutate(req, data, operation, key, value, resume_id=None):
        q = queries(req)
        csrf = req.headers["x-ami-csrf"]
        if data.book_id != OBSERVATION:
            raise Refused("Observation required")
        with q.config.open(True) as db:
            initial, checked = guarded(db, clock, q.cookie, csrf, lambda w, s, _: s)
            account_scope(initial, data.version)
            # Keep the existing publication and receipt samples in order, without
            # holding the session across account work. Merge even on rejection.
            interim = Credential(initial, clock)
            interim.latest = max(interim.latest, checked)
            store = Observations(db)
            jobs = Refreshes(db, OBSERVATION)
            sessions = Sessions(db, clock)
            # No account reads or writes after taking the lock needed by Stop.
            # Roll back tentative effects on denial but persist observed expiry.
            with db.transaction():
                guard = None
                failure = None
                try:
                    with db.transaction():
                        if operation == "preview":
                            value = statement(Catalogue(db), value)
                        base = store.lock()
                        result = account_change(
                            initial,
                            data.version,
                            store,
                            jobs,
                            base,
                            interim.now,
                            operation,
                            key,
                            value,
                            resume_id,
                        )
                        if operation == "confirm":
                            verify_confirmations(db, key)
                        guard = sessions.lock(q.cookie, interim=interim)
                        current, observed = guard.require(csrf)
                        if current.session_id != initial.session_id:
                            raise Refused("Session changed")
                        account_scope(current, data.version)
                        store.check_consent(current, observed)
                except Exception as exc:  # noqa: BLE001 - retain denial evidence after rollback
                    failure = exc
                    if guard is None:
                        guard = sessions.lock(q.cookie, interim=interim)
                        try:
                            guard.require(csrf)
                        except Refused as refusal:
                            failure = refusal
                sessions.persist(guard)
            if failure:
                raise failure
            if operation == "preview":
                result["verified_at"] = observed.isoformat()
            return result

    @app.get(api + "/account/sources")
    def sources(request: Request, version: int, revision: int | None = None):
        def fetch(db, s):
            account_scope(s, version)
            with db.transaction():
                # Read one committed version of job status and the scope pointer.
                db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                store = Observations(db)
                state = Refreshes(db, OBSERVATION).status()
                return {
                    **store.view(revision),
                    "book_id": s.book_id,
                    "version": s.version,
                    "products": Catalogue(db).products(),
                    "job": state,
                    "fixture": "observed-read-v1",
                }

        result, now = queries(request)._read(fetch, book=True)
        return {**result, "verified_at": now, "statement_account": "synthetic-securities"}

    @app.get(api + "/account/refresh/{id}")
    def job(request: Request, id: UUID, version: int):
        def fetch(db, s):
            account_scope(s, version)
            return Refreshes(db, OBSERVATION).status(id)

        return queries(request)._read(fetch, book=True)[0]

    @app.post(api + "/account/refresh")
    def start(request: Request, data: Refresh):
        if (data.scenario == "resume") != (data.resume_id is not None):
            raise Refused("Supply the interrupted job only for resume")
        return mutate(request, data, "refresh", data.command_id, data.scenario, data.resume_id)

    @app.post(api + "/account/import-preview")
    def preview(request: Request, data: Preview):
        return mutate(request, data, "preview", None, [r.model_dump() for r in data.rows])

    @app.post(api + "/account/import-confirm")
    def confirm(request: Request, data: Confirm):
        return mutate(request, data, "confirm", data.command_id, data.preview_id)
