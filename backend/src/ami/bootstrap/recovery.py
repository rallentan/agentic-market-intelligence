"""Verify a stopped fixture on a disposable copy with no worker or web server."""

from pathlib import Path
from shutil import copyfile, copytree

from ami.modules.identity.infrastructure import verify_owner
from ami.modules.market_data.infrastructure import Catalogue
from ami.modules.operations.infrastructure import verify_worker
from ami.modules.portfolio.application import (
    check_balance,
    check_scope,
    checkpoint,
    reconcile,
    statement,
)
from ami.modules.portfolio.infrastructure import Observations, Repository
from ami.shared import Refused

from .account import Row, verify_confirmations
from .cluster import disposable, running


def drill(home: Path):
    data = home / "data"
    if (data / "postmaster.pid").exists() or (home / "shutdown.pending").exists():
        raise RuntimeError("Stop AMI before the recovery drill.")
    with disposable(home) as copy:
        copytree(data, copy / "data")
        copyfile(home / "postgres.dpapi", copy / "postgres.dpapi")
        if (data / "postmaster.pid").exists():
            raise RuntimeError("Source started during copy")
        with running(copy) as admin, admin.open() as db:
            db.execute("SET TRANSACTION READ ONLY")
            return verify(db)


def verify(db):
    state = db.execute(
        "SELECT deployment,generation,stopped FROM control JOIN control_history USING(deployment,generation,stopped)"
    ).fetchone()
    if not state:
        raise RuntimeError("Stop status unknown. Control evidence mismatch.")
    verify_owner(db)
    values = Repository(db).verify_opening()
    # Reconcile session evidence only on the isolated copy, after validating both identities.
    if db.execute("""SELECT 1 FROM audit a WHERE a.session_id IS NOT NULL AND NOT EXISTS
                     (SELECT 1 FROM opening_identity i WHERE i.book_id=a.book_id) AND NOT EXISTS (SELECT 1 FROM observation o WHERE o.book_id=a.book_id) LIMIT 1""").fetchone():
        raise RuntimeError("Unknown session book in audit history")
    verify_worker(db, state["deployment"])
    # Inspect the same immutable inputs without running a queue or reissuing reads.
    try:
        observed = verify_intake(db)
    except (Refused, KeyError, TypeError, ValueError, AttributeError, IndexError) as exc:
        raise RuntimeError("Unverified observation evidence") from exc
    if db.execute("""SELECT 1 FROM observed_revision v JOIN observation b USING(book_id)
        WHERE v.revision>b.revision OR
        (v.scope='spot' AND NOT EXISTS (
          SELECT 1 FROM refresh r WHERE r.id=v.source_id AND r.state='complete'
          AND r.result=v.revision AND r.base+1=r.result))
        OR (v.scope='statement' AND NOT EXISTS (
          SELECT 1 FROM account_receipt c
          WHERE c.terms='confirm:'||v.source_id::text)) LIMIT 1""").fetchone():
        raise RuntimeError("Unverified observation source")
    if db.execute("""SELECT 1 FROM refresh r JOIN observation b USING(book_id)
        WHERE r.base>b.revision OR NOT EXISTS (
          SELECT 1 FROM account_receipt c WHERE c.outcome->>'job_id'=r.id::text AND c.terms='refresh:'||r.scenario)
        OR (r.state='running' AND (r.generation=0 OR r.deadline<=r.started))
        OR (r.state='complete' AND (r.generation=0 OR r.result NOT IN (r.base,r.base+1)
          OR (r.result<>r.base AND NOT EXISTS (SELECT 1 FROM observed_revision v
          WHERE v.source_id=r.id AND v.scope='spot' AND v.revision=r.result)))) LIMIT 1""").fetchone():
        raise RuntimeError("Unverified refresh claim")
    return {
        **state,
        "balances": values,
        "observation_revision": observed["revision"],
        "audit_count": db.execute("SELECT count(*) AS total FROM audit").fetchone()["total"],
    }


def verify_intake(db):
    store = Observations(db)
    view = store.view()
    verify_confirmations(db)
    scopes = set()
    for entry in view["history"]:
        if entry["scope"] == "statement":
            facts = entry["evidence"]
            rows = [
                Row.model_validate(
                    {**r, "basis_usd": "" if r["basis_usd"] is None else r["basis_usd"]}
                ).model_dump()
                for r in facts["rows"]
            ]
            if statement(Catalogue(db), rows) != facts or facts["scope"] in scopes:
                raise Refused("Invalid statement evidence")
            scopes.add(facts["scope"])
    if len(scopes) != len(view["statements"]):
        raise Refused("Repeated statement identity")
    for job in db.execute("SELECT * FROM refresh WHERE state<>'failed'").fetchall():
        run = job["id"]
        evidence = store.inputs(run)
        trades, fees = store.pages(run, "trades"), store.pages(run, "fees")
        if not evidence:
            if (
                trades
                or fees
                or job["state"] in ("paused", "complete")
                or (job["state"] == "queued" and job["generation"])
            ):
                raise Refused("Missing source binding")
            continue
        scope = evidence["scope"]
        check_scope(scope)
        fills, next_trade, _ = checkpoint(trades, "trades", scope)
        ledger, next_fee, _ = checkpoint(fees, "fees", scope)
        if (fees and next_trade is not None) or (
            job["state"] in ("paused", "queued")
            and (next_trade is not None or not fees or next_fee is None)
        ):
            raise Refused("Invalid continuation")
        if job["state"] != "complete":
            check_balance(evidence["balances"])
            continue
        if next_trade is not None or next_fee is not None:
            raise Refused("Missing final page")
        prior = store.view(job["base"])["spot"]
        expected = reconcile(prior, evidence, fills, ledger)
        if (
            job["result"] != job["base"] + (expected != prior)
            or store.view(job["result"])["spot"] != expected
        ):
            raise Refused("Comparison mismatch")
    return view
