from uuid import uuid4

from ami.shared import Refused

from .domain import release_deadline


def verified_control(db):
    row = db.execute(
        "SELECT deployment,stopped,generation FROM control JOIN control_history USING(deployment,generation,stopped)"
    ).fetchone()
    if not row:
        raise Refused("Stop status unknown", 503)
    return row


def current_control(db):
    return db.execute("SELECT deployment,stopped,generation FROM control").fetchone()


class Repository:
    def __init__(self, db, clock):
        self.db, self.clock = db, clock
        self.pending_expiry = None

    def check_time(self, now, blocked):
        if self.pending_expiry is not None:
            if blocked:
                raise Refused("Sign out and sign in again before reviewing a release", 403)
            if now >= self.pending_expiry:
                raise Refused("Release preview is stale. Review again.")

    def state(self, lock=False):
        if lock:
            self.db.execute("SELECT singleton FROM control FOR UPDATE").fetchone()
        row = verified_control(self.db)
        return {**row, "verified_at": self.clock()}

    def prepare(self, scope):
        state = self.state(True)
        now = state["verified_at"]
        expiry = release_deadline(
            scope.authenticated, scope.expires, now, scope.last_seen, scope.release_blocked
        )
        if not state["stopped"]:
            raise Refused("Manual stop is clear")
        self.pending_expiry = expiry
        pid = uuid4()
        self.db.execute(
            "INSERT INTO preview VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
            (
                pid,
                scope.token,
                state["deployment"],
                state["generation"],
                scope.book_id,
                scope.version,
                expiry,
                now,
            ),
        )
        return {
            **state,
            "preview_id": pid,
            "expires": expiry,
            "book_id": scope.book_id,
            "version": scope.version,
        }

    def apply(self, state, scope, preview):
        now = self.clock()
        evidence = {}
        if not scope.authenticated <= now < scope.expires:
            raise Refused("Session expired", 401)
        if preview is not None:
            release_deadline(
                scope.authenticated, scope.expires, now, scope.last_seen, scope.release_blocked
            )
            consumed = self.db.execute(
                """DELETE FROM preview WHERE id=%s AND token=%s AND deployment=%s
                AND generation=%s AND book_id=%s AND version=%s AND issued<=%s AND expires>%s RETURNING issued,expires""",
                (
                    preview,
                    scope.token,
                    state["deployment"],
                    state["generation"],
                    scope.book_id,
                    scope.version,
                    now,
                    now,
                ),
            ).fetchone()
            if not consumed or not state["stopped"]:
                raise Refused("Release preview is stale. Review again.")
            self.pending_expiry = consumed["expires"]
            self.check_time(self.clock(), scope.release_blocked)
            evidence = consumed
        self.db.execute("UPDATE control SET generation=generation+1,stopped=%s", (preview is None,))
        return evidence
