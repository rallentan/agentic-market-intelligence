"""Verify a stopped fixture on a disposable copy with no worker or web server."""

from pathlib import Path
from shutil import copyfile, copytree

from ami.modules.identity.infrastructure import verify_owner
from ami.modules.operations.infrastructure import verify_worker
from ami.modules.portfolio.infrastructure import Repository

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
                     (SELECT 1 FROM opening_identity i WHERE i.book_id=a.book_id) LIMIT 1""").fetchone():
        raise RuntimeError("Unknown session book in audit history")
    verify_worker(db, state["deployment"])
    return {
        **state,
        "balances": values,
        "audit_count": db.execute("SELECT count(*) AS total FROM audit").fetchone()["total"],
    }
