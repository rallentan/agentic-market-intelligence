from datetime import timedelta
from uuid import uuid4

from psycopg.types.json import Jsonb

from ami.shared import Refused

DELAY = timedelta(seconds=15)
LEASE = timedelta(seconds=30)


def pulse(db):
    return db.execute("SELECT * FROM pulse").fetchone()


def health(row, now):
    status = "Waiting"
    if row:
        status = "Current" if timedelta(0) <= now - row["last_seen"] < DELAY else "Delayed"
        if row["failed_at"] and (
            not row["last_success"] or row["failed_at"] >= row["last_success"]
        ):
            status = "Failed"
    return {"now": now, "pulse": row, "worker": status}


class Repository:
    def __init__(self, db, clock):
        self.db, self.clock = db, clock

    def audit(self, event, ref, evidence):
        self.db.execute(
            """INSERT INTO audit(at_time,event,reference,session_id,book_id,context_version,authenticated,issued,expires)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (
                self.clock(),
                event,
                ref,
                evidence["session_id"],
                evidence["book_id"],
                evidence["context_version"],
                evidence["authenticated"],
                evidence.get("issued"),
                evidence.get("expires"),
            ),
        )

    def previous(self, command):
        return self.db.execute("SELECT * FROM receipt WHERE id=%s", (command,)).fetchone()

    def record(self, receipt, evidence):
        self.db.execute(
            """INSERT INTO receipt VALUES (%(id)s,%(operation)s,%(preview_id)s,%(deployment)s,%(generation)s)""",
            receipt,
        )
        self.audit(receipt["operation"], receipt["id"], evidence)

    def tick(self, started, verify):
        # The job exists even when two initial heartbeats both find an empty pulse table.
        if not self.db.execute(
            "SELECT id FROM job WHERE id='verify-opening-v1' FOR UPDATE"
        ).fetchone():
            raise RuntimeError("Missing opening job")
        prior = self.db.execute(
            "SELECT started,last_seen,boundary_count FROM pulse FOR UPDATE"
        ).fetchone()
        now = self.clock()
        if now < started or (prior and now < prior["last_seen"]):
            raise RuntimeError("Worker time moved backwards")
        gap = prior is not None and now - prior["last_seen"] >= DELAY
        boundary = not prior or not prior["boundary_count"] or started != prior["started"] or gap
        if boundary:
            self.db.execute(
                "INSERT INTO worker_boundary(started,observed,previous_seen,gap) VALUES(%s,%s,%s,%s)",
                (started, now, prior["last_seen"] if prior else None, gap),
            )
        self.db.execute(
            """INSERT INTO pulse(singleton,started,last_seen,boundary_count) VALUES(true,%s,%s,%s)
          ON CONFLICT(singleton) DO UPDATE SET started=excluded.started,last_seen=excluded.last_seen,
          boundary_count=pulse.boundary_count+excluded.boundary_count,
          gap_start=CASE WHEN %s THEN pulse.last_seen ELSE pulse.gap_start END,
          gap_end=CASE WHEN %s THEN excluded.last_seen ELSE pulse.gap_end END""",
            (started, now, int(boundary), gap, gap),
        )
        # A saturated diagnostic integer must not prevent an eligible retry.
        job = self.db.execute(
            """UPDATE job SET attempts=least(attempts::bigint+1,2147483647),lease_until=%s
            WHERE id='verify-opening-v1' AND completed IS NULL AND (lease_until IS NULL OR lease_until<=%s)
            RETURNING id""",
            (now + LEASE, now),
        ).fetchone()
        if job:
            try:
                with self.db.transaction():
                    verify()
            except Exception:  # noqa: BLE001 - report unavailability without disclosing underlying errors
                self.db.execute("UPDATE pulse SET failed_at=%s", (now,))
                return
            self.db.execute(
                "UPDATE job SET completed=%s,lease_until=NULL WHERE id=%s", (now, job["id"])
            )
            self.db.execute("UPDATE pulse SET last_success=%s", (now,))
            self.db.execute(
                """INSERT INTO audit(at_time,event,reference,actor)
               SELECT %s,'verified',deployment,'worker' FROM schema_revision""",
                (now,),
            )


def verify_worker(db, deployment):
    jobs = db.execute("SELECT * FROM job").fetchall()
    if len(jobs) != 1 or jobs[0]["id"] != "verify-opening-v1":
        raise RuntimeError("Unexpected job inventory")
    job = jobs[0]
    pulse = db.execute("SELECT * FROM pulse").fetchone()
    history = db.execute("SELECT * FROM worker_boundary ORDER BY id").fetchall()
    legacy = db.execute(
        "SELECT legacy_seen,legacy_gap_start,legacy_gap_end FROM schema_revision"
    ).fetchone()
    verified = db.execute(
        "SELECT at_time,reference,actor FROM audit WHERE event='verified'"
    ).fetchall()
    if not pulse:
        if (
            history
            or any(legacy.values())
            or verified
            or job["attempts"] != 0
            or job["lease_until"]
            or job["completed"]
        ):
            raise RuntimeError("Missing heartbeat")
        return
    verify_boundaries(pulse, history, legacy)
    completed = job["completed"]
    failed = pulse["failed_at"]
    if job["attempts"] < 1 or completed != pulse["last_success"]:
        raise RuntimeError("Job evidence mismatch")
    if completed:
        valid = (
            job["lease_until"] is None
            and (
                (job["attempts"] == 1 and not failed)
                or (job["attempts"] > 1 and failed and failed + LEASE <= completed)
            )
            and verified == [{"at_time": completed, "reference": deployment, "actor": "worker"}]
        )
    else:
        # A committed tick at or past expiry must have renewed or completed the job.
        valid = (
            not verified
            and failed is not None
            and job["lease_until"] == failed + LEASE
            and failed <= pulse["last_seen"] < job["lease_until"]
        )
    if not valid:
        raise RuntimeError("Job evidence mismatch")


def verify_boundaries(pulse, history, legacy):
    seen = legacy["legacy_seen"]
    gap = (legacy["legacy_gap_start"], legacy["legacy_gap_end"])
    if gap != (None, None) and not (
        all(gap) and seen and gap[1] <= seen and gap[1] - gap[0] >= DELAY
    ):
        raise RuntimeError("Invalid legacy gap")
    if pulse["boundary_count"] != len(history) or (not history and seen != pulse["last_seen"]):
        raise RuntimeError("Missing worker history")

    # The inherited prefix has no known lower bound. It excludes its recorded gap.
    # Later intervals are closed at both ends, even across a short restart.
    def covered(t):
        if legacy["legacy_seen"] and t <= legacy["legacy_seen"]:
            return not (
                legacy["legacy_gap_start"]
                and legacy["legacy_gap_start"] < t < legacy["legacy_gap_end"]
            )
        return any(left <= t <= right for left, right in intervals)

    intervals = []
    for i, row in enumerate(history):
        previous = row["previous_seen"]
        observed = row["observed"]
        if (
            (i == 0 and previous != seen)
            or (i > 0 and (not previous or previous < seen))
            or (previous and previous > observed)
            or row["started"] > observed
            or row["gap"] != (previous is not None and observed - previous >= DELAY)
        ):
            raise RuntimeError("Inconsistent worker boundary")
        end = history[i + 1]["previous_seen"] if i + 1 < len(history) else pulse["last_seen"]
        if end is None or end < observed:
            raise RuntimeError("Inconsistent worker boundary")
        intervals.append((observed, end))
        if row["gap"]:
            gap = (previous, observed)
        seen = observed
    if (
        not seen
        or pulse["last_seen"] < seen
        or pulse["started"] > pulse["last_seen"]
        or (history and pulse["started"] != history[-1]["started"])
        or (pulse["gap_start"], pulse["gap_end"]) != gap
    ):
        raise RuntimeError("Heartbeat and worker history disagree")
    for outcome in (pulse["failed_at"], pulse["last_success"]):
        if outcome is not None and not covered(outcome):
            raise RuntimeError("Job outside worker activity")


class Refreshes:
    def __init__(self, db, book):
        self.db, self.book = db, book

    def prior(self, s, key, terms):
        row = self.db.execute("SELECT * FROM account_receipt WHERE id=%s", (key,)).fetchone()
        if row and (row["session_id"], row["context_version"], row["terms"], row["book_id"]) != (
            s.session_id,
            s.version,
            terms,
            self.book,
        ):
            raise Refused("Command ID already used")
        if (
            not row
            and terms.startswith("confirm:")
            and self.db.execute("SELECT 1 FROM account_receipt WHERE terms=%s", (terms,)).fetchone()
        ):
            raise Refused("Preview already used")
        return row["outcome"] if row else None

    def record(self, s, key, terms, result, now):
        self.db.execute(
            "INSERT INTO account_receipt VALUES(%s,%s,%s,%s,%s,%s,%s)",
            (key, self.book, s.session_id, s.version, terms, Jsonb(result), now),
        )

    def status(self, key=None):
        row = self.db.execute(
            """SELECT id,scenario,state,started,finished,reason,result,gap FROM refresh
            WHERE book_id=%s AND (%s::uuid IS NULL OR id=%s) ORDER BY seq DESC LIMIT 1""",
            (self.book, key, key),
        ).fetchone()
        if key and not row:
            raise Refused("Unknown refresh")
        return row

    def admit(self, base, scenario, now, resume_id=None):
        row = self.db.execute(
            "SELECT * FROM refresh WHERE book_id=%s AND state IN ('queued','running','paused') FOR UPDATE",
            (self.book,),
        ).fetchone()
        if scenario == "resume":
            if (
                not row
                or resume_id != row["id"]
                or row["scenario"] != "interrupt"
                or row["generation"] < 1
            ):
                raise Refused("No matching interrupted refresh")
            if row["state"] == "paused":
                self.db.execute(
                    "UPDATE refresh SET state='queued',reason=NULL WHERE id=%s", (row["id"],)
                )
            elif not self.db.execute(
                "SELECT 1 FROM account_receipt WHERE terms=%s", (f"refresh:resume:{resume_id}",)
            ).fetchone():
                raise Refused("Refresh has not paused")
            return {"job_id": str(row["id"])}
        if row:
            if row["scenario"] != scenario:
                raise Refused("Another refresh is pending")
            return {"job_id": str(row["id"])}
        key = uuid4()
        self.db.execute(
            "INSERT INTO refresh(id,book_id,base,scenario,started,state) VALUES(%s,%s,%s,%s,%s,'queued')",
            (key, self.book, base, scenario, now),
        )
        return {"job_id": str(key)}

    def claim(self, now, worker):
        return self.db.execute(
            """UPDATE refresh SET state='running',generation=generation+1,claimant=%s,deadline=%s
          WHERE book_id=%s AND (state='queued' OR (state='running' AND deadline<=%s)) RETURNING *""",
            (worker, now + LEASE, self.book, now),
        ).fetchone()

    def validate(self, job, clock):
        row = self.db.execute(
            "SELECT * FROM refresh WHERE id=%s FOR UPDATE", (job["id"],)
        ).fetchone()
        if (
            not row
            or row["state"] != "running"
            or any(
                row[k] != job[k]
                for k in ("book_id", "generation", "claimant", "scenario", "base", "deadline")
            )
            or not job["started"] <= clock() < row["deadline"]
        ):
            raise Refused("Refresh claim expired")

    def finish(self, job, state, clock, result=None, reason=None, gap=None):
        self.validate(job, clock)
        self.db.execute(
            """UPDATE refresh SET state=%s,result=%s,reason=%s,finished=%s,claimant=NULL,deadline=NULL,gap=%s WHERE id=%s""",
            (
                state,
                result,
                reason,
                None if state == "paused" else clock(),
                Jsonb(gap) if gap else None,
                job["id"],
            ),
        )

    def reserve(self, now):
        # One simulated credential across restarted and replacement workers.
        row = self.db.execute(
            """INSERT INTO read_budget VALUES('recorded',1,%s,1)
        ON CONFLICT(source) DO UPDATE SET nonce=read_budget.nonce+1,
        used=CASE WHEN read_budget.window_start<=%s THEN 1 ELSE read_budget.used+1 END,
        window_start=CASE WHEN read_budget.window_start<=%s THEN %s ELSE read_budget.window_start END
        RETURNING used,nonce""",
            (now, now - timedelta(minutes=1), now - timedelta(minutes=1), now),
        ).fetchone()
        if row["used"] > 180:
            raise Refused("Recorded request budget exhausted")
        return row["nonce"]
