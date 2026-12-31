from uuid import uuid4

from argon2 import PasswordHasher

from ami.modules.portfolio.infrastructure import FIXTURES, Repository, seed

from .cluster import ROOT

VERSION = 7


def bootstrap(db, password, now):
    if db.execute("SELECT 1 FROM pg_tables WHERE schemaname='public'").fetchone():
        raise RuntimeError("Refusing existing schema")
    deployment = uuid4()
    db.execute((ROOT / "backend/migrations/001_foundation.sql").read_text())
    db.execute("INSERT INTO schema_revision VALUES(1,%s)", (deployment,))
    db.execute("INSERT INTO control VALUES(true,%s,0,false)", (deployment,))
    db.execute("INSERT INTO owner_account VALUES(true,%s)", (PasswordHasher().hash(password),))
    for label, values in FIXTURES.items():
        seed(db, label, *values)
    db.execute(
        "INSERT INTO audit(at_time,event,reference) VALUES(%s,'bootstrap',%s)", (now, deployment)
    )


def migrate(db, password, now):
    if not db.execute("SELECT to_regclass('public.schema_revision') AS id").fetchone()["id"]:
        bootstrap(db, password, now)
    revisions = db.execute(
        "SELECT version FROM schema_revision JOIN control USING(deployment)"
    ).fetchall()
    if len(revisions) != 1 or revisions[0]["version"] not in range(1, VERSION + 1):
        raise RuntimeError("Unverified installation. Restore required.")
    if revisions[0]["version"] == 1:
        db.execute((ROOT / "backend/migrations/002_remediation.sql").read_text(encoding="utf-8"))
    if revisions[0]["version"] < 3:
        db.execute((ROOT / "backend/migrations/003_consistency.sql").read_text(encoding="utf-8"))
        if revisions[0]["version"] == 1:
            db.execute("""UPDATE schema_revision SET legacy_seen=p.last_seen,
                       legacy_gap_start=p.gap_start,legacy_gap_end=p.gap_end FROM pulse p""")
    if revisions[0]["version"] < 4:
        db.execute((ROOT / "backend/migrations/004_history.sql").read_text(encoding="utf-8"))
    if revisions[0]["version"] < 5:
        db.execute(
            (ROOT / "backend/migrations/005_bootstrap_order.sql").read_text(encoding="utf-8")
        )
    if revisions[0]["version"] < 6:
        db.execute((ROOT / "backend/migrations/006_observation.sql").read_text(encoding="utf-8"))
    if revisions[0]["version"] < VERSION:
        db.execute((ROOT / "backend/migrations/007_intake.sql").read_text(encoding="utf-8"))
    if not db.execute(
        "SELECT 1 FROM control JOIN control_history USING(deployment,generation,stopped)"
    ).fetchone():
        raise RuntimeError("Unverified installation. Restore required.")
    Repository(db).verify_opening()
