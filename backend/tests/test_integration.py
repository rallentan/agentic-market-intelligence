import json
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

import psycopg
import pytest
from psycopg import sql

from ami.bootstrap.api import API, COOKIE
from ami.bootstrap.cluster import ROOT
from ami.bootstrap.migrate import migrate
from ami.bootstrap.runtime import tick
from ami.modules.portfolio.infrastructure import OPENING, seed
from ami.shared import Refused


def cid():
    return str(uuid4())


def stop(c, key=None):
    return c.post(API + "/control/stop", json={"command_id": key or cid()})


def preview(c):
    return c.post(API + "/control/release-preview").json()["preview_id"]


def release(c, p, key=None):
    return c.post(
        API + "/control/release",
        json={"command_id": key or cid(), "confirm": "release", "preview_id": p},
    )


def state(c):
    return c.get(API + "/control").json()


def book(c, label):
    ctx = c.get(API + "/context").json()
    target = next(b["id"] for b in ctx["books"] if b["label"] == label)
    return c.post(API + "/context/book", json={"book_id": target, "version": ctx["version"]})


def test_I01_T01_T09(client, env):
    for path in ("control", "health", "portfolio", "context"):
        assert client.get(API + "/" + path).status_code == 401
    assert client.get(API + "/context", headers={"host": "example.org"}).status_code == 403
    assert (
        client.post(
            API + "/session",
            headers={"origin": "https://evil.example", "X-AMI-CSRF": "login"},
            json={"password": env.password},
        ).status_code
        == 403
    )
    assert (
        client.post(
            API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": "incorrect"}
        ).status_code
        == 401
    )

    def login():
        r = client.post(
            API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": env.password}
        )
        assert r.status_code == 200
        assert all(
            x in r.headers["set-cookie"].lower()
            for x in ["secure", "httponly", "samesite=strict", "path=/"]
        )
        assert env.password not in r.text
        return client.cookies[COOKIE]

    old = login()
    assert old != login()
    assert client.get(API + "/context", headers={"cookie": COOKIE + "=" + old}).status_code == 401
    assert stop(client).status_code == 403
    client.headers["x-ami-csrf"] = "bad"
    assert stop(client).status_code == 403
    assert state(client)["generation"] == 0
    assert env.password not in (env.home / "server.log").read_text(errors="ignore")
    expected = {
        "/session",
        "/health",
        "/context",
        "/context/book",
        "/control",
        "/control/stop",
        "/control/release-preview",
        "/control/release",
        "/portfolio",
        "/account/sources",
        "/account/refresh",
        "/account/refresh/{id}",
        "/account/import-preview",
        "/account/import-confirm",
    }
    assert {r.path for r in client.app.routes if r.path} == {API + p for p in expected}
    with env.admin.open() as db:
        assert db.execute("SELECT id FROM job").fetchall() == [{"id": "verify-opening-v1"}]


@pytest.mark.parametrize("expired", [True, False])
def test_I01_T02(env, signed, expired):
    c = signed
    stop(c)
    p = preview(c)
    if expired:
        env.now += timedelta(hours=8)
    else:
        cookie = c.cookies[COOKIE]
        assert c.delete(API + "/session").status_code == 200
        c.cookies.set(COOKIE, cookie)
    assert release(c, p).status_code == 401
    assert c.get(API + "/portfolio").status_code == 401


def test_I01_T03_T04(env, signed):
    c = signed
    a = c.get(API + "/portfolio").json()
    examples = json.loads(Path("tests/contracts.json").read_text())
    assert {k: a[k] for k in examples["a"]} == examples["a"]
    assert len(a["lines"]) == 3
    with env.admin.open() as db:
        migrate(db, None, env.now)
        assert str(seed(db, "Paper A", "3000", OPENING)) == a["book_id"]
        with pytest.raises(Refused):
            seed(db, "Paper A", "3001", OPENING)
        seed(db, "Unknown", "3000", [(*OPENING[0][:3], None)], "missing-v1")
    stop(c)
    p = preview(c)
    assert book(c, "Paper B").status_code == 200
    assert release(c, p).status_code == 409
    assert c.get(API + "/portfolio").json()["equity"] == "500.00"
    for k in ("book_id", "snapshot_id"):
        assert c.get(API + "/portfolio", params={k: a[k]}).status_code == 409
    book(c, "Unknown")
    u = c.get(API + "/portfolio").json()
    assert u["lines"][0]["value"] is None
    missing = json.loads(Path("tests/contracts-v1.json").read_text())["missing"]
    assert u == {**missing, "book_id": u["book_id"], "snapshot_id": u["snapshot_id"]}
    assert {k: u[k] for k in examples["missing"]} == examples["missing"]
    book(c, "Paper A")
    assert c.get(API + "/portfolio").json()["snapshot_id"] == a["snapshot_id"]


@pytest.mark.parametrize("signed", ["2026-11-01T06:30:00Z"], indirect=True)
def test_I01_T05_T07_worker(env, signed):
    env.now = datetime.fromisoformat("2026-11-01T06:30:00Z")
    start = env.now
    tick(env.worker, start, lambda: env.now)
    env.now += timedelta(hours=1)
    assert signed.get(API + "/health").json()["worker"] == "Delayed"
    book(signed, "Paper B")
    assert stop(signed).status_code == 200
    tick(env.worker, env.now, lambda: env.now)
    pulse = signed.get(API + "/health").json()["pulse"]
    zone = ZoneInfo("America/Chicago")
    assert [
        datetime.fromisoformat(pulse[k]).astimezone(zone).strftime("%H:%M %Z")
        for k in ("gap_start", "gap_end")
    ] == ["01:30 CDT", "01:30 CST"]
    book(signed, "Paper A")
    assert state(signed)["stopped"]
    with env.admin.open() as db:
        assert db.execute("SELECT attempts FROM job").fetchone()["attempts"] == 1


def test_I01_T06_trace(signed):
    c = signed
    s1 = cid()
    stop(c, s1)
    assert stop(c, s1).json()["receipt"]["generation"] == 1
    p = preview(c)
    assert stop(c).json()["current"]["generation"] == 2
    assert release(c, p).status_code == 409
    p = preview(c)
    key = cid()
    assert release(c, p, key).status_code == 200
    assert release(c, p, key).status_code == 200
    assert release(c, p).status_code == 409
    r = stop(c, s1).json()
    assert (
        r["receipt"]["generation"] == 1
        and r["current"]["generation"] == 3
        and not r["current"]["stopped"]
    )
    assert release(c, p, s1).status_code == 409


def test_I01_T06_reverse_and_race(signed, env):
    c = signed
    stop(c)
    p = preview(c)
    with ThreadPoolExecutor(2) as pool:
        codes = list(pool.map(lambda _: release(c, p).status_code, range(2)))
    assert sorted(codes) == [200, 409]
    stop(c)
    assert state(c)["generation"] == 3 and state(c)["stopped"]
    p = preview(c)
    env.now += timedelta(minutes=3)
    assert release(c, p).status_code == 409
    env.now += timedelta(minutes=8)
    assert c.post(API + "/control/release-preview").status_code == 403


def test_I01_T07_rollback(env, signed):
    with env.admin.open() as db:
        db.execute("ALTER TABLE audit ADD CONSTRAINT fail_stop CHECK (event!='stop')")
    key = cid()
    assert stop(signed, key).status_code == 503
    assert state(signed)["generation"] == 0
    with env.admin.open() as db:
        assert not db.execute("SELECT 1 FROM receipt").fetchone()
        db.execute("ALTER TABLE audit DROP CONSTRAINT fail_stop")
    with replace(env.admin, name="postgres").open(True) as db:
        db.execute("ALTER DATABASE " + env.admin.name + " ALLOW_CONNECTIONS false")
    try:
        assert stop(signed, key).status_code == 503
    finally:
        with replace(env.admin, name="postgres").open(True) as db:
            db.execute("ALTER DATABASE " + env.admin.name + " ALLOW_CONNECTIONS true")
    assert state(signed)["generation"] == 0
    assert stop(signed, key).json()["current"]["generation"] == 1


@pytest.mark.parametrize("fallback", [False, True])
def test_R2_06_worker_secret(cold_folder, monkeypatch, fallback):
    import secrets

    from conftest import ORIGIN, START
    from fastapi.testclient import TestClient

    from ami.bootstrap import main
    from ami.bootstrap.cluster import running
    from ami.bootstrap.tls import issue

    pw = secrets.token_urlsafe()
    main.initialize(cold_folder)
    issue(cold_folder)
    with running(cold_folder) as admin:
        main.install(cold_folder, admin, pw, START)
        if fallback:
            with admin.open() as db:
                db.execute("DELETE FROM audit WHERE event='bootstrap'")
    (cold_folder / "ami_worker.dpapi").write_bytes(b"unavailable")
    monkeypatch.setattr(main, "HOME", cold_folder)
    called = []

    def listener(server):
        with TestClient(server.config.app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as c:
            r = c.post(API + "/session", headers={"x-ami-csrf": "login"}, json={"password": pw})
            assert r.status_code == 200
            c.headers["X-AMI-CSRF"] = r.json()["csrf"]
            assert stop(c).status_code == (503 if fallback else 200)
            called.append(True)

    monkeypatch.setattr(main.uvicorn.Server, "run", listener)
    main.serve(web_only=not fallback)
    assert called == [True]
    assert not (cold_folder / "shutdown.pending").exists()


def test_R2_04_revision_two_upgrade(cold_folder):
    check_upgrade(cold_folder, 2)


def test_R3_revision_three_upgrade(cold_folder):
    check_upgrade(cold_folder, 3)


def retained(db):
    return [
        db.execute("SELECT * FROM " + table + " ORDER BY 1,2").fetchall()
        if table != "book"
        else db.execute(
            "SELECT * FROM book WHERE label!='Synthetic observation' ORDER BY 1,2"
        ).fetchall()
        for table in (
            "owner_account",
            "control",
            "receipt",
            "audit",
            "job",
            "snapshot",
            "holding",
            "book",
        )
    ]


def check_upgrade(cold_folder, version):
    import secrets
    from hashlib import sha256

    from conftest import ORIGIN, START
    from fastapi.testclient import TestClient

    from ami.bootstrap import main
    from ami.bootstrap.cluster import connection, initialize, running
    from ami.bootstrap.migrate import bootstrap
    from ami.bootstrap.secrets_store import resolve

    home = cold_folder / f"v{version}"
    home.mkdir()
    initialize(home)
    pw = secrets.token_urlsafe()
    with running(home) as admin, admin.open() as db:
        for role in ("ami_api", "ami_worker"):
            db.execute(
                sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                    sql.Identifier(role), sql.Literal(resolve(home, role))
                )
            )
        bootstrap(db, pw, START)
        db.execute((ROOT / "backend/migrations/002_remediation.sql").read_text(encoding="utf-8"))
        if version >= 3:
            db.execute(
                (ROOT / "backend/migrations/003_consistency.sql").read_text(encoding="utf-8")
            )
        if version >= 4:
            db.execute((ROOT / "backend/migrations/004_history.sql").read_text(encoding="utf-8"))
        if version >= 5:
            db.execute((ROOT / "backend/migrations/005_bootstrap_order.sql").read_text())
        if version >= 6:
            db.execute((ROOT / "backend/migrations/006_observation.sql").read_text())
        deployment = db.execute("SELECT deployment FROM control").fetchone()["deployment"]
        db.execute(
            "INSERT INTO owner_session(token,csrf,authenticated,expires,book_id,last_seen) SELECT 'old','old',%s,%s,id,%s FROM book WHERE label='Paper A'",
            (START, START + timedelta(hours=8), START),
        )
        db.execute("""INSERT INTO audit(at_time,event,reference,session_id,book_id,context_version,authenticated)
                      SELECT authenticated,'sign-in',book_id,session_id,book_id,version,authenticated FROM owner_session""")
        db.execute("UPDATE control SET generation=1, stopped=true")
        db.execute("INSERT INTO receipt VALUES(%s,'stop',NULL,%s,1)", (uuid4(), deployment))
        db.execute("""INSERT INTO audit(at_time,event,reference,session_id,book_id,context_version,authenticated)
                      SELECT authenticated,'stop',receipt.id,session_id,book_id,version,authenticated FROM owner_session,receipt""")
        db.execute(
            "INSERT INTO preview SELECT gen_random_uuid(),token,%s,1,book_id,version,%s,%s FROM owner_session",
            (deployment, START + timedelta(minutes=2), START),
        )
        db.execute(
            "INSERT INTO pulse(singleton,started,last_seen,last_success) VALUES(true,%s,%s,%s)",
            (START, START, START),
        )
        db.execute("UPDATE job SET completed=%s,attempts=1", (START,))
        db.execute(
            "INSERT INTO worker_boundary(started,observed,gap) VALUES(%s,%s,false)", (START, START)
        )
        db.execute(
            "INSERT INTO audit(at_time,event,reference,actor) VALUES (%s,'verified',%s,'worker')",
            (START, deployment),
        )

        if version >= 3:
            db.execute("UPDATE pulse SET boundary_count=1")
            # A failed migration must roll back both the replacement view and revocation.
            with pytest.raises(RuntimeError, match="Unverified"), db.transaction():
                db.execute("DELETE FROM audit WHERE event='stop'")
                migrate(db, None, START)
            assert (
                db.execute("SELECT version FROM schema_revision").fetchone()["version"] == version
            )
            assert db.execute("SELECT * FROM owner_session").fetchone()
            assert db.execute("SELECT * FROM preview").fetchone()
            assert (
                db.execute("SELECT generation FROM control_history").fetchone()["generation"] == 1
            )
        if version == 6:
            with (
                pytest.raises(psycopg.errors.RaiseException, match="Unverified 006 spot"),
                db.transaction(),
            ):
                db.execute(
                    """INSERT INTO refresh(id,book_id,base,scenario,started,state)
                    SELECT gen_random_uuid(), book_id,0,'interrupt',%s,'paused' FROM observation""",
                    (START,),
                )
                migrate(db, None, START)
            assert db.execute("SELECT version FROM schema_revision").fetchone()["version"] == 6
            assert db.execute("SELECT * FROM owner_session").fetchone()
            db.commit()
            with TestClient(
                main.app_for(connection(home, admin.port, "ami_api"), 8443, lambda: START),
                base_url=ORIGIN,
                headers={"Origin": ORIGIN},
            ) as c:
                login = c.post(
                    API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": pw}
                )
                c.headers["X-AMI-CSRF"] = login.json()["csrf"]
                ctx = observed(c)
                preview = c.post(API + "/account/import-preview", json=example(ctx)).json()
                cmd = {
                    **ctx,
                    "preview_id": preview["preview_id"],
                    "command_id": cid(),
                    "confirm": "import",
                }
                assert c.post(API + "/account/import-confirm", json=cmd).status_code == 200
        evidence = retained(db)
        boundaries = db.execute("SELECT * FROM worker_boundary").fetchall()
        original_pulse = db.execute("SELECT * FROM pulse").fetchone()

    def contents():
        return {
            p.relative_to(home): sha256(p.read_bytes()).digest()
            for p in home.rglob("*")
            if p.is_file()
        }

    before = contents()
    upgraded = main.stage_upgrade(home)
    assert before == contents()
    assert resolve(upgraded, "ami_worker") != resolve(home, "ami_worker")
    report = main.drill(upgraded)
    assert report["deployment"] == deployment and report["stopped"] and report["generation"] == 1
    assert report["observation_revision"] == int(version == 6)
    with running(upgraded) as admin:
        with admin.open() as db:
            assert db.execute("SELECT version FROM schema_revision").fetchone()["version"] == 7
            assert retained(db) == evidence
            assert db.execute("SELECT * FROM worker_boundary").fetchall() == boundaries
            assert db.execute("SELECT * FROM pulse").fetchone() == {
                **original_pulse,
                "boundary_count": 1,
            }
            check_grants(
                connection(upgraded, admin.port, "ami_api"),
                connection(upgraded, admin.port, "ami_worker"),
            )
            assert not db.execute("SELECT * FROM owner_session").fetchone()
            assert not db.execute("SELECT * FROM preview").fetchone()
        now = START + timedelta(minutes=4)
        tick(connection(upgraded, admin.port, "ami_worker"), now, lambda: now)
        with TestClient(
            main.app_for(connection(upgraded, admin.port, "ami_api"), 8443, lambda: now),
            base_url=ORIGIN,
            headers={"Origin": ORIGIN},
        ) as c:
            reply = c.post(API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": pw})
            assert reply.status_code == 200
            c.headers["X-AMI-CSRF"] = reply.json()["csrf"]
            assert stop(c).json()["current"]["generation"] == 2
            if version == 6:
                assert account(c, observed(c))["statements"] == [preview["statement"]]
            if version == 5:
                earlier = json.loads(Path("tests/contracts-v1.json").read_text())["calls"]
                for label in ("Paper A", "Paper B"):
                    # The saved caller reads the initial selection before its first switch.
                    if label == "Paper B":
                        assert book(c, label).status_code == 200
                    result = c.get(API + "/portfolio").json()
                    expected = next(
                        call["expected"]
                        for call in earlier
                        if call["path"] == "/api/v1/portfolio"
                        and call["expected"]["book_id"] == "$" + label[-1].lower()
                    )
                    with admin.open() as db:
                        ids = db.execute(
                            "SELECT book_id,snapshot_id FROM opening_identity WHERE label=%s",
                            (label,),
                        ).fetchone()
                    assert result == {
                        **expected,
                        "book_id": str(ids["book_id"]),
                        "snapshot_id": str(ids["snapshot_id"]),
                    }
        with admin.open() as db:
            db.execute("DELETE FROM owner_account")
    with pytest.raises(RuntimeError, match="Owner"):
        main.drill(upgraded)
    assert before == contents()


def wait_for_lock(env, fragment, role="ami_api", count=1):
    """Observe an independent backend actually waiting. No timing assumptions about ordering."""
    from time import monotonic

    with env.admin.open(True) as observer:
        deadline = monotonic() + 4
        while monotonic() < deadline:
            if (
                observer.execute(
                    """SELECT count(*) AS n FROM pg_stat_activity WHERE datname=current_database()
                AND usename=%s AND wait_event_type='Lock' AND position(%s in query)>0""",
                    (role, fragment),
                ).fetchone()["n"]
                >= count
            ):
                return
    pytest.fail("No blocked API statement matching " + fragment)


def test_R2_01_login_deadline(env, client):
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            db.execute("LOCK TABLE audit IN SHARE MODE")
            request = pool.submit(
                client.post,
                API + "/session",
                headers={"x-ami-csrf": "login"},
                json={"password": env.password},
            )
            wait_for_lock(env, "INSERT INTO audit")
            env.now += timedelta(hours=8)
        assert request.result().status_code == 401
    assert COOKIE not in client.cookies
    with env.admin.open() as db:
        assert not db.execute("SELECT 1 FROM owner_session").fetchone()
        assert not db.execute("SELECT 1 FROM audit WHERE event='sign-in'").fetchone()


@pytest.mark.parametrize("winner", ["logout", "selection"])
def test_R2_02_stale_selection(env, signed, winner):
    a, b = signed.get(API + "/context").json()["books"]
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            db.execute("SELECT id FROM book WHERE id=%s FOR UPDATE", (b["id"],))
            pending = pool.submit(
                signed.post, API + "/context/book", json={"book_id": b["id"], "version": 1}
            )
            wait_for_lock(env, "hold_book_key")
            if winner == "logout":
                result = signed.delete(API + "/session")
            else:
                result = signed.post(API + "/context/book", json={"book_id": a["id"], "version": 1})
            assert result.status_code == 200 and not pending.done()
        assert pending.result().status_code == (401 if winner == "logout" else 409)
    with env.admin.open() as db:
        assert not db.execute(
            "SELECT 1 FROM audit WHERE event='select' AND book_id=%s", (b["id"],)
        ).fetchone()


def test_R2_04_first_heartbeat_race(env):
    from time import monotonic

    from ami.bootstrap.recovery import verify
    from ami.bootstrap.runtime import actions

    with ThreadPoolExecutor(1) as pool:
        with env.worker.open() as first, env.admin.open(True) as observer:
            w = actions(first, lambda: env.now)
            w.records.tick(env.now, w.books.verify_opening)
            later = env.now + timedelta(seconds=1)
            second = pool.submit(tick, env.worker, later, lambda: later)
            deadline = monotonic() + 4
            while not observer.execute("""SELECT 1 FROM pg_stat_activity WHERE datname=current_database()
                    AND usename='ami_worker' AND wait_event_type='Lock'""").fetchone():
                assert monotonic() < deadline
        second.result()
    with env.admin.open() as db:
        assert verify(db)["generation"] == 0
        assert db.execute("SELECT attempts FROM job").fetchone()["attempts"] == 1
        assert db.execute("SELECT previous_seen FROM worker_boundary ORDER BY id").fetchall() == [
            {"previous_seen": None},
            {"previous_seen": env.now},
        ]


@pytest.mark.parametrize("barrier", ["control", "preview", "audit", "read"])
def test_R2_01_expiry_while_waiting(env, signed, barrier):
    assert stop(signed).status_code == 200
    p, key = preview(signed), cid()
    reading = barrier == "read"
    expiry = env.now + timedelta(seconds=28800 if reading else 120)
    env.now = expiry - timedelta(seconds=1)
    locks = {
        "control": ("SELECT * FROM control FOR UPDATE", "FROM control FOR UPDATE"),
        "preview": ("SELECT * FROM preview FOR UPDATE", "preview"),
        "audit": ("LOCK TABLE audit IN SHARE MODE", "INSERT INTO audit"),
        "read": ("LOCK TABLE holding IN ACCESS EXCLUSIVE MODE", "FROM holding"),
    }
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            statement, fragment = locks[barrier]
            db.execute(statement)
            request = (
                pool.submit(signed.get, API + "/portfolio")
                if reading
                else pool.submit(release, signed, p, key)
            )
            wait_for_lock(env, fragment)
            env.now = expiry
        denied = request.result()
    env.now -= timedelta(milliseconds=500)
    retry = signed.get(API + "/portfolio") if reading else release(signed, p, key)
    assert (denied.status_code, retry.status_code) == ((401, 401) if reading else (409, 403))
    with env.admin.open() as db:
        assert db.execute("SELECT generation,stopped FROM control").fetchone() == {
            "generation": 1,
            "stopped": True,
        }
        assert not db.execute("SELECT 1 FROM audit WHERE event='release'").fetchone()
        assert not db.execute("SELECT 1 FROM receipt WHERE operation='release'").fetchone()
        if reading:
            assert not db.execute("SELECT 1 FROM owner_session").fetchone()
    if not reading:
        assert stop(signed).status_code == 200
        assert signed.post(API + "/control/release-preview").status_code == 403
        login = signed.post(
            API + "/session", headers={"x-ami-csrf": "login"}, json={"password": env.password}
        )
        signed.headers["X-AMI-CSRF"] = login.json()["csrf"]
        assert release(signed, preview(signed)).status_code == 200


def test_R2_01_reversal_inside_command(env, signed):
    assert stop(signed).status_code == 200
    p = preview(signed)
    env.now += timedelta(seconds=30)
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            db.execute("SELECT * FROM control FOR UPDATE")
            future = pool.submit(release, signed, p)
            wait_for_lock(env, "FROM control FOR UPDATE")
            env.now -= timedelta(seconds=1)
        assert future.result().status_code == 403
    env.now += timedelta(seconds=2)
    assert release(signed, p).status_code == 403
    assert stop(signed).status_code == 200


@pytest.mark.parametrize("barrier", ["catalog", "foreign_key"])
def test_R2_02_blocked_switch(env, signed, barrier, monkeypatch):
    from threading import Event

    from ami.modules.portfolio.infrastructure import Repository

    target = signed.get(API + "/context").json()["books"][1]["id"]
    entered, resume = Event(), Event()
    original = Repository.list

    def hold(repo):
        entered.set()
        assert resume.wait(8)
        return original(repo)

    if barrier == "catalog":
        monkeypatch.setattr(Repository, "list", hold)
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            if barrier == "foreign_key":
                db.execute("SELECT id FROM book WHERE id=%s FOR UPDATE", (target,))
            change = pool.submit(
                signed.post, API + "/context/book", json={"book_id": target, "version": 1}
            )
            try:
                if barrier == "catalog":
                    assert entered.wait(4)
                else:
                    wait_for_lock(env, "")
                res = stop(signed)
                assert res.status_code == 200 and not change.done()
                assert db.execute("SELECT generation,stopped FROM control").fetchone() == {
                    "generation": 1,
                    "stopped": True,
                }
            finally:
                resume.set()
        assert change.result().status_code == 200
    assert state(signed)["stopped"]


@pytest.mark.parametrize("first", ["logout", "stop"])
def test_R2_02_logout_order(env, signed, first):
    # Hold the audit append of the winner while the second caller waits on the credential.
    cookie = signed.cookies[COOKIE]

    def submit(action):
        headers = {"cookie": COOKIE + "=" + cookie}
        if action == "logout":
            return signed.delete(API + "/session", headers=headers)
        return signed.post(API + "/control/stop", headers=headers, json={"command_id": cid()})

    with ThreadPoolExecutor(2) as pool:
        with env.admin.open() as db:
            db.execute("LOCK TABLE audit IN SHARE MODE")
            winner = pool.submit(submit, first)
            wait_for_lock(env, "INSERT INTO audit")
            second = pool.submit(submit, "logout" if first == "stop" else "stop")
            wait_for_lock(env, "owner_session")
        assert winner.result().status_code == 200
        assert second.result().status_code == (401 if first == "logout" else 200)
    with env.admin.open() as db:
        assert db.execute("SELECT generation FROM control").fetchone()["generation"] == int(
            first == "stop"
        )
        assert not db.execute("SELECT * FROM owner_session").fetchone()


@pytest.mark.parametrize("damage", ["superseded", "closed", "duplicate"])
def test_R2_03_history(env, signed, damage):
    from ami.bootstrap.recovery import verify

    if damage == "duplicate":
        for _ in range(2):
            assert stop(signed).status_code == 200
            p, key = preview(signed), cid()
            assert release(signed, p, key).status_code == 200
            assert release(signed, p, key).status_code == 200
    assert book(signed, "Paper B").status_code == 200
    assert book(signed, "Paper A").status_code == 200
    assert stop(signed).status_code == 200
    p = preview(signed)
    with env.admin.open() as db:
        if damage == "superseded":
            db.execute("UPDATE audit SET context_version=1 WHERE event='stop'")
        elif damage == "closed":
            db.execute(
                "UPDATE audit SET event='sign-out' WHERE event='select' AND context_version=2"
            )
        else:
            # Simulate damaged storage even when the live uniqueness barrier is present.
            db.execute("DROP INDEX IF EXISTS one_consumption")
            db.execute(
                "UPDATE receipt SET preview_id=(SELECT preview_id FROM receipt WHERE generation=2) WHERE generation=4"
            )
    assert signed.get(API + "/control").status_code == 503
    assert release(signed, p).status_code == 503
    assert signed.post(API + "/control/release-preview").status_code == 503
    with pytest.raises(Refused):
        tick(env.worker, env.now)
    with env.admin.open() as db:
        with pytest.raises(RuntimeError):
            verify(db)
        assert db.execute("SELECT attempts FROM job").fetchone()["attempts"] == 0


def test_R2_03_unique_preview(env, signed):
    assert stop(signed).status_code == 200
    p = preview(signed)
    key = cid()
    assert release(signed, p, key).status_code == 200
    assert release(signed, p, key).status_code == 200
    with pytest.raises(psycopg.errors.UniqueViolation), env.admin.open() as db:
        db.execute(
            "INSERT INTO receipt SELECT gen_random_uuid(),'release',preview_id,deployment,4 FROM receipt WHERE generation=2"
        )
    assert state(signed)["generation"] == 2


@pytest.mark.parametrize(
    "damage", ["owner", "verifier", "history", "gap", "restart", "missing_middle", "future"]
)
def test_R2_04_recovery(env, damage):
    from ami.bootstrap.recovery import verify

    for seconds in (0, 4, 25, 26):
        when = env.now + timedelta(seconds=seconds)
        tick(env.worker, when, lambda when=when: when)
    with env.admin.open() as db:
        assert verify(db)["generation"] == 0
        db.execute(
            {
                "owner": "DELETE FROM owner_account",
                "verifier": "UPDATE owner_account SET verifier='unusable'",
                "history": "DELETE FROM worker_boundary",
                "gap": "UPDATE pulse SET gap_end=gap_start-interval '1 second'",
                "restart": "UPDATE pulse SET started=started-interval '1 hour'",
                "missing_middle": "DELETE FROM worker_boundary WHERE id=2",
                "future": "UPDATE worker_boundary SET observed=observed+interval '1 day' WHERE id=1",
            }[damage]
        )
        with pytest.raises(RuntimeError):
            verify(db)


def test_I01_T08_restore(env, signed):
    stop(signed)
    tick(env.worker, env.now)
    copy = replace(env.admin, name="restore_" + uuid4().hex)
    with replace(env.admin, name="postgres").open(True) as db:
        db.execute(
            sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(
                sql.Identifier(copy.name), sql.Identifier(env.admin.name)
            )
        )
    with copy.open() as db, env.admin.open() as original:
        for table in ("book", "snapshot", "holding", "audit", "receipt", "control", "job"):
            query = sql.SQL("SELECT * FROM {} ORDER BY 1,2").format(sql.Identifier(table))
            assert db.execute(query).fetchall() == original.execute(query).fetchall()
        assert db.execute("SELECT stopped FROM control").fetchone()["stopped"]
    with env.admin.open() as db:
        db.execute("DELETE FROM control")
    with pytest.raises(RuntimeError), env.admin.open() as db:
        migrate(db, None, env.now)
    with pytest.raises(Refused):
        tick(env.worker, env.now)
    r = signed.get(API + "/control")
    assert (
        r.status_code == 503
        and r.json() == json.loads(Path("tests/contracts.json").read_text())["unknown"]
    )


def test_ARCH3_grants(env):
    migration = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted((ROOT / "backend/migrations").glob("*.sql"))
    )
    owners = {}
    for section in migration.split("-- owner: ")[1:]:
        owner = section.splitlines()[0]
        for table in re.findall(r"CREATE TABLE (\w+)", section):
            assert table not in owners
            owners[table] = owner
    with env.admin.open() as db:
        assert set(owners) == {
            r["tablename"]
            for r in db.execute("SELECT tablename FROM pg_tables WHERE schemaname='public'")
        }
    for role, statement in (
        (env.worker, "SELECT * FROM owner_account"),
        (env.worker, "UPDATE control SET stopped=false"),
        (env.api, "DELETE FROM audit"),
        (env.api, "UPDATE snapshot SET cash=1"),
    ):
        with pytest.raises(psycopg.errors.InsufficientPrivilege), role.open() as db:
            db.execute(statement)


@pytest.fixture
def cold_folder():
    from ami.bootstrap.cluster import disposable

    with disposable() as folder:
        yield folder


def test_I01_T08_cold_copy(cold_folder, monkeypatch):
    import multiprocessing as mp
    import secrets
    import time

    from fastapi.testclient import TestClient

    from ami.bootstrap import main
    from ami.bootstrap.api import app_for
    from ami.bootstrap.cluster import connection, running
    from ami.bootstrap.recovery import drill
    from ami.bootstrap.runtime import worker
    from ami.shared import utcnow

    home = cold_folder / "isolated"
    secret = secrets.token_urlsafe()
    monkeypatch.setattr(main, "HOME", home)
    monkeypatch.setattr(main.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(main.getpass, "getpass", lambda _: secret)
    main.setup()
    with running(home) as admin:
        api = connection(home, admin.port, "ami_api")
        done = mp.Event()
        child = mp.Process(target=worker, args=(connection(home, admin.port, "ami_worker"), done))
        child.start()
        try:
            for _ in range(60):
                with admin.open() as db:
                    if db.execute("SELECT completed FROM job").fetchone()["completed"]:
                        break
                time.sleep(0.1)
            else:
                pytest.fail("No fixture verification")
        finally:
            done.set()
            child.join(8)
            if child.is_alive():
                child.terminate()
        assert child.exitcode == 0
        with TestClient(
            app_for(api, 8443, utcnow),
            base_url="https://127.0.0.1:8443",
            headers={"origin": "https://127.0.0.1:8443"},
        ) as c:
            result = c.post(
                API + "/session", headers={"x-ami-csrf": "login"}, json={"password": secret}
            )
            c.headers["x-ami-csrf"] = result.json()["csrf"]
            assert stop(c).status_code == 200
        with pytest.raises(RuntimeError):
            drill(home)
    report = drill(home)
    assert report["stopped"] and report["generation"] == 1 and report["audit_count"] == 4
    with running(home) as admin, admin.open() as db:
        assert db.execute("SELECT stopped FROM control").fetchone()["stopped"]


def test_I01_T05_failed_worker_retries_one_job(env, signed):
    with env.admin.open() as db:
        db.execute("UPDATE snapshot SET cash=1 WHERE source='opening-v1'")
    tick(env.worker, env.now, lambda: env.now)
    assert signed.get(API + "/health").json()["worker"] == "Failed"
    assert stop(signed).status_code == 200
    with env.admin.open() as db:
        db.execute("UPDATE snapshot SET cash=3000 WHERE source='opening-v1'")
    env.now += timedelta(seconds=31)
    assert signed.get(API + "/health").json()["worker"] == "Failed"
    tick(env.worker, env.now, lambda: env.now)
    assert signed.get(API + "/health").json()["worker"] == "Current"
    assert state(signed)["stopped"]


def test_I01_T06_two_sessions(env, signed):
    from fastapi.testclient import TestClient

    stop(signed)
    old = preview(signed)
    with TestClient(
        signed.app, base_url="https://127.0.0.1:8443", headers={"origin": "https://127.0.0.1:8443"}
    ) as other:
        reply = other.post(
            API + "/session", headers={"x-ami-csrf": "login"}, json={"password": env.password}
        )
        other.headers["x-ami-csrf"] = reply.json()["csrf"]
        assert release(other, old).status_code == 409
        with ThreadPoolExecutor(2) as pool:
            a = pool.submit(release, signed, old)
            b = pool.submit(stop, other)
            assert b.result().status_code == 200
            assert a.result().status_code in (200, 409)
        assert state(signed)["stopped"]


@pytest.mark.parametrize(
    "setting", ["PGHOSTADDR", "PGHOST", "PGPORT", "PGSERVICE", "PGSERVICEFILE"]
)
def test_H4_reject_inherited_routing(monkeypatch, setting):
    from ami.bootstrap.cluster import Connection

    monkeypatch.setenv(setting, "127.0.0.2")
    monkeypatch.setattr(
        psycopg, "connect", lambda **kw: pytest.fail("ambiguous target reached libpq")
    )
    with pytest.raises(RuntimeError, match="routing"):
        Connection(1234, "ami_api", "synthetic").open()


def test_M6_protection_and_runtime_role(cluster, monkeypatch):
    from ami.bootstrap import cluster as pg

    home, admin, _ = cluster
    assert not (home / "postgres").exists()
    assert b"ENCRYPTED PRIVATE KEY" in (home / "server.key").read_bytes()
    for user in ("postgres", "ami_api", "ami_worker"):
        role = pg.connection(home, admin.port, user)
        assert role.password.encode() not in (home / (user + ".dpapi")).read_bytes()
        with role.open() as db:
            assert db.info.hostaddr == "127.0.0.1"
            assert db.info.user == user
    with pytest.raises(ValueError):
        pg.connection(home, admin.port, "other")


def test_M3_uncertain_cluster_preserved(cold_folder, monkeypatch):
    import subprocess

    from ami.bootstrap import cluster as pg

    def fake(cmd, **kwargs):
        if cmd[-1] == "stop":
            assert int(cmd[cmd.index("-t") + 1]) >= 120
            raise subprocess.CalledProcessError(1, cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(pg.subprocess, "run", fake)
    monkeypatch.setattr(pg, "connection", lambda *args: None)
    with (
        pytest.raises(subprocess.CalledProcessError),
        pg.disposable(cold_folder) as home,
        pg.running(home),
    ):
        pass
    assert home.is_dir() and (home / "shutdown.pending").exists()
    (home / "shutdown.pending").unlink()
    with (
        pytest.raises(RuntimeError, match="Unconfirmed shutdown"),
        pg.disposable(cold_folder) as preserved,
    ):
        (preserved / "shutdown.pending").touch()
    (preserved / "shutdown.pending").unlink()


@pytest.mark.parametrize("interruption", ["stop", "switch", "logout"])
def test_H1_stalled_projection(signed, monkeypatch, interruption):
    from threading import Event

    from ami.modules.portfolio.infrastructure import Repository

    entered, resume = Event(), Event()
    read = Repository.read

    def stall(repo, book_id):
        entered.set()
        assert resume.wait(10)
        return read(repo, book_id)

    monkeypatch.setattr(Repository, "read", stall)
    with ThreadPoolExecutor(1) as pool:
        future = pool.submit(signed.get, API + "/portfolio")
        try:
            assert entered.wait(5)
            if interruption == "stop":
                reply = stop(signed)
            elif interruption == "switch":
                reply = book(signed, "Paper B")
            else:
                reply = signed.delete(API + "/session")
            assert reply.status_code == 200
        finally:
            resume.set()
        result = future.result()
        assert result.status_code == {"stop": 200, "switch": 409, "logout": 401}[interruption]
        if interruption == "stop":
            assert state(signed)["generation"] == 1
        else:
            assert "cash" not in result.text


def test_H2_clock_reversal(env, signed):
    assert stop(signed).status_code == 200
    p = preview(signed)
    env.now += timedelta(seconds=120)
    assert release(signed, p).status_code == 409
    env.now -= timedelta(seconds=119)
    assert release(signed, p).status_code in (401, 403, 409)
    assert stop(signed).status_code == 200
    env.now += timedelta(minutes=3)
    assert signed.post(API + "/control/release-preview").status_code == 403
    env.now += timedelta(hours=8)
    assert signed.get(API + "/context").status_code == 401
    env.now -= timedelta(hours=8)
    assert signed.get(API + "/context").status_code == 401


def test_H2_before_login(env, signed):
    stop(signed)
    p = preview(signed)
    env.now -= timedelta(days=1)
    assert release(signed, p).status_code == 401
    env.now += timedelta(days=1)
    assert signed.get(API + "/context").status_code == 401


@pytest.mark.parametrize(
    "damage",
    [
        "UPDATE control SET stopped=false",
        "DELETE FROM receipt",
        "DELETE FROM audit WHERE event='stop'",
        "DELETE FROM audit WHERE event='sign-in'",
        "UPDATE audit SET context_version=99 WHERE event='stop'",
        "DELETE FROM audit WHERE event='bootstrap'",
        "UPDATE schema_revision SET version=99",
    ],
)
def test_H3_contradiction(env, signed, damage):
    assert stop(signed).status_code == 200
    p = preview(signed)
    with env.admin.open() as db:
        db.execute(damage)
    assert signed.get(API + "/control").status_code == 503
    assert release(signed, p).status_code == 503
    with pytest.raises(Refused):
        tick(env.worker, env.now)
    with env.admin.open() as db:
        assert db.execute("SELECT attempts FROM job").fetchone()["attempts"] == 0


def test_M7_evidence(env, signed):
    with pytest.raises(psycopg.errors.InsufficientPrivilege), env.worker.open() as db:
        db.execute("INSERT INTO audit(at_time,event,reference) VALUES(now(),'stop',%s)", (uuid4(),))
    stop(signed)
    p = preview(signed)
    with env.admin.open() as db:
        db.execute("ALTER TABLE audit ADD CONSTRAINT deny_release CHECK(event!='release')")
    assert release(signed, p).status_code == 503
    assert state(signed)["stopped"]
    with env.admin.open() as db:
        db.execute("ALTER TABLE audit DROP CONSTRAINT deny_release")
    assert release(signed, p).status_code == 200
    assert signed.delete(API + "/session").status_code == 200
    with env.admin.open() as db:
        row = db.execute("SELECT * FROM audit WHERE event='release'").fetchone()
        assert row["session_id"] and row["book_id"] and row["context_version"] == 1
        assert row["authenticated"] <= row["issued"] <= row["at_time"] < row["expires"]
        assert (
            str(
                db.execute(
                    "SELECT preview_id FROM receipt WHERE id=%s", (row["reference"],)
                ).fetchone()["preview_id"]
            )
            == p
        )


def test_H3_parallel_identical(env, signed):
    command = cid()
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda _: stop(signed, command).json(), range(2)))
    assert [r["receipt"]["generation"] for r in results] == [1, 1]
    with env.admin.open() as db:
        assert db.execute("SELECT count(*) n FROM audit WHERE event='stop'").fetchone()["n"] == 1


def test_M1_exact_source_and_database(env):
    from decimal import Decimal

    with env.admin.open() as db:
        for cash in ("3000.004", "-0.001", "NaN", "Infinity", "-Infinity", "1000000000000"):
            with pytest.raises(Refused):
                seed(db, "Paper A", cash, OPENING)
        for units, mark in [
            ("10", "300.0001"),
            ("10.000000001", "300"),
            ("10", "NaN"),
            ("Infinity", "0"),
        ]:
            with pytest.raises(Refused):
                seed(db, "Paper A", "3000", [(*OPENING[0][:2], units, mark), *OPENING[1:]])
        for sql_text in [
            "UPDATE snapshot SET cash='NaN'",
            "UPDATE snapshot SET debt='Infinity'",
            "UPDATE holding SET units=1.000000001",
            "UPDATE holding SET mark=3.001",
            "UPDATE snapshot SET committed=-1",
        ]:
            with pytest.raises(psycopg.errors.CheckViolation), db.transaction():
                db.execute(sql_text)
        assert db.execute("SELECT cash FROM snapshot WHERE source='opening-v1'").fetchone()[
            "cash"
        ] == Decimal(3000)
        seed(db, "Paper A", "3000.00", OPENING)
        seed(db, "fraction", "0.00", [(*OPENING[0][:2], "0.00000001", "0.00")], "fraction-v1")


def test_M2_exact_worker_and_recovery(env, signed):
    from ami.bootstrap.recovery import verify

    for damage in [
        "UPDATE snapshot SET debt=debt+100,cash=cash+100 WHERE source='opening-v1'",
        "UPDATE holding SET mark=round(mark/2,2),units=units*2",
        "UPDATE snapshot SET committed=1 WHERE source='opening-v1'",
        "UPDATE snapshot SET as_of=as_of+interval '1 day'",
        "UPDATE snapshot SET source='replaced'",
        "UPDATE snapshot SET id=gen_random_uuid() WHERE source='cash-v1'",
        "DELETE FROM audit WHERE event='bootstrap'",
        "DELETE FROM job",
        "UPDATE job SET completed=now()",
    ]:
        with env.admin.open() as db, db.transaction(force_rollback=True):
            db.execute(damage)
            with pytest.raises((RuntimeError, Refused)):
                verify(db)
    with env.admin.open() as db:
        db.execute("UPDATE snapshot SET debt=debt+100,cash=cash+100 WHERE source='opening-v1'")
    tick(env.worker, env.now, lambda: env.now)
    assert signed.get(API + "/health").json()["worker"] == "Failed"
    assert stop(signed).status_code == 200


def test_L2_worker_boundaries(env, signed):
    started = env.now
    for seconds in (0, 4, 22, 50):
        env.now = started + timedelta(seconds=seconds)
        tick(env.worker, env.now, lambda: env.now)
    with env.admin.open() as db:
        rows = db.execute("SELECT * FROM worker_boundary ORDER BY observed").fetchall()
        assert [int((r["observed"] - started).total_seconds()) for r in rows] == [0, 4, 22, 50]
        assert [r["gap"] for r in rows] == [False, False, True, True]
    assert signed.get(API + "/health").json()["worker"] == "Current"


def test_L3_first_install_retry(cold_folder, monkeypatch):
    import secrets

    from ami.bootstrap import main

    home = cold_folder / "fixture-v1"
    monkeypatch.setattr(main, "HOME", home)
    monkeypatch.setattr(main.sys.stdin, "isatty", lambda: True)
    password = secrets.token_urlsafe()
    monkeypatch.setattr(main.getpass, "getpass", lambda _: password)
    with monkeypatch.context() as m:

        def interrupt(path):
            (path / "evidence").write_text("interrupted")
            raise RuntimeError("test interruption")

        m.setattr(main, "initialize", interrupt)
        with pytest.raises(RuntimeError):
            main.setup()
    assert not home.exists()
    failed = next(cold_folder.glob("install-*/evidence"))
    main.setup()
    assert failed.read_text() == "interrupted"
    assert main.drill(home)["generation"] == 0
    with pytest.raises(FileExistsError):
        main.setup()


def test_M9_reject_unknown_body(signed):
    assert stop(signed).status_code == 200
    assert signed.post(API + "/control/release-preview", json={"extra": True}).status_code == 422
    assert signed.request("DELETE", API + "/session", json={"extra": True}).status_code == 422
    assert state(signed)["stopped"]


def test_ARCH3_legacy_upgrade(cold_folder):
    import secrets

    from ami.bootstrap import main
    from ami.bootstrap.cluster import initialize, running
    from ami.bootstrap.migrate import bootstrap
    from ami.bootstrap.secrets_store import resolve

    home = cold_folder / "fixture-v1"
    home.mkdir()
    initialize(home)
    (home / "postgres").write_text(resolve(home, "postgres"), encoding="ascii")
    with running(home) as admin, admin.open() as db:
        db.execute("CREATE ROLE ami_api LOGIN")
        db.execute("CREATE ROLE ami_worker LOGIN")
        now = datetime.fromisoformat("2026-12-22T15:00:00Z")
        pw = secrets.token_urlsafe()
        bootstrap(db, pw, now)
        command = uuid4()
        db.execute("UPDATE control SET generation=1,stopped=true")
        db.execute(
            "INSERT INTO receipt SELECT %s,'stop',NULL,deployment,1 FROM control", (command,)
        )
        db.execute(
            "INSERT INTO audit(at_time,event,reference) VALUES(%s,'stop',%s)", (now, command)
        )
        db.execute(
            "INSERT INTO pulse(singleton,started,last_seen,last_success) VALUES(true,%s,%s,%s)",
            (now, now, now),
        )
        db.execute("UPDATE job SET completed=%s,attempts=1", (now,))
        db.execute(
            "INSERT INTO audit(at_time,event,reference,actor) SELECT %s,'verified',deployment,'worker' FROM control",
            (now,),
        )
        evidence = retained(db)
        original = db.execute("SELECT * FROM snapshot ORDER BY id").fetchall()
    (home / "postgres.dpapi").unlink()
    staged = main.stage_upgrade(home)
    assert (home / "postgres").exists() and not (staged / "postgres").exists()
    assert main.drill(staged)["stopped"]
    assert resolve(staged, "postgres") != (home / "postgres").read_text()
    from ami.bootstrap.cluster import connection

    with running(staged, "ami_api") as runtime:
        for name in ("ami_api", "ami_worker"):
            with connection(staged, runtime.port, name).open() as db:
                assert db.execute("SELECT stopped FROM control").fetchone()["stopped"]
    with running(staged) as admin, admin.open() as db:
        assert db.execute("SELECT version FROM schema_revision").fetchone()["version"] == 7
        check_grants(
            connection(staged, admin.port, "ami_api"), connection(staged, admin.port, "ami_worker")
        )
        # Revision 1 had fewer audit columns. Compare the original fields.
        for old, rows in zip(evidence, retained(db), strict=True):
            assert len(old) == len(rows)
            assert all(a.items() <= b.items() for a, b in zip(old, rows, strict=True))
        assert db.execute("SELECT * FROM snapshot ORDER BY id").fetchall() == original
        assert db.execute("SELECT generation FROM control").fetchone()["generation"] == 1
        assert (
            db.execute("SELECT reference FROM audit WHERE event='stop'").fetchone()["reference"]
            == command
        )

    with running(staged, "ami_api") as runtime:
        from ami.bootstrap.runtime import sign_in

        assert sign_in(runtime, lambda: now, pw, "")[1]["version"] == 1
        tick(
            connection(staged, runtime.port, "ami_worker"), now, lambda: now + timedelta(seconds=1)
        )
    assert main.drill(staged)["stopped"]


def test_M9_ARCH4_v1(client, env):
    """Only substitute runtime identities. Compare every field of each earlier caller's result."""
    from uuid import UUID

    spec = json.loads(Path("tests/contracts-v1.json").read_text())
    with env.admin.open() as db:
        bindings = {
            "$deployment": str(
                db.execute("SELECT deployment FROM schema_revision").fetchone()["deployment"]
            )
        }
        for row in db.execute("SELECT * FROM opening_identity"):
            key = row["label"][-1].lower()
            bindings["$" + key] = str(row["book_id"])
            bindings["$s" + key] = str(row["snapshot_id"])

    def expand(value):
        text = json.dumps(value)
        for key, actual in bindings.items():
            text = text.replace(key, actual)
        return json.loads(text)

    client.headers["X-AMI-CSRF"] = "login"
    for call in spec["calls"]:
        if call.get("tick"):
            tick(env.worker, env.now, lambda: env.now)
        body = expand(call.get("body"))
        if body == {"password": "$synthetic"}:
            body = {"password": env.password}
        reply = client.request(call["method"], expand(call["path"]), json=body)
        assert reply.status_code == call["status"], call["path"]
        data = reply.json()
        if call["path"].endswith("/session") and call["method"] == "POST":
            assert len(data["csrf"]) >= 32
            bindings["$csrf"] = client.headers["X-AMI-CSRF"] = data["csrf"]
        if "preview_id" in data:
            bindings["$preview"] = str(UUID(data["preview_id"]))
        assert data == expand(call["expected"]), call["path"]


def test_M8_ARCH3_effective_privileges(env):
    check_grants(env.api, env.worker)
    with pytest.raises(psycopg.errors.ForeignKeyViolation), env.admin.open() as db:
        db.execute(
            "UPDATE holding SET snapshot_id=(SELECT id FROM snapshot WHERE source='cash-v1')"
        )


def check_grants(api, worker):
    read = "book snapshot holding control schema_revision pulse job control_history instrument observation observed_revision refresh "
    grants = {
        "ami_api": {
            "SELECT": read
            + "owner_account receipt owner_session preview statement_preview account_receipt",
            "INSERT": "receipt audit owner_session preview refresh account_receipt statement_preview observed_revision",
            "DELETE": "owner_session preview",
        },
        "ami_worker": {
            "SELECT": read + "opening_identity staged_page read_budget observation_input",
            "UPDATE": "pulse job refresh read_budget",
            "INSERT": "pulse worker_boundary staged_page read_budget observed_revision observation_input",
        },
    }
    columns = {
        ("ami_api", "UPDATE", "observation"): "revision",
        ("ami_worker", "UPDATE", "observation"): "revision",
        ("ami_api", "UPDATE", "refresh"): "state reason",
        ("ami_api", "UPDATE", "control"): "generation stopped",
        ("ami_api", "UPDATE", "owner_session"): "book_id version last_seen release_blocked",
        ("ami_worker", "INSERT", "audit"): "at_time event reference actor",
    }
    for role in (api, worker):
        with role.open() as db:
            assert not db.execute("""SELECT 1 FROM pg_roles WHERE rolname=current_user AND
                (rolsuper OR rolcreaterole OR rolcreatedb OR rolreplication OR rolbypassrls
                OR has_schema_privilege('public','CREATE'))""").fetchone()
            for row in db.execute("""SELECT relname,attname,op,
                has_column_privilege(c.oid,attnum,op) allowed
                FROM pg_class c JOIN pg_attribute ON attrelid=c.oid
                CROSS JOIN unnest(ARRAY['SELECT','INSERT','UPDATE','REFERENCES']) op
                WHERE relnamespace='public'::regnamespace AND relkind IN ('r','v')
                AND attnum>0 AND NOT attisdropped"""):
                table, column, op = row["relname"], row["attname"], row["op"]
                expected = (
                    table in grants[role.user].get(op, "").split()
                    or column in columns.get((role.user, op, table), "").split()
                )
                assert row["allowed"] == expected, (role.user, row)
            for row in db.execute("""SELECT relname,op FROM pg_class
                CROSS JOIN unnest(ARRAY['DELETE','TRUNCATE','TRIGGER','MAINTAIN']) op
                WHERE relnamespace='public'::regnamespace AND relkind IN ('r','v')
                AND has_table_privilege(oid,op)"""):
                assert row["relname"] in grants[role.user].get(row["op"], "").split()


def test_M8_ARCH5_capabilities(env, client):
    from starlette.routing import Mount

    from ami.bootstrap.secrets_store import ROLES, resolve

    assert ROLES == ("postgres", "ami_api", "ami_worker")
    with pytest.raises(ValueError):
        resolve(env.home, "external")
    mounted = [r for r in client.app.routes if isinstance(r, Mount)]
    assert (
        len(mounted) == 1
        and mounted[0].path == ""
        and mounted[0].app.directory == ROOT / "frontend/dist"
    )
    calls = json.loads(Path("tests/contracts-v1.json").read_text())["calls"]
    assert sorted((r.path, m) for r in client.app.routes if r.path for m in r.methods) == sorted(
        {(c["path"].split("?")[0], c["method"]) for c in calls}
        | {
            (API + "/session", "GET"),
            (API + "/account/sources", "GET"),
            (API + "/account/refresh", "POST"),
            (API + "/account/refresh/{id}", "GET"),
            (API + "/account/import-preview", "POST"),
            (API + "/account/import-confirm", "POST"),
        }
    )
    bad = client.post(
        API + "/session",
        headers={"X-AMI-CSRF": "login"},
        json={"password": env.password, "unrecognized": env.password},
    )
    assert bad.status_code == 422 and env.password not in bad.text
    with env.admin.open() as db:
        db.execute("INSERT INTO job(id) VALUES('unrecognized')")
    tick(env.worker, env.now, lambda: env.now)
    with env.admin.open() as db:
        assert db.execute("SELECT id,attempts FROM job ORDER BY id").fetchall() == [
            {"id": "unrecognized", "attempts": 0},
            {"id": "verify-opening-v1", "attempts": 1},
        ]
    log = (env.home / "server.log").read_text(errors="ignore")
    for sensitive in (
        env.password,
        env.api.password,
        env.worker.password,
        env.admin.password,
        resolve(env.home, "tls"),
    ):
        assert sensitive not in log and sensitive not in repr(env.api)


def test_H4_admin_path(cluster):
    home, admin, _ = cluster
    with pytest.raises(RuntimeError, match="Unexpected cluster directory"):
        replace(admin, data=home / "elsewhere").open()


@pytest.mark.parametrize("first", ["stop", "release"])
def test_M8_ARCH6_forced_order(first, signed, env, monkeypatch):
    from threading import Event

    from fastapi.testclient import TestClient

    from ami.modules.policy.infrastructure import Repository

    assert stop(signed).status_code == 200
    pid = preview(signed)
    locked, competing, resume = Event(), Event(), Event()
    original = Repository.state

    def gate(repo, lock=False):
        if lock and locked.is_set():
            competing.set()
            return original(repo, lock)
        state = original(repo, lock)
        if lock:
            locked.set()
            assert resume.wait(10)
        return state

    monkeypatch.setattr(Repository, "state", gate)
    origin = "https://127.0.0.1:8443"
    with TestClient(signed.app, base_url=origin, headers={"origin": origin}) as other:
        other.headers["X-AMI-CSRF"] = other.post(
            API + "/session", headers={"x-ami-csrf": "login"}, json={"password": env.password}
        ).json()["csrf"]

        def submit(operation):
            return stop(other) if operation == "stop" else release(signed, pid)

        with ThreadPoolExecutor(2) as pool:
            a = pool.submit(submit, first)
            try:
                assert locked.wait(5)
                b = pool.submit(submit, "release" if first == "stop" else "stop")
                assert competing.wait(5)
            finally:
                resume.set()
            assert a.result().status_code == 200
            assert b.result().status_code == (409 if first == "stop" else 200)
    final = state(signed)
    assert final["stopped"] and final["generation"] == (2 if first == "stop" else 3)


def test_M8_ARCH6_disconnect_after_control_update(signed, env, monkeypatch):
    from ami.modules.operations.infrastructure import Repository

    observed = []

    def disconnect(records, receipt, evidence):
        tentative = records.db.execute("SELECT stopped,generation FROM control").fetchone()
        records.db.close()
        try:
            records.previous(receipt["id"])
        except psycopg.OperationalError:
            observed.append((tentative, str(receipt["id"]), records.db.closed))
            raise

    key = cid()
    with monkeypatch.context() as patch:
        patch.setattr(Repository, "record", disconnect)
        response = stop(signed, key)
    assert observed == [({"stopped": True, "generation": 1}, key, True)]
    assert response.status_code == 503 and response.json() == {"detail": "Service unavailable"}
    current = state(signed)
    assert current["generation"] == 0 and not current["stopped"]
    with env.admin.open() as db:
        assert not db.execute("SELECT * FROM receipt").fetchone()
        assert not db.execute("SELECT * FROM audit WHERE event='stop'").fetchone()
    retried = stop(signed, key).json()
    assert retried["current"]["generation"] == 1 and retried["current"]["stopped"]
    assert retried["receipt"]["id"] == key
    assert stop(signed, key).json() == retried
    with env.admin.open() as db:
        assert (
            db.execute(
                """SELECT count(*) FROM receipt JOIN audit ON receipt.id=audit.reference
            WHERE receipt.id=%s AND audit.event='stop'""",
                (key,),
            ).fetchone()["count"]
            == 1
        )


@pytest.mark.parametrize("path", ["health", "control"])
@pytest.mark.parametrize("limit", [120, 28800])
def test_R3_read_observation(env, signed, path, limit, monkeypatch):
    """The server must account for *every* sample, including the time sent to the browser."""
    from conftest import ORIGIN
    from fastapi.testclient import TestClient

    from ami.bootstrap.api import app_for

    assert stop(signed).status_code == 200
    p = preview(signed)
    deadline = env.now + timedelta(seconds=limit)
    env.now = deadline - timedelta(milliseconds=500)
    # Advance for the first sample after the facts arrive. This is independent
    # of the number of guard samples or the number of queries before the read.
    samples = None
    execute = psycopg.Connection.execute

    def observe(db, statement, *args, **kwargs):
        nonlocal samples
        result = execute(db, statement, *args, **kwargs)
        if samples is None and (
            "FROM pulse" in str(statement) or "JOIN control_history" in str(statement)
        ):
            samples = iter([deadline])
        return result

    monkeypatch.setattr(psycopg.Connection, "execute", observe)

    def clock():
        return deadline - timedelta(seconds=1) if samples is None else next(samples, env.now)

    with TestClient(app_for(env.api, 8443, clock), base_url=ORIGIN) as reader:
        reader.cookies.update(signed.cookies)
        reply = reader.get(API + "/" + path)
    with env.admin.open() as db:
        row = db.execute("SELECT last_seen FROM owner_session").fetchone()
    if limit == 28800:
        assert reply.status_code == 401 and not row
        assert signed.get(API + "/portfolio").status_code == 401
    else:
        assert reply.status_code == 200
        stamp = reply.json()["now" if path == "health" else "verified_at"]
        assert row["last_seen"] >= datetime.fromisoformat(stamp) >= deadline
        assert release(signed, p).status_code == 403
        assert stop(signed).status_code == 200
    with env.admin.open() as db:
        assert db.execute("SELECT generation,stopped FROM control").fetchone() == {
            "generation": 1 if limit == 28800 else 2,
            "stopped": True,
        }
        assert not db.execute("SELECT 1 FROM receipt WHERE operation='release'").fetchone()
        assert not db.execute("SELECT 1 FROM audit WHERE event='release'").fetchone()


@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_R3_deadline_edges(env, signed, offset):
    def check_clocks(status):
        for path, field in [("health", "now"), ("control", "verified_at")]:
            reply = signed.get(API + "/" + path)
            assert reply.status_code == status
            if status == 200:
                assert datetime.fromisoformat(reply.json()[field]) == env.now
            else:
                assert field not in reply.json()

    start = env.now
    key = cid()
    assert stop(signed, key).status_code == 200
    p = preview(signed)
    env.now = start + timedelta(seconds=120, microseconds=offset)
    check_clocks(200)
    assert release(signed, p).status_code == (200 if offset < 0 else 409)
    assert stop(signed).status_code == 200
    env.now = start + timedelta(seconds=600, microseconds=offset)
    check_clocks(200)
    result = signed.post(API + "/control/release-preview")
    assert result.status_code == (200 if offset < 0 else 403)
    if offset < 0:
        assert datetime.fromisoformat(result.json()["expires"]) == start + timedelta(seconds=600)
        assert release(signed, result.json()["preview_id"]).status_code == 200
    env.now = start + timedelta(hours=8, microseconds=offset)
    assert stop(signed, key).status_code == (200 if offset < 0 else 401)
    check_clocks(200 if offset < 0 else 401)
    env.now = start + timedelta(minutes=1)
    assert signed.get(API + "/portfolio").status_code == (200 if offset < 0 else 401)
    with env.admin.open() as db:
        for table in ("receipt", "audit"):
            assert db.execute(
                f"SELECT count(*) n FROM {table} WHERE "
                + ("event" if table == "audit" else "operation")
                + " IN ('stop','release')"
            ).fetchone()["n"] == (4 if offset < 0 else 2)


def test_R3_failed_read_expiry(env, signed, monkeypatch):
    from ami.modules.portfolio.infrastructure import Repository

    start = env.now

    def unavailable(*args):
        env.now = start + timedelta(hours=8)
        raise Refused("Snapshot unavailable", 503)

    monkeypatch.setattr(Repository, "read", unavailable)
    assert signed.get(API + "/portfolio").status_code == 401
    env.now = start
    assert signed.get(API + "/context").status_code == 401


def test_R3_control_recheck_failure(env, signed, monkeypatch):
    from ami.modules.policy import infrastructure as policy

    start = env.now
    delay = timedelta(minutes=1)

    def refused(db):
        env.now = start + delay
        db.execute("SELECT 1/0")  # PostgreSQL aborts the statement's transaction.

    monkeypatch.setattr(policy, "current_control", refused)
    assert signed.get(API + "/control").status_code == 503
    with env.admin.open() as db:
        assert db.execute("SELECT last_seen FROM owner_session").fetchone()["last_seen"] == env.now
    assert stop(signed).status_code == 200
    delay = timedelta(hours=8)
    assert signed.get(API + "/control").status_code == 401
    env.now = start
    assert signed.get(API + "/session").status_code == 401
    with env.admin.open() as db:
        assert not db.execute("SELECT 1 FROM owner_session").fetchone()
        assert db.execute("SELECT generation FROM control").fetchone()["generation"] == 1


def test_R3_session_query(env, signed):
    with env.admin.open() as db:
        db.execute("LOCK TABLE book, holding, pulse, control, audit IN ACCESS EXCLUSIVE MODE")
        result = signed.get(API + "/session")
        assert result.status_code == 200 and result.json() == {"csrf": signed.headers["X-AMI-CSRF"]}
        assert result.headers["cache-control"] == "no-store"
    assert signed.delete(API + "/session").status_code == 200
    assert signed.get(API + "/session").status_code == 401


@pytest.mark.parametrize("cause", ["stop", "selection", "rewind"])
def test_R3_causal_history(env, signed, cause, monkeypatch):
    from contextlib import nullcontext

    from ami.bootstrap import main
    from ami.bootstrap.recovery import verify

    start = env.now
    env.now = start + timedelta(seconds=20)
    assert stop(signed).status_code == 200
    if cause != "stop":
        env.now = start + timedelta(seconds=40)
        assert book(signed, "Paper B").status_code == 200
    env.now = start + timedelta(seconds=50)
    key = cid()
    p = preview(signed)
    assert release(signed, p, key).status_code == 200
    assert stop(signed).status_code == 200
    pending = preview(signed)
    with env.admin.open() as db:
        assert verify(db)["generation"] == 3
        if cause == "rewind":
            db.execute("UPDATE audit SET at_time=%s WHERE event='select'", (start,))
        else:
            shift = timedelta(seconds=40 if cause == "stop" else 20)
            db.execute(
                "UPDATE audit SET issued=issued-%s, expires=expires-%s WHERE event='release'",
                (shift, shift),
            )
    assert signed.get(API + "/control").status_code == 503
    assert signed.post(API + "/control/release-preview").status_code == 503
    assert stop(signed).status_code == 503
    assert release(signed, pending).status_code == 503
    assert release(signed, p, key).status_code == 503
    with pytest.raises(Refused):
        tick(env.worker, env.now)
    monkeypatch.setattr(main, "HOME", env.home)
    monkeypatch.setattr(main, "running", lambda *_: nullcontext(env.api))
    monkeypatch.setattr(main, "connection", lambda *_: pytest.fail("worker admitted"))
    served = []
    monkeypatch.setattr(main.uvicorn.Server, "run", lambda _: served.append(True))
    main.serve()
    assert served == [True]
    with env.admin.open() as db:
        with pytest.raises(RuntimeError, match="Control evidence"):
            verify(db)
        assert db.execute("SELECT attempts FROM job").fetchone()["attempts"] == 0
        assert db.execute("SELECT count(*) n FROM receipt").fetchone()["n"] == 3
        assert db.execute("SELECT generation,stopped FROM control").fetchone() == {
            "generation": 3,
            "stopped": True,
        }


def test_R3_transition_sequences(env, signed):
    """Each row gives the expected HTTP status, generation and stop state independently."""
    from conftest import ORIGIN
    from fastapi.testclient import TestClient

    from ami.bootstrap.recovery import verify

    start = env.now
    with TestClient(signed.app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as other:
        other.headers["X-AMI-CSRF"] = other.post(
            API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": env.password}
        ).json()["csrf"]
        s1, r1 = cid(), cid()
        env.now = start + timedelta(seconds=60)
        assert stop(other, s1).status_code == 200
        env.now = start
        # Equal wall times on this session, earlier than the other session's Stop.
        with env.admin.open() as db:
            db.execute("SELECT nextval('audit_seq_seq')")
        p = preview(signed)
        for action, code, generation, stopped in [
            (lambda: release(signed, p, r1), 200, 2, False),
            (lambda: stop(signed, s1), 200, 2, False),
            (lambda: stop(signed), 200, 3, True),
            (lambda: book(signed, "Paper B"), 200, 3, True),
            (lambda: release(signed, p, r1), 200, 3, True),
            (lambda: release(signed, p), 409, 3, True),
            (lambda: stop(signed), 200, 4, True),
            (lambda: release(signed, preview(signed)), 200, 5, False),
            (lambda: stop(signed, r1), 409, 5, False),
        ]:
            reply = action()
            assert reply.status_code == code
            if "current" in reply.json():
                assert reply.json()["current"]["generation"] == generation
            with env.admin.open() as db:
                report = verify(db)
                assert (report["generation"], report["stopped"]) == (generation, stopped)
                assert db.execute("SELECT count(*) n FROM receipt").fetchone()["n"] == generation
                assert (
                    db.execute(
                        "SELECT count(*) n FROM audit WHERE event IN ('stop','release')"
                    ).fetchone()["n"]
                    == generation
                )
        env.now = start + timedelta(seconds=30)
        assert stop(other).status_code == 200
        assert other.post(API + "/control/release-preview").status_code == 403
        assert state(signed)["generation"] == 6


@pytest.mark.parametrize("kind", ["before", "gap", "failure", "restart", "legacy_gap"])
def test_R3_worker_intervals(env, signed, kind):
    from ami.bootstrap.recovery import verify

    start = env.now
    if kind == "failure":
        with env.admin.open() as db:
            db.execute("UPDATE snapshot SET cash=1 WHERE source='cash-v1'")
    for second in (0, 4, 30, 35, 40):
        now = start + timedelta(seconds=second)
        tick(env.worker, start if second < 40 else now, lambda now=now: now)
    if kind == "failure":
        with env.admin.open() as db:
            db.execute("UPDATE snapshot SET cash=500 WHERE source='cash-v1'")
    with env.admin.open() as db:
        assert verify(db)["generation"] == 0
        if kind == "legacy_gap":
            db.execute(
                "DELETE FROM worker_boundary WHERE observed<=%s", (start + timedelta(seconds=30),)
            )
            db.execute("UPDATE pulse SET boundary_count=1")
            db.execute(
                "UPDATE schema_revision SET legacy_seen=%s,legacy_gap_start=%s,legacy_gap_end=%s",
                (
                    start + timedelta(seconds=35),
                    start + timedelta(seconds=4),
                    start + timedelta(seconds=30),
                ),
            )
        if kind == "failure":
            when = start + timedelta(seconds=12)
            db.execute("UPDATE pulse SET failed_at=%s", (when,))
            db.execute("UPDATE job SET lease_until=%s", (when + timedelta(seconds=30),))
        else:
            for seconds in [
                0,
                4,
                30,
                35,
                40,
                {"before": -1, "gap": 12, "restart": 37, "legacy_gap": 12}[kind],
            ]:
                when = start + timedelta(seconds=seconds)
                db.execute("UPDATE pulse SET last_success=%s", (when,))
                db.execute("UPDATE job SET completed=%s", (when,))
                db.execute("UPDATE audit SET at_time=%s WHERE event='verified'", (when,))
                if seconds in (0, 4, 30, 35, 40):
                    assert verify(db)["generation"] == 0
        with pytest.raises(RuntimeError, match="activity"):
            verify(db)
    assert stop(signed).status_code == 200


def test_R3_heartbeat_states(env, signed):
    def worker():
        return signed.get(API + "/health").json()["worker"]

    env.now += timedelta(minutes=1)
    assert worker() == "Waiting"
    started = env.now
    tick(env.worker, started, lambda: env.now)
    env.now += timedelta(seconds=14, microseconds=999999)
    assert worker() == "Current"
    env.now += timedelta(microseconds=1)
    assert worker() == "Delayed"
    assert stop(signed).status_code == 200


def test_R3_overlapping_control(env, signed, monkeypatch):
    """A read blocked after loading old facts cannot restamp them as current."""
    from threading import Event

    from ami.modules.policy import infrastructure as policy

    loaded, resume = Event(), Event()
    read = policy.verified_control

    def hold(db):
        result = read(db)
        if not loaded.is_set():
            loaded.set()
            assert resume.wait(10)
        return result

    monkeypatch.setattr(policy, "verified_control", hold)
    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(signed.get, API + "/control")
        try:
            assert loaded.wait(5)
            env.now += timedelta(seconds=1)
            assert stop(signed).status_code == 200
            assert state(signed)["generation"] == 1
        finally:
            resume.set()
        assert first.result().status_code == 409
    assert state(signed)["generation"] == 1


def test_R3_denied_navigation(env, signed, monkeypatch):
    from ami.modules.portfolio.infrastructure import Repository

    start = env.now

    def unavailable(*args):
        env.now = start + timedelta(hours=8)
        raise Refused("Unavailable", 503)

    monkeypatch.setattr(Repository, "prepare", unavailable)
    assert book(signed, "Paper B").status_code == 401
    env.now = start
    assert signed.get(API + "/session").status_code == 401


def test_R4_observation_time(env, signed):
    from conftest import ORIGIN, START
    from fastapi.testclient import TestClient

    from ami.bootstrap.api import app_for

    with TestClient(
        app_for(env.api, 8443, lambda: env.now), base_url=ORIGIN, headers={"Origin": ORIGIN}
    ) as other:
        login = other.post(
            API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": env.password}
        )
        assert login.status_code == 200
        env.now = pulse = START + timedelta(minutes=5)
        tick(env.worker, pulse, lambda: env.now)
        assert signed.get(API + "/health").json()["worker"] == "Current"
        for seconds, expected in [
            (60, "Delayed"),
            (180, "Delayed"),
            (300, "Current"),
            (315, "Delayed"),
        ]:
            env.now = START + timedelta(seconds=seconds)
            if seconds == 180:
                ack = stop(signed)
                assert ack.status_code == 200
                assert datetime.fromisoformat(ack.json()["current"]["verified_at"]) == env.now
            for client in (signed, other):
                health = client.get(API + "/health").json()
                assert health["worker"] == expected
                assert datetime.fromisoformat(health["now"]) == env.now
                assert datetime.fromisoformat(state(client)["verified_at"]) == env.now
            if seconds == 180:
                with env.admin.open() as db:
                    assert db.execute(
                        "SELECT last_seen FROM owner_session WHERE release_blocked"
                    ).fetchall() == [{"last_seen": pulse}]
                assert signed.post(API + "/control/release-preview").status_code == 403
        assert signed.post(API + "/control/release-preview").status_code == 403


def test_R4_revision_four_upgrade(cold_folder):
    check_upgrade(cold_folder, 4)


@pytest.mark.parametrize("damage", ["bootstrap", "book", "holding", "attempts"])
def test_R4_stopped_copy(cold_folder, damage, monkeypatch):
    import secrets
    from contextlib import nullcontext

    from conftest import ORIGIN, START
    from fastapi.testclient import TestClient

    from ami.bootstrap import main
    from ami.bootstrap.cluster import connection, initialize, install, running
    from ami.bootstrap.recovery import drill, verify
    from ami.bootstrap.tls import issue

    home = cold_folder
    pw = secrets.token_urlsafe()
    initialize(home)
    issue(home)
    with running(home) as admin:
        install(home, admin, pw, START)
        with admin.open() as db:
            db.execute("SELECT nextval(pg_get_serial_sequence('audit','seq'))")
            if damage == "attempts":
                db.execute("UPDATE snapshot SET cash=1 WHERE source='cash-v1'")
        tick(connection(home, admin.port, "ami_worker"), START, lambda: START)
        with admin.open() as db:
            if damage == "attempts":
                db.execute("UPDATE snapshot SET cash=500 WHERE source='cash-v1'")
            assert db.execute("SELECT attempts FROM job").fetchone()["attempts"] == 1
            if damage == "attempts":
                # Restore with an impossible total, then check the actual lease.
                db.execute("UPDATE job SET attempts=2")
    assert drill(home)["generation"] == 0
    with running(home) as admin:
        api = connection(home, admin.port, "ami_api")
        worker = connection(home, admin.port, "ami_worker")
        with TestClient(
            main.app_for(api, 8443, lambda: START), base_url=ORIGIN, headers={"Origin": ORIGIN}
        ) as c:
            login = c.post(API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": pw})
            c.headers["X-AMI-CSRF"] = login.json()["csrf"]
            key = cid()
            assert stop(c, key).status_code == 200
            pending = preview(c)
            if damage == "holding":
                assert c.get(API + "/portfolio").json()["equity"] == "12000.00"
                with admin.open() as db:
                    db.execute("UPDATE holding SET mark=NULL WHERE kind='etf'")
                missing = c.get(API + "/portfolio").json()
                assert missing["equity"] is missing["invested"] is None
                assert "mark" in missing["reason"] and len(missing["lines"]) == 3
                with admin.open() as db:
                    db.execute("UPDATE holding SET mark=150 WHERE kind='etf'")
            with admin.open() as db:
                assert verify(db)["generation"] == 1
                if damage == "bootstrap":
                    db.execute("""WITH removed AS (DELETE FROM audit WHERE event='bootstrap' RETURNING *)
                        INSERT INTO audit(at_time,event,reference,actor)
                        SELECT at_time,event,reference,actor FROM removed""")
                elif damage == "book":
                    db.execute(
                        """UPDATE audit SET book_id=%s,reference=CASE WHEN event='sign-in'
                        THEN %s ELSE reference END WHERE session_id IS NOT NULL""",
                        (absent := uuid4(), absent),
                    )
                elif damage == "holding":
                    db.execute("DELETE FROM holding WHERE kind='etf'")
                else:
                    tick(worker, START, lambda: START + timedelta(seconds=29))
                    assert db.execute("SELECT attempts,completed FROM job").fetchone() == {
                        "attempts": 2,
                        "completed": None,
                    }
                    assert verify(db)["generation"] == 1
                    db.execute(
                        "UPDATE job SET attempts=1,lease_until=%s", (START + timedelta(seconds=29),)
                    )
            if damage == "bootstrap":
                assert c.get(API + "/control").status_code == 503
                assert c.post(API + "/control/release-preview").status_code == 503
                assert stop(c).status_code == stop(c, key).status_code == 503
                assert release(c, pending).status_code == 503
                with pytest.raises(Refused):
                    tick(worker, START, lambda: START)
                monkeypatch.setattr(main, "HOME", home)
                monkeypatch.setattr(main, "running", lambda *_: nullcontext(api))
                monkeypatch.setattr(main, "connection", lambda *_: pytest.fail("worker admitted"))
                served = []
                monkeypatch.setattr(main.uvicorn.Server, "run", lambda _: served.append(True))
                main.serve()
                assert served == [True]
            else:
                if damage != "book":
                    assert stop(c).json()["current"]["generation"] == 2
                else:
                    assert state(c)["generation"] == 1
                if damage == "holding":
                    tick(worker, START, lambda: START)
                    data = c.get(API + "/portfolio").json()
                    assert data["equity"] is data["invested"] is None
                    assert data["cash"] == "3000.00" and len(data["lines"]) == 2
                    assert "incomplete" in data["reason"].lower()
                    with admin.open() as db:
                        assert db.execute("SELECT attempts,completed FROM job").fetchone() == {
                            "attempts": 1,
                            "completed": START,
                        }
        message = {
            "bootstrap": "Control evidence",
            "book": "book",
            "holding": "Conflicting fixture",
            "attempts": "Job evidence",
        }[damage]
        with admin.open() as db, pytest.raises((RuntimeError, Refused), match=message):
            verify(db)
    with pytest.raises((RuntimeError, Refused), match=message):
        drill(home)


def test_R4_retry_intervals(env, signed):
    from ami.bootstrap.recovery import verify

    def at(second):
        return env.now + timedelta(seconds=second)

    with env.admin.open() as db:
        db.execute("UPDATE snapshot SET cash=1 WHERE source='cash-v1'")
    for second, expected in [(0, 1), (29, 1), (30, 2), (100, 3)]:
        tick(env.worker, env.now, lambda second=second: at(second))
        with env.admin.open() as db:
            assert db.execute("SELECT attempts FROM job").fetchone()["attempts"] == expected
    with env.admin.open() as db:
        db.execute("UPDATE snapshot SET cash=500 WHERE source='cash-v1'")
    tick(env.worker, at(130), lambda: at(130))
    with env.admin.open() as db:
        assert db.execute("SELECT attempts,completed FROM job").fetchone() == {
            "attempts": 4,
            "completed": at(130),
        }
        assert verify(db)["generation"] == 0
        # Both too few and too many historical retries leave completion authoritative.
        for count in (5, 2):
            db.execute("UPDATE job SET attempts=%s", (count,))
            assert verify(db)["generation"] == 0
    tick(env.worker, at(160), lambda: at(160))
    with env.admin.open() as db:
        assert db.execute("SELECT attempts,completed FROM job").fetchone() == {
            "attempts": 2,
            "completed": at(130),
        }
        assert db.execute("SELECT at_time FROM audit WHERE event='verified'").fetchall() == [
            {"at_time": at(130)}
        ]
        # Retain the inherited interval and outcome checks.
        db.execute("DELETE FROM worker_boundary WHERE observed=%s", (at(0),))
        db.execute("UPDATE schema_revision SET legacy_seen=%s", (at(0),))
        db.execute("UPDATE pulse SET boundary_count=boundary_count-1")
        assert verify(db)["generation"] == 0
        db.execute("DELETE FROM audit WHERE event='verified'")
        with pytest.raises(RuntimeError, match="Job evidence"):
            verify(db)
    assert stop(signed).status_code == 200


def test_R5_diagnostic_counter(env, signed):
    from ami.bootstrap.recovery import verify

    with env.admin.open() as db:
        db.execute("UPDATE snapshot SET cash=1 WHERE source='cash-v1'")
    tick(env.worker, env.now, lambda: env.now)
    with env.admin.open() as db:
        db.execute("UPDATE snapshot SET cash=500 WHERE source='cash-v1'")
        db.execute("UPDATE job SET attempts=2147483647")
        assert verify(db)["generation"] == 0
    due = env.now + timedelta(seconds=30)
    tick(env.worker, due, lambda: due)
    tick(env.worker, due, lambda: due + timedelta(seconds=1))
    with env.admin.open() as db:
        assert db.execute("SELECT completed,lease_until FROM job").fetchone() == {
            "completed": due,
            "lease_until": None,
        }
        assert db.execute("SELECT at_time FROM audit WHERE event='verified'").fetchall() == [
            {"at_time": due}
        ]
        assert verify(db)["generation"] == 0
    assert stop(signed).status_code == 200


def test_R5_final_sample(env, signed):
    from conftest import ORIGIN
    from fastapi.testclient import TestClient

    from ami.bootstrap.api import app_for

    key = cid()
    first = stop(signed, key).json()
    assert datetime.fromisoformat(first["current"]["verified_at"]) == env.now
    samples = []

    def clock():
        env.now += timedelta(seconds=1)
        samples.append(env.now)
        return env.now

    def checked(response):
        assert response.status_code == 200, response.text
        result = response.json()
        stamp = datetime.fromisoformat(result.get("current", result)["verified_at"])
        with env.admin.open() as db:
            assert (
                stamp
                == samples[-1]
                == db.execute("SELECT last_seen FROM owner_session").fetchone()["last_seen"]
            )
        return result

    with TestClient(
        app_for(env.api, 8443, clock), base_url=ORIGIN, headers=signed.headers
    ) as client:
        client.cookies.update(signed.cookies)
        assert checked(stop(client, key))["receipt"] == first["receipt"]
        assert checked(stop(client))["current"]["generation"] == 2
        response = client.post(API + "/control/release-preview")
        terms = checked(response)
        issued = datetime.fromisoformat(response.headers["X-AMI-Preview-Issued"])
        assert issued < samples[-1] and issued + timedelta(seconds=120) == datetime.fromisoformat(
            terms["expires"]
        )
        confirm = cid()
        released = checked(release(client, terms["preview_id"], confirm))
        assert released["current"]["generation"] == 3
        verified = samples[-1]
        assert (
            checked(release(client, terms["preview_id"], confirm))["receipt"] == released["receipt"]
        )
        replay = checked(stop(client, key))
        assert replay["receipt"] == first["receipt"] and not replay["current"]["stopped"]
    with env.admin.open() as db:
        assert db.execute("SELECT count(*) FROM receipt").fetchone()["count"] == 3
        audit = db.execute("SELECT issued,at_time FROM audit WHERE event='release'").fetchall()
        assert len(audit) == 1 and issued == audit[0]["issued"] < audit[0]["at_time"] < verified


def test_R5_preview_wait(env, signed):
    start = env.now
    assert stop(signed).status_code == 200
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            db.execute("LOCK TABLE preview IN SHARE MODE")
            pending = pool.submit(signed.post, API + "/control/release-preview")
            wait_for_lock(env, "INSERT INTO preview")
            env.now += timedelta(seconds=119)
        reply = pending.result()
    assert reply.status_code == 200
    terms = reply.json()
    assert datetime.fromisoformat(terms["verified_at"]) == env.now
    assert datetime.fromisoformat(reply.headers["X-AMI-Preview-Issued"]) == start
    assert datetime.fromisoformat(terms["expires"]) == env.now + timedelta(seconds=1)
    with env.admin.open() as db:
        assert db.execute("SELECT issued, expires FROM preview").fetchone() == {
            "issued": start,
            "expires": start + timedelta(seconds=120),
        }
        assert db.execute("SELECT last_seen FROM owner_session").fetchone()["last_seen"] == env.now
    env.now += timedelta(seconds=1)
    assert release(signed, terms["preview_id"]).status_code == 409
    env.now -= timedelta(seconds=1)
    assert release(signed, terms["preview_id"]).status_code == 403
    assert state(signed)["stopped"]


def test_R6_pending_lease(cold_folder):
    import secrets
    from shutil import copytree

    from conftest import ORIGIN, START
    from fastapi.testclient import TestClient

    from ami.bootstrap.api import app_for
    from ami.bootstrap.cluster import connection, initialize, install, running
    from ami.bootstrap.recovery import drill, verify

    def at(seconds):
        return START + timedelta(seconds=seconds)

    home = cold_folder / "intact"
    home.mkdir()
    initialize(home)
    password = secrets.token_urlsafe()
    for ticks, failure, deadline in [((0, 29), 0, 30), ((30,), 30, 60)]:
        with running(home) as admin, admin.open(True) as db:
            if ticks[0] == 0:
                install(home, admin, password, START)
            worker = connection(home, admin.port, "ami_worker")
            db.execute("UPDATE holding SET mark=NULL WHERE kind='etf'")
            for second in ticks:
                tick(worker, at(ticks[0]), lambda second=second: at(second))
            db.execute("UPDATE holding SET mark=150 WHERE kind='etf'")
            assert db.execute(
                "SELECT last_seen,failed_at,lease_until,completed FROM pulse CROSS JOIN job"
            ).fetchone() == {
                "last_seen": at(ticks[-1]),
                "failed_at": at(failure),
                "lease_until": at(deadline),
                "completed": None,
            }
            assert verify(db)["generation"] == 0
        assert drill(home)["generation"] == 0

    # Fork the stopped +30 fixture so the valid restart uses the genuine renewal.
    damaged = copytree(home, cold_folder / "damaged")
    with running(home) as admin, admin.open(True) as db:
        worker = connection(home, admin.port, "ami_worker")
        tick(worker, at(31), lambda: at(31))
        assert db.execute("SELECT completed,lease_until FROM job").fetchone() == {
            "completed": None,
            "lease_until": at(60),
        }
        tick(worker, at(31), lambda: at(60))
        tick(worker, at(31), lambda: at(90))
        assert db.execute("SELECT completed,lease_until FROM job").fetchone() == {
            "completed": at(60),
            "lease_until": None,
        }
        assert db.execute("SELECT at_time FROM audit WHERE event='verified'").fetchall() == [
            {"at_time": at(60)}
        ]
        assert verify(db)["generation"] == 0

    with running(damaged) as admin, admin.open() as db:
        # Keep the actual heartbeat and counter. Only the failure and lease are stale.
        db.execute("UPDATE pulse SET failed_at=%s", (START,))
        db.execute("UPDATE job SET lease_until=%s", (at(30),))
        db.commit()
        api = connection(damaged, admin.port, "ami_api")
        with TestClient(
            app_for(api, 8443, lambda: at(30)), base_url=ORIGIN, headers={"Origin": ORIGIN}
        ) as c:
            login = c.post(
                API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": password}
            )
            c.headers["X-AMI-CSRF"] = login.json()["csrf"]
            assert stop(c).status_code == 200
        assert db.execute("SELECT stopped,generation FROM control").fetchone() == {
            "stopped": True,
            "generation": 1,
        }
        with pytest.raises(RuntimeError, match="Job evidence"):
            verify(db)
    with pytest.raises(RuntimeError, match="Job evidence"):
        drill(damaged)


def test_I02_upgrade_005(cold_folder):
    check_upgrade(cold_folder, 5)


def observed(c):
    r = c.get(API + "/context", headers={"x-ami-observations": "fixture"}).json()
    target = next(b["id"] for b in r["books"] if b["label"] == "Synthetic observation")
    selected = c.post(API + "/context/book", json={"book_id": target, "version": r["version"]})
    assert selected.status_code == 200, selected.text
    ctx = selected.json()
    assert ctx["mode"] == "observation"
    return {"book_id": target, "version": ctx["version"]}


def account(c, ctx):
    r = c.get(API + "/account/sources", params={"version": ctx["version"]})
    assert r.status_code == 200, r.text
    return r.json()


def enqueue(c, ctx, scenario="normal", key=None):
    target = {"resume_id": account(c, ctx)["job"]["id"]} if scenario == "resume" else {}
    r = c.post(
        API + "/account/refresh",
        json={**ctx, "scenario": scenario, "command_id": key or cid(), **target},
    )
    assert r.status_code == 200, r.text
    return r.json()["job_id"]


def process(env):
    from ami.bootstrap.refresh import run_refresh

    run_refresh(env.worker, lambda: env.now)


def test_I02_T01_T02_T03_T04_T05(signed, env):
    from ami.bootstrap.recovery import verify

    ctx = observed(signed)
    assert signed.get(API + "/portfolio").status_code == 409
    first = account(signed, ctx)
    assert first["spot"] is None and first["revision"] == 0
    products = {p["kind"]: p for p in first["products"]}
    assert products["token"]["id"] != products["stock"]["id"]
    assert products["token"]["capability"] == "restricted"
    assert products["etf"]["capability"] == "statement only"
    for bad in ["missing", "unknown", "excess"]:
        enqueue(signed, ctx, bad)
        process(env)
        assert account(signed, ctx)["job"]["state"] == "failed"
    key = cid()
    opening = enqueue(signed, ctx, key=key)
    assert enqueue(signed, ctx, key=key) == opening == enqueue(signed, ctx)
    process(env)
    a = account(signed, ctx)
    assert a["job"]["state"] == "complete", a
    current = a["spot"]
    assert (current["cash"], current["available"], current["units"]) == ("3000.00", "2800.00", "60")
    interrupted = enqueue(signed, ctx, "interrupt")
    process(env)
    r = account(signed, ctx)
    assert r["spot"] == current and r["job"]["state"] == "paused"
    with env.admin.open() as db:
        assert verify(db)["balances"]["Paper A"] == "12000.00"
    assert enqueue(signed, ctx, "resume") == interrupted
    process(env)
    process(env)
    final = account(signed, ctx)
    assert final["job"]["state"] == "complete", final
    spot = final["spot"]
    assert len(spot["fills"]) == 2 and spot["fees"] == "0.10"
    assert (spot["cash"], spot["available"], spot["units"]) == ("2949.90", "2749.90", "65")
    enqueue(signed, ctx)
    process(env)
    assert account(signed, ctx)["revision"] == 2
    assert (
        signed.get(API + "/account/refresh/" + opening, params={"version": ctx["version"]}).json()[
            "result"
        ]
        == 1
    )
    assert (
        signed.get(
            API + "/account/sources", params={"version": ctx["version"], "revision": 1}
        ).json()["spot"]
        == current
    )


def test_I02_T06_T08(signed, env):
    ctx = observed(signed)
    enqueue(signed, ctx)
    process(env)
    initial = account(signed, ctx)["spot"]
    for bad in [
        "alias",
        "liability",
        "unsupported",
        "vanished",
        "provider",
        "rate",
        "cursor",
        "malformed",
        "rotated",
        "paid",
    ]:
        enqueue(signed, ctx, bad)
        process(env)
        row = account(signed, ctx)
        assert row["spot"] == initial and row["job"]["state"] == "failed", bad
        assert row["job"]["reason"] and "budget" not in row["job"]["reason"]
    with env.admin.open() as db:
        assert db.execute("SELECT nonce FROM read_budget").fetchone()["nonce"] > 10


def example(ctx):
    return {
        **ctx,
        "account": "synthetic-securities",
        "rows": [
            {
                "version": "1",
                "statement_id": "S1",
                "source_row": str(i),
                "as_of": "2026-12-21T15:00:00-06:00",
                "scope": "holdings",
                "kind": kind,
                "instrument_id": "fixture:" + key,
                "units": qty,
                "basis_usd": "",
            }
            for i, (kind, key, qty) in enumerate(
                [("stock", "protected-share", "10"), ("etf", "tech-fund", "20")], 1
            )
        ],
    }


def test_I02_T07(signed, env):
    from ami.bootstrap.recovery import verify

    path = API + "/account/import-"
    ctx = observed(signed)

    def request():
        r = signed.post(path + "preview", json=example(ctx))
        assert r.status_code == 200, r.text
        assert r.json()["statement"]["basis_gaps"] == 2
        return {
            **ctx,
            "preview_id": r.json()["preview_id"],
            "command_id": cid(),
            "confirm": "import",
        }

    data = example(ctx)
    data["rows"][0]["units"] = "NaN"
    assert signed.post(path + "preview", json=data).status_code == 409
    old = request()
    book(signed, "Paper B")
    assert signed.post(path + "confirm", json=old).status_code == 409
    ctx = observed(signed)
    assert signed.post(path + "confirm", json={**old, **ctx}).status_code == 409
    before = request()
    enqueue(signed, ctx)
    process(env)
    assert signed.post(path + "confirm", json=before).status_code == 409
    confirm = request()
    enqueue(signed, ctx)
    reply = signed.post(path + "confirm", json=confirm)
    assert reply.status_code == 200, reply.text
    assert signed.post(path + "confirm", json=confirm).json() == reply.json()
    process(env)
    assert account(signed, ctx)["job"]["state"] == "failed"
    assert signed.post(path + "confirm", json=request()).json()["duplicate"]
    rows = account(signed, ctx)
    assert rows["revision"] == 2 and len(rows["statements"]) == 1
    with env.admin.open() as db:
        verify(db)
    expired = request()
    env.now += timedelta(seconds=120)
    assert signed.post(path + "confirm", json=expired).status_code == 409


def test_I02_T09(signed, env):
    from ami.bootstrap.refresh import run_refresh
    from ami.modules.operations.infrastructure import Refreshes
    from ami.modules.portfolio.infrastructure import Observations
    from ami.modules.portfolio.public import OBSERVATION
    from ami.workflows import publish_spot

    ctx = observed(signed)
    enqueue(signed, ctx)
    worker = uuid4()

    def take():
        with env.worker.open() as db:
            return Refreshes(db, OBSERVATION).claim(env.now, worker)

    a = take()
    assert not take()
    assert account(signed, ctx)["spot"] is None
    assert stop(signed).status_code == 200
    env.now += timedelta(seconds=30)
    replacement = take()
    assert replacement["generation"] == a["generation"] + 1

    def reject(job):
        with pytest.raises(Refused), env.worker.open() as db:
            publish_spot(
                Observations(db),
                Refreshes(db, OBSERVATION),
                job,
                lambda: env.now,
                {},
                lambda: pytest.fail("stale claim reached product check"),
            )

    reject(a)
    assert book(signed, "Paper A").status_code == 200
    env.now += timedelta(seconds=30)
    run_refresh(env.worker, lambda: env.now, worker=worker)
    reject(a)
    reject(replacement)
    assert signed.get(API + "/portfolio").json()["equity"] == "12000.00"
    assert (
        signed.get(API + "/account/sources", params={"version": ctx["version"]}).status_code == 409
    )
    assert account(signed, observed(signed))["revision"] == 1
    assert state(signed)["stopped"]


def test_I02_T05_page_boundaries(env, signed, monkeypatch):
    from ami.bootstrap import refresh
    from ami.bootstrap.recovery import verify
    from ami.modules.portfolio.infrastructure import Observations

    ctx = observed(signed)
    enqueue(signed, ctx)
    process(env)
    enqueue(signed, ctx)

    class Crash(Exception):
        pass

    original = Observations.stage

    def fail_before_commit(self, *args):
        original(self, *args)
        raise Crash

    with monkeypatch.context() as patch:
        patch.setattr(Observations, "stage", fail_before_commit)
        with pytest.raises(Crash):
            process(env)
    with env.admin.open() as db:
        assert (
            db.execute(
                "SELECT count(*) AS n FROM staged_page JOIN refresh ON run_id=id WHERE state='running'"
            ).fetchone()["n"]
            == 0
        )
        assert verify(db)["observation_revision"] == 1
    env.now += timedelta(seconds=30)

    def fail_after_commit(config, job, clock, reader, feed):
        original_pages(config, job, clock, reader, feed)
        raise Crash

    original_pages = refresh.pages
    with monkeypatch.context() as patch:
        patch.setattr(refresh, "pages", fail_after_commit)
        with pytest.raises(Crash):
            process(env)
    with env.admin.open() as db:
        assert (
            db.execute(
                "SELECT count(*) AS n FROM staged_page JOIN refresh ON run_id=id WHERE state='running'"
            ).fetchone()["n"]
            == 2
        )
        assert verify(db)["observation_revision"] == 1
    env.now += timedelta(seconds=30)
    process(env)
    assert account(signed, ctx)["spot"]["units"] == "65"
    with env.admin.open() as db:
        assert verify(db)["observation_revision"] == 2
        db.execute("UPDATE observed_revision SET source_id=gen_random_uuid() WHERE revision=2")
        with pytest.raises(RuntimeError, match="Unverified observation"):
            verify(db)


def test_I02_T09_admission_and_stop(env, signed):
    from ami.bootstrap.recovery import verify

    ctx = observed(signed)
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            db.execute("SELECT * FROM observation FOR UPDATE")
            pending = pool.submit(
                signed.post, API + "/account/refresh", json={**ctx, "command_id": cid()}
            )
            wait_for_lock(env, "SELECT revision FROM observation")
            assert stop(signed).json()["current"]["stopped"]
            assert book(signed, "Paper B").status_code == 200
        assert pending.result().status_code == 409
    with env.admin.open() as db:
        assert not db.execute("SELECT 1 FROM refresh").fetchone()
        db.execute("INSERT INTO book VALUES(gen_random_uuid(),'unregistered')")
        with pytest.raises(Refused):
            verify(db)


def test_I02_T05_T07_cold_copy(cold_folder):
    import secrets

    from conftest import ORIGIN, START
    from fastapi.testclient import TestClient

    from ami.bootstrap.api import app_for
    from ami.bootstrap.cluster import connection, initialize, install, running
    from ami.bootstrap.recovery import drill
    from ami.bootstrap.refresh import run_refresh

    home = cold_folder / "observation"
    home.mkdir()
    initialize(home)
    password = secrets.token_urlsafe()
    with running(home) as admin:
        install(home, admin, password, START)
        worker = connection(home, admin.port, "ami_worker")
        api = connection(home, admin.port, "ami_api")
        with TestClient(
            app_for(api, 8443, lambda: START), base_url=ORIGIN, headers={"Origin": ORIGIN}
        ) as c:
            login = c.post(
                API + "/session", headers={"x-ami-csrf": "login"}, json={"password": password}
            )
            c.headers["x-ami-csrf"] = login.json()["csrf"]
            ctx = observed(c)
            enqueue(c, ctx)
            run_refresh(worker, lambda: START)
            pre = c.post(API + "/account/import-preview", json=example(ctx)).json()
            cmd = {**ctx, "preview_id": pre["preview_id"], "command_id": cid(), "confirm": "import"}
            assert c.post(API + "/account/import-confirm", json=cmd).status_code == 200
            enqueue(c, ctx, "interrupt")
            run_refresh(worker, lambda: START)
            assert account(c, ctx)["job"]["state"] == "paused"
            enqueue(c, ctx, "resume")
            assert stop(c).status_code == 200
            assert book(c, "Paper B").status_code == 200
    report = drill(home)
    assert report["observation_revision"] == 2 and report["stopped"]
    with running(home) as admin:
        worker = connection(home, admin.port, "ami_worker")
        run_refresh(worker, lambda: START)
        run_refresh(worker, lambda: START)
        with admin.open() as db:
            assert (
                db.execute("SELECT evidence FROM observed_revision WHERE revision=3").fetchone()[
                    "evidence"
                ]["units"]
                == "65"
            )
    final = drill(home)
    assert final["observation_revision"] == 3 and final["balances"] == report["balances"]
    assert final["generation"] == report["generation"] == 1

    with running(home) as admin, admin.open() as db:
        db.execute(
            """UPDATE observed_revision SET evidence=jsonb_set(evidence,'{cash}','"0.00"') WHERE revision=3"""
        )
    with pytest.raises(RuntimeError, match="Unverified observation"):
        drill(home)


def test_I02_R1_006_upgrade(cold_folder):
    check_upgrade(cold_folder, 6)


def test_I02_R1_consent_progress(env, signed):
    ctx = observed(signed)
    path = API + "/account/import-"
    data = example(ctx)
    for date in (
        "20261221T150000-0600",
        "2026-12-21T15:00:00",
        "2026-02-30T15:00:00Z",
        "2026-12-21T15:00:00.1234567Z",
    ):
        data["rows"][0]["as_of"] = date
        bad = signed.post(path + "preview", json=data)
        assert (
            bad.status_code == 409
            and bad.json()["detail"] == "Invalid statement line 2, field as_of"
        )
    for row in data["rows"]:
        row["as_of"] = "2026-12-21T15:00:00.123456-06:00"

    def preview_cmd():
        p = signed.post(path + "preview", json=data).json()
        assert p["statement"]["as_of"] == data["rows"][0]["as_of"]
        return {**ctx, "preview_id": p["preview_id"], "confirm": "import", "command_id": cid()}

    cmd = preview_cmd()
    env.now += timedelta(seconds=119)
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            db.execute("LOCK TABLE statement_preview IN ACCESS EXCLUSIVE MODE")
            pending = pool.submit(signed.post, path + "confirm", json=cmd)
            wait_for_lock(env, "SELECT * FROM statement_preview")
            env.now += timedelta(seconds=1)
            assert stop(signed).json()["current"]["generation"] == 1
            assert not pending.done()
        assert pending.result().status_code == 409
    with env.admin.open() as db:
        assert not db.execute("SELECT 1 FROM observed_revision").fetchone()
        assert not db.execute("SELECT 1 FROM account_receipt").fetchone()
        assert db.execute("SELECT stopped FROM control_history").fetchone()["stopped"]
    valid = preview_cmd()
    env.now += timedelta(minutes=2, microseconds=-1)
    assert signed.post(path + "confirm", json=valid).json()["revision"] == 1


def test_I02_R1_resume_and_binding(env, signed):
    from ami.bootstrap.refresh import run_refresh
    from ami.modules.portfolio.infrastructure import RecordedKraken

    ctx = observed(signed)
    enqueue(signed, ctx)
    process(env)
    run = enqueue(signed, ctx, "interrupt")
    process(env)
    assert account(signed, ctx)["job"]["state"] == "paused"

    def resume(target):
        return signed.post(
            API + "/account/refresh",
            json={**ctx, "command_id": cid(), "scenario": "resume", "resume_id": target},
        )

    assert resume(cid()).status_code == 409
    assert resume(None).status_code == 409
    with ThreadPoolExecutor(2) as pool:
        with env.admin.open() as db:
            db.execute("SELECT * FROM observation FOR UPDATE")
            pending = [pool.submit(resume, run) for _ in range(2)]
            wait_for_lock(env, "SELECT revision FROM observation", count=2)
        assert [r.result().json() for r in pending] == [{"job_id": run}] * 2
    with env.admin.open() as db:
        assert (
            db.execute(
                "SELECT count(*) AS n FROM account_receipt WHERE terms=%s",
                ("refresh:resume:" + run,),
            ).fetchone()["n"]
            == 2
        )
        db.execute(
            """UPDATE instrument SET terms=jsonb_set(terms,'{revision}','2') WHERE kind='crypto' AND terms IS NOT NULL"""
        )

    class Replacement(RecordedKraken):
        def recording(self, operation, cursor):
            response = super().recording(operation, cursor)
            if operation == "GetApiKeyInfo":
                response["revision"] = 2
            return response

    run_refresh(env.worker, lambda: env.now, Replacement)
    result = account(signed, ctx)
    assert result["revision"] == 1 and "binding" in result["job"]["reason"]
    assert resume(run).status_code == 409
    with env.admin.open() as db:
        assert (
            db.execute("SELECT evidence FROM observation_input WHERE run_id=%s", (run,)).fetchone()[
                "evidence"
            ]["scope"]["terms"]["revision"]
            == 1
        )
        assert (
            db.execute("SELECT count(*) AS n FROM staged_page WHERE run_id=%s", (run,)).fetchone()[
                "n"
            ]
            == 3
        )
    enqueue(signed, ctx)
    run_refresh(env.worker, lambda: env.now, Replacement)
    published = account(signed, ctx)
    assert published["revision"] == 2 and published["spot"]["source_revision"] == 2


def test_I02_R1_publication_rechecks_product(env, signed):
    ctx = observed(signed)
    enqueue(signed, ctx)
    with ThreadPoolExecutor(1) as pool:
        with env.admin.open() as db:
            db.execute("SELECT * FROM observation FOR UPDATE")
            pending = pool.submit(process, env)
            wait_for_lock(env, "SELECT revision FROM observation", role="ami_worker")
            db.execute("UPDATE instrument SET capability='restricted' WHERE alias='COIN'")
        pending.result()
    result = account(signed, ctx)
    assert result["revision"] == 0 and result["job"]["state"] == "failed"
    assert "capability" in result["job"]["reason"]
    assert next(p for p in result["products"] if p["alias"] == "COIN")["route"] == "disabled"


def test_I02_R1_varied_economics(env, signed):
    from ami.bootstrap.recovery import verify
    from ami.bootstrap.refresh import run_refresh
    from ami.modules.portfolio.infrastructure import RecordedKraken

    class Varied(RecordedKraken):
        def recording(self, op, cursor):
            r = super().recording(op, cursor)
            if op in ("Balance", "BalanceEx") and self.incremental:
                r.update(cash="2951.91", units="64.50000000")
            if op == "BalanceEx":
                r.update(
                    held="150.00",
                    holds={"reserve-9": "50.00", "X42": "100.00"},
                    available="2801.91" if self.incremental else "2850.00",
                )
            if op == "OpenOrders":
                template = r.pop("O1")
                r["reserve-9"] = {
                    **template,
                    "original": "80.00",
                    "filled": "30.00",
                    "remaining": "50.00",
                }
                r["X42"] = {**template, "original": "100.00", "remaining": "100.00"}
            if op in ("TradesHistory", "Ledgers"):
                for row in r["rows"]:
                    if op == "TradesHistory":
                        if row["id"] == "T1":
                            row.update(units="1.50000000", price="12.00", fee="0.03")
                        row.update(
                            id="buy-" + row["id"],
                            fee_ref="charge-" + row["fee_ref"],
                            order="source-" + row["order"],
                        )
                    else:
                        if row["trade"] == "T1":
                            row["amount"] = "0.03"
                        row.update(id="charge-" + row["id"], trade="buy-" + row["trade"])
                if not cursor:
                    r["rows"].append(dict(r["rows"][0]))
            return r

    ctx = observed(signed)

    def observe(factory):
        enqueue(signed, ctx)
        run_refresh(env.worker, lambda: env.now, factory)
        return account(signed, ctx)

    opened = observe(Varied)["spot"]
    assert (opened["units"], opened["cash"], opened["available"], opened["fees"]) == (
        "60",
        "3000.00",
        "2850.00",
        "0.00",
    )
    assert len(opened["acquisitions"]) == 1 and not opened["fills"]
    prior = opened["acquisitions"][0]
    assert prior["id"] == "buy-T0" and prior["observed_at"] == env.now.isoformat()
    assert prior["at"] < prior["observed_at"] and prior["fee_ref"] == "charge-F0"
    env.now += timedelta(seconds=1)
    current = observe(Varied)["spot"]
    assert current["acquisitions"] == [prior] and len(current["fills"]) == 2
    assert (current["units"], current["fees"], current["available"]) == (
        "64.50000000",
        "0.09",
        "2801.91",
    )
    assert current["orders"]["reserve-9"]["filled"] == "30.00"
    assert observe(Varied)["revision"] == 2

    class Missing(Varied):
        def recording(self, op, cursor):
            if op == "QueryOrders":
                return {}
            r = super().recording(op, cursor)
            if op == "OpenOrders":
                del r["X42"]
            return r

    gap = observe(Missing)
    assert gap["spot"] == current
    assert gap["job"]["gap"] == {
        "order": "X42",
        "amount": "100.00",
        "asset": "USD",
        "status": "unresolved",
    }
    with env.admin.open() as db:
        assert verify(db)["observation_revision"] == 2
        db.execute("""UPDATE staged_page SET cursor_out='missing' WHERE feed='Ledgers' AND cursor_out IS NULL
                     AND run_id IN (SELECT id FROM refresh WHERE result=base)""")
        with pytest.raises(RuntimeError, match="Unverified observation"):
            verify(db)


def test_I02_R1_contradictions(env, signed):
    from ami.bootstrap.refresh import run_refresh
    from ami.modules.portfolio.infrastructure import RecordedKraken

    class Fault(RecordedKraken):
        def recording(self, op, cursor):
            r = super().recording(op, cursor)
            if op == target and not cursor:
                alter(r)
            return r

    ctx = observed(signed)
    enqueue(signed, ctx, "vanished")
    process(env)
    first = account(signed, ctx)
    assert first["spot"] is None and first["job"]["gap"]["order"] == "O1"
    target = "TradesHistory"

    def conflict(r):
        r["rows"].append({**r["rows"][0], "price": "11.00"})

    alter = conflict
    enqueue(signed, ctx)
    run_refresh(env.worker, lambda: env.now, Fault)
    failed = account(signed, ctx)
    assert failed["revision"] == 0 and failed["job"]["gap"]["trade"] == "T0"
    enqueue(signed, ctx)
    process(env)
    opening = account(signed, ctx)["spot"]
    assert opening["liabilities"]["credit_used"] == "0.00"
    for target, alter, reason in (
        ("GetApiKeyInfo", lambda r: r.update(revision=None), "permissions"),
        ("AssetPairs", lambda r: r.update(quote="EUR"), "scope"),
        ("AssetPairs", lambda r: r.update(status="restricted"), "scope"),
        ("AssetPairs", lambda r: r.update(tick="0.02"), "capability"),
        ("Balance", lambda r: r.update(units="62"), "disagree"),
        ("OpenPositions", lambda r: r.update(credit_used="150.00"), "liability"),
        ("OpenPositions", lambda r: r.pop("unpaid_charges"), "coverage"),
        (
            "OpenOrders",
            lambda r: r["O1"].update(original="150.00", remaining="150.00"),
            "commitment",
        ),
        ("TradesHistory", lambda r: r["rows"][0].update(price="20.00"), "Conflicting fill"),
        ("TradesHistory", lambda r: r["rows"][1].pop("order"), "trade fields"),
        ("TradesHistory", lambda r: r["rows"][1].update(at="2026-12-22T15:01:99Z"), "timestamp"),
    ):
        env.now += timedelta(minutes=1)
        enqueue(signed, ctx)
        run_refresh(env.worker, lambda: env.now, Fault)
        result = account(signed, ctx)
        assert result["revision"] == 1 and result["spot"] == opening
        assert result["job"]["state"] == "failed" and reason in result["job"]["reason"], result[
            "job"
        ]


def test_I02_R1_opaque_restart(env, signed):
    from ami.bootstrap.recovery import verify
    from ami.bootstrap.refresh import run_refresh
    from ami.modules.portfolio.infrastructure import RecordedKraken

    class Crash(Exception):
        pass

    requests = []

    class Opaque(RecordedKraken):
        def exchange(self, req):
            op = req["operation"]
            if op == "Ledgers" and crash:
                raise Crash
            if op == "TradesHistory":
                token = req["params"]["cursor"]
                requests.append(token)
                r = self.recording(op, "second" if token else "")
                r["cursor"] = {"next": "z"} if not token else {"next": "a"} if token == "z" else {}
                return {"error": [], "result": r}
            return super().exchange(req)

    ctx = observed(signed)
    enqueue(signed, ctx)
    process(env)
    run = enqueue(signed, ctx)
    crash = True
    with pytest.raises(Crash):
        run_refresh(env.worker, lambda: env.now, Opaque)
    assert requests == ["", "z", "a"]
    with env.admin.open() as db:
        assert verify(db)["observation_revision"] == 1
    env.now += timedelta(seconds=30)
    crash = False
    run_refresh(env.worker, lambda: env.now, Opaque)
    final = account(signed, ctx)
    assert requests == ["", "z", "a"] and final["job"]["result"] == 2
    assert final["spot"]["units"] == "65"
    with env.admin.open() as db:
        assert verify(db)["observation_revision"] == 2
        assert (
            db.execute("SELECT generation FROM refresh WHERE id=%s", (run,)).fetchone()[
                "generation"
            ]
            == 2
        )
        db.execute("UPDATE staged_page SET cursor_out='z' WHERE cursor_in='a'")
        with pytest.raises(RuntimeError, match="Unverified observation"):
            verify(db)


def test_I02_R2_confirmation_clock(env):
    from conftest import ORIGIN, START
    from fastapi.testclient import TestClient

    from ami.bootstrap.api import app_for
    from ami.bootstrap.recovery import verify

    samples = []

    def clock():
        if samples:
            env.now = START + timedelta(microseconds=samples.pop(0))
        return env.now

    with TestClient(
        app_for(env.api, 8443, clock), base_url=ORIGIN, headers={"Origin": ORIGIN}
    ) as c:
        login = c.post(
            API + "/session", headers={"X-AMI-CSRF": "login"}, json={"password": env.password}
        )
        c.headers["X-AMI-CSRF"] = login.json()["csrf"]
        ctx = observed(c)
        path = API + "/account/import-"
        p = c.post(path + "preview", json=example(ctx)).json()
        cmd = {**ctx, "command_id": cid(), "preview_id": p["preview_id"], "confirm": "import"}
        # Initial guard twice, tentative publication, receipt at expiry, final guard.
        samples[:] = [119990000, 119991000, 119992000, 120000000, 119999000]
        response = c.post(path + "confirm", json=cmd)
        with env.admin.open() as db:
            row = db.execute(
                """SELECT revision, (SELECT count(*) FROM observed_revision) AS recorded,
                   (SELECT created FROM account_receipt) AS receipt, last_seen,release_blocked
                   FROM observation CROSS JOIN owner_session"""
            ).fetchone()
            assert response.status_code == 409, row
            assert not samples and row == {
                "revision": 0,
                "recorded": 0,
                "receipt": None,
                "last_seen": START + timedelta(minutes=2),
                "release_blocked": True,
            }
            assert verify(db)["observation_revision"] == 0
        assert stop(c).status_code == 200


def test_I02_R2_order_principal(env, signed):
    from ami.bootstrap.recovery import verify
    from ami.bootstrap.refresh import run_refresh
    from ami.modules.portfolio.infrastructure import RecordedKraken

    class Orders(RecordedKraken):
        def recording(self, op, cursor):
            r = super().recording(op, cursor)
            if self.incremental:
                if op == "TradesHistory":
                    for trade in r["rows"]:
                        if trade["id"] in ("T1", "T2"):
                            trade["order"] = "O1"
                if op == "OpenOrders":
                    r["O1"].update(filled=filled, remaining=remaining)
                if op == "BalanceEx":
                    r.update(holds={"O1": remaining}, held=remaining, available=available)
            return r

    ctx = observed(signed)
    enqueue(signed, ctx)
    process(env)
    old = account(signed, ctx)["spot"]
    for filled, remaining, available in (
        ("0.00", "200.00", "2749.90"),
        ("49.99", "150.01", "2799.89"),
        ("50.01", "149.99", "2799.91"),
        ("50.00", "150.00", "2799.90"),
    ):
        enqueue(signed, ctx)
        run_refresh(env.worker, lambda: env.now, Orders)
        v = account(signed, ctx)
        if filled != "50.00":
            assert v["job"]["state"] == "failed" and v["revision"] == 1 and v["spot"] == old
            assert v["job"]["gap"]["order"] == "O1"
        else:
            assert v["revision"] == 2 and v["spot"]["available"] == available
            assert v["spot"]["fees"] == "0.10" and len(v["spot"]["fills"]) == 2
    # Same fills after the partial order is already reflected cannot advance it again.
    for filled, remaining, available, outcome in (
        ("100.00", "100.00", "2849.90", "failed"),
        ("50.00", "150.00", "2799.90", "complete"),
    ):
        enqueue(signed, ctx)
        run_refresh(env.worker, lambda: env.now, Orders)
        replay = account(signed, ctx)
        assert replay["revision"] == 2 and replay["job"]["state"] == outcome
    with env.admin.open() as db:
        assert verify(db)["observation_revision"] == 2


def test_I02_R2_retained_binding(env, signed):
    from ami.bootstrap.recovery import verify

    ctx = observed(signed)
    run = enqueue(signed, ctx)
    process(env)
    with env.admin.open() as db:
        db.execute("UPDATE instrument SET eligibility='restricted', terms=NULL WHERE alias='COIN'")
        assert verify(db)["observation_revision"] == 1
        for path, value in (
            ("{balances,credit_used}", "120.00"),
            ("{scope,terms,base}", "OTHER"),
            ("{scope,terms,pair}", "OTHERUSD"),
            ("{scope,terms,tick}", "0.02"),
        ):
            with db.transaction(force_rollback=True):
                db.execute(
                    "UPDATE observation_input SET evidence=jsonb_set(evidence,%s,to_jsonb(%s::text)) WHERE run_id=%s",
                    (path, value, run),
                )
                with pytest.raises(RuntimeError, match="Unverified observation"):
                    verify(db)
        assert verify(db)["observation_revision"] == 1


def test_I02_R2_confirmation_replay(env, signed):
    from ami.bootstrap.recovery import verify

    ctx = observed(signed)
    path = API + "/account/import-"

    def accept(duplicate):
        p = signed.post(path + "preview", json=example(ctx)).json()
        cmd = {**ctx, "command_id": cid(), "preview_id": p["preview_id"], "confirm": "import"}
        assert signed.post(path + "confirm", json=cmd).json() == {
            "revision": 1,
            "duplicate": duplicate,
        }
        return cmd

    first, repeated = accept(False), accept(True)
    enqueue(signed, ctx)
    process(env)
    env.now += timedelta(minutes=3)
    with env.admin.open(True) as db:
        assert verify(db)["observation_revision"] == 2
        for cmd in (repeated, first):
            key = cmd["command_id"]
            db.execute(
                "UPDATE account_receipt SET outcome=jsonb_set(outcome,'{revision}','99') WHERE id=%s",
                (key,),
            )
            assert signed.post(path + "confirm", json=cmd).status_code == 409
            with pytest.raises(RuntimeError, match="Unverified observation"):
                verify(db)
            db.execute(
                "UPDATE account_receipt SET outcome=jsonb_set(outcome,'{revision}','1') WHERE id=%s",
                (key,),
            )
            assert signed.post(path + "confirm", json=cmd).json() == {
                "revision": 1,
                "duplicate": cmd == repeated,
            }
        for change in (
            "context_version=context_version+1",
            "session_id=gen_random_uuid()",
            "created=created+interval '2 minutes'",
            "outcome=jsonb_set(outcome,'{duplicate}','false')",
        ):
            with db.transaction(force_rollback=True):
                db.execute(
                    "UPDATE account_receipt SET " + change + " WHERE id=%s",
                    (repeated["command_id"],),
                )
                with pytest.raises(RuntimeError, match="Unverified observation"):
                    verify(db)
        assert verify(db)["observation_revision"] == 2


def test_I02_R2_provider_inputs(env, signed):
    from ami.bootstrap.refresh import run_refresh
    from ami.modules.portfolio.infrastructure import RecordedKraken

    class Source(RecordedKraken):
        def recording(self, op, cursor):
            calls.append(op)
            r = super().recording(op, cursor)
            if op == "GetApiKeyInfo" and permissions is not None:
                r["permissions"] = permissions
            if op == "Balance" and permissions is None:
                r.update(cash="3000", units="60.00000000")
            return r

    ctx = observed(signed)
    rights = ["funds", "orders", "trades", "ledger"]
    for permissions in (dict.fromkeys(rights, False), rights[:-1], [*rights, False], None):
        calls = []
        enqueue(signed, ctx)
        run_refresh(env.worker, lambda: env.now, Source)
        v = account(signed, ctx)
        if permissions is not None:
            assert calls == ["GetApiKeyInfo"]
            assert v["job"]["state"] == "failed" and v["revision"] == 0
        else:
            assert v["revision"] == 1 and v["spot"]["available"] == "2800.00"
