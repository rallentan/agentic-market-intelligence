from base64 import b64decode
from dataclasses import replace
from hashlib import sha256
from secrets import compare_digest, token_urlsafe

from argon2 import PasswordHasher, Type, extract_parameters
from argon2.exceptions import VerificationError

from ami.shared import Refused

from .domain import deadline, valid
from .public import Session


def digest(raw: str) -> str:
    return sha256(raw.encode()).hexdigest()


def verify_owner(db):
    """Structural recovery check. Only a real sign-in can prove password possession."""
    rows = db.execute("SELECT verifier FROM owner_account WHERE id").fetchall()
    if len(rows) != 1:
        raise RuntimeError("Owner identity missing")
    verifier = rows[0]["verifier"]
    try:
        spec = extract_parameters(verifier)
        salt, value = verifier.split("$")[-2:]
        if (
            spec.type != Type.ID
            or spec.version != 19
            or min(spec.memory_cost, spec.time_cost, spec.parallelism) <= 0
        ):
            raise ValueError
        for encoded, minimum in ((salt, 8), (value, 16)):
            if len(b64decode(encoded + "=" * (-len(encoded) % 4), validate=True)) < minimum:
                raise ValueError
    except ValueError:
        raise RuntimeError("Owner verifier invalid") from None


class Repository:
    def __init__(self, db, clock):
        self.db, self.clock = db, clock

    def login(self, password, previous, book):
        verifier = self.db.execute("SELECT verifier FROM owner_account").fetchone()["verifier"]
        try:
            PasswordHasher().verify(verifier, password)
        except VerificationError:
            raise Refused("Sign-in failed", 401) from None
        self.revoke(digest(previous))
        now = self.clock()
        cookie = token_urlsafe(32)
        self.db.execute(
            "INSERT INTO owner_session(token,csrf,authenticated,expires,book_id,last_seen) VALUES (%s,%s,%s,%s,%s,%s)",
            (digest(cookie), token_urlsafe(32), now, deadline(now), book, now),
        )
        return cookie

    def lock(self, cookie, *, interim=None):
        row = self.db.execute(
            "SELECT * FROM owner_session WHERE token=%s FOR UPDATE", (digest(cookie),)
        ).fetchone()
        if not row:
            raise Refused("Sign in again", 401)
        guard = Credential(Session(**row), self.clock)
        if interim is not None and interim.session.session_id == guard.session.session_id:
            # A concurrent request may have advanced the stored maximum in the meantime.
            guard.latest = max(guard.latest, interim.latest)
            guard.blocked |= interim.blocked
            guard.expired |= interim.expired
        return guard

    def select(self, session, book):
        selected = self.db.execute(
            """UPDATE owner_session SET book_id=%s,version=version+1
               WHERE token=%s AND version=%s RETURNING *""",
            (book, session.token, session.version),
        ).fetchone()
        if not selected:
            raise Refused("Book context changed")
        return Session(**selected)

    def revoke(self, token):
        self.db.execute("DELETE FROM owner_session WHERE token=%s", (token,))

    def persist(self, guard):
        s = guard.session
        if guard.expired:
            self.revoke(s.token)
        elif guard.latest != s.last_seen or guard.blocked != s.release_blocked:
            self.db.execute(
                """UPDATE owner_session SET last_seen=greatest(last_seen,%s),
                   release_blocked=release_blocked OR %s WHERE token=%s""",
                (guard.latest, guard.blocked, s.token),
            )


class Credential:
    """Accumulate time observations. Only the locked guard can authorize and persist."""

    def __init__(self, session, clock):
        self.session = session
        self.clock = clock
        self.latest = session.last_seen
        self.blocked = session.release_blocked
        self.expired = False

    def now(self):
        now = self.clock()
        if self.expired or not valid(self.session.authenticated, self.session.expires, now):
            self.expired = True
            raise Refused("Sign in again", 401)
        if now < self.latest:
            self.blocked = True
        self.latest = max(self.latest, now)
        return now

    def require(self, csrf):
        observed = self.now()
        if csrf is not None and not compare_digest(csrf.encode(), self.session.csrf.encode()):
            raise Refused("Reload this session", 403)
        return replace(self.session, last_seen=self.latest, release_blocked=self.blocked), observed
