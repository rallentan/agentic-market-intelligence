from contextlib import contextmanager

from ami.modules.identity import infrastructure as identity
from ami.modules.operations import infrastructure as operations
from ami.modules.policy import infrastructure as policy
from ami.modules.portfolio import infrastructure as portfolio
from ami.shared import Refused, utcnow
from ami.workflows import Actions, context, snapshot

from .cluster import Connection
from .refresh import run_refresh


def actions(db, clock):
    return Actions(
        identity.Repository(db, clock),
        portfolio.Repository(db),
        policy.Repository(db, clock),
        operations.Repository(db, clock),
    )


@contextmanager
def transaction(config: Connection, clock):
    with config.open() as db:
        yield actions(db, clock)


def guarded(db, clock, cookie, csrf, execute, target=None):
    """Return tentative facts and their final observation only after successful validation."""
    failure = None
    with db.transaction():
        choices = None
        if target is not None:
            try:
                with db.transaction():
                    choices = portfolio.Repository(db).prepare(target)
            except Exception as exc:  # noqa: BLE001 - propagate after the security observation
                # A catalog refusal or lock timeout must still pass final session validation.
                failure = exc
        sessions = identity.Repository(db, clock)
        guard = sessions.lock(cookie)
        controls = policy.Repository(db, guard.now)
        work = Actions(
            sessions, portfolio.Repository(db), controls, operations.Repository(db, guard.now)
        )
        try:
            with db.transaction():
                session, _ = guard.require(csrf)
                if failure is not None:
                    raise failure
                result = execute(work, session, choices)
                observed = guard.now()
                controls.check_time(observed, guard.blocked)
        except Exception as exc:  # noqa: BLE001 - rethrow after committing security observations
            # Only tentative effects have rolled back. Never open a competing connection.
            failure = exc
            try:
                controls.check_time(guard.now(), guard.blocked)
            except Refused as refusal:
                failure = refusal
        sessions.persist(guard)
    if failure is not None:
        raise failure
    return result, observed


def command(config, clock, cookie, csrf: str, execute):
    if not csrf:
        raise Refused("Missing token", 403)
    with config.open(True) as db:
        return guarded(db, clock, cookie, csrf, lambda work, session, _: execute(work, session))


def observe(db, sessions, cookie, expected=None):
    """Sample after any wait and commit Identity's decision before returning."""
    failure = None
    with db.transaction():
        guard = sessions.lock(cookie)
        if expected is not None:
            # Isolate this single non-locking row check so even a failed statement
            # leaves the credential transaction available for the final observation.
            try:
                with db.transaction():
                    if policy.current_control(db) != expected:
                        raise Refused("Control changed. Recheck status.")
            except Exception as exc:  # noqa: BLE001 - rethrow after checking expiry
                failure = exc
        try:
            session, observed = guard.require(None)
        except Refused as exc:
            failure = exc
        sessions.persist(guard)
    if failure is not None:
        raise failure
    return session, observed


class Queries:
    def __init__(self, config, clock, cookie):
        self.config, self.clock, self.cookie = config, clock, cookie

    def session(self):
        with self.config.open(True) as db:
            session, _ = observe(db, identity.Repository(db, self.clock), self.cookie)
            return {"csrf": session.csrf}

    def _read(self, fetch, *, book=False, control=False):
        with self.config.open(True) as db:
            sessions = identity.Repository(db, self.clock)
            initial, _ = observe(db, sessions, self.cookie)
            facts = None
            try:
                facts = fetch(db, initial)
            finally:
                # No session lock across I/O. Even a refused read may have waited.
                final, observed = observe(db, sessions, self.cookie, facts if control else None)
            if initial.session_id != final.session_id:
                raise Refused("Sign in again", 401)
            if book and (initial.book_id, initial.version) != (final.book_id, final.version):
                raise Refused("Book context changed")
            return facts, observed

    def context(self, include_observation=False):
        return self._read(
            lambda db, s: context(s, portfolio.Repository(db).list(), include_observation),
            book=True,
        )[0]

    def portfolio(self, book_id, snapshot_id):
        return self._read(
            lambda db, s: snapshot(portfolio.Repository(db), s, book_id, snapshot_id), book=True
        )[0]

    def health(self):
        row, now = self._read(lambda db, _: operations.pulse(db))
        return operations.health(row, now)

    def control(self):
        row, now = self._read(lambda db, _: policy.verified_control(db), control=True)
        return {**row, "verified_at": now}


def sign_in(config, clock, password, previous):
    # Issuance, rotation and audit are tentative until the new credential passes its final check.
    with config.open(True) as db, db.transaction():
        choices = portfolio.Repository(db).prepare()
        cookie = identity.Repository(db, clock).login(password, previous, choices[0]["id"])

        def record(work, session, _):
            work.records.audit("sign-in", session.book_id, work.evidence(session))
            return context(session, choices)

        result, _ = guarded(db, clock, cookie, None, record)
        return cookie, result


def switch_book(config, clock, cookie, csrf, book, version, include_observation=False):
    def select(work, session, choices):
        return work.switch(session, book, version, choices, include_observation)

    with config.open(True) as db:
        guarded(db, clock, cookie, csrf, lambda *_: None)
        result, _ = guarded(db, clock, cookie, csrf, select, book)
        return result


def tick(config, started, clock=utcnow):
    with config.open() as db:
        policy.Repository(db, clock).state()
        books = portfolio.Repository(db)

        operations.Repository(db, clock).tick(started, books.verify_opening)


def worker(config, stop):
    started = utcnow()
    while not stop.is_set():
        try:
            tick(config, started)
            run_refresh(config)
        except Exception:  # noqa: BLE001 - report unavailability without disclosing underlying errors
            print("Heartbeat unavailable. Retrying.", flush=True)
        stop.wait(5)
