from datetime import datetime, timedelta
from decimal import Decimal as D
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb

from ami.shared import Refused

from .application import CursorExpired, Evidence, Feed, Interrupted, Page, Scope, check_balance
from .domain import amount, project
from .public import OBSERVATION

OPENING = (
    ("fixture:protected-share", "stock", "10", "300.00"),
    ("fixture:tech-fund", "etf", "20", "150.00"),
    ("fixture:large-coin", "crypto", "60", "50.00"),
)


AS_OF = datetime.fromisoformat("2026-12-22T15:00:00Z")
FIXTURES = {"Paper A": ("3000", OPENING, "opening-v1"), "Paper B": ("500", (), "cash-v1")}


def normalized(lines):
    result = []
    for instrument, kind, units, mark in lines:
        quantity = amount(units, 8)
        if quantity <= 0:
            raise Refused("Invalid quantity")
        result.append((instrument, kind, quantity, amount(mark) if mark is not None else None))
    return sorted(result, key=lambda row: row[0])


def seed(db, label, cash, lines, source="opening-v1"):
    balance, items = amount(cash), normalized(lines)
    row = db.execute("SELECT id FROM book WHERE label=%s", (label,)).fetchone()
    if row:
        bid = row["id"]
        Repository(db).check(bid, source, balance, items)
    else:
        bid, sid = uuid4(), uuid4()
        db.execute("INSERT INTO book VALUES(%s,%s)", (bid, label))
        db.execute(
            "INSERT INTO snapshot VALUES(%s,%s,%s,%s,%s,0,0)", (bid, sid, source, AS_OF, balance)
        )
        for line in items:
            db.execute("INSERT INTO holding VALUES(%s,%s,%s,%s,%s,%s)", (bid, sid, *line))
    return bid


class Repository:
    def __init__(self, db):
        self.db = db

    def list(self):
        return self.db.execute("SELECT id,label FROM book ORDER BY label").fetchall()

    def prepare(self, book=None):
        choices = self.list()
        target = choices[0]["id"] if book is None else book
        if (
            not any(b["id"] == target for b in choices)
            or not self.db.execute("SELECT public.hold_book_key(%s) AS held", (target,)).fetchone()[
                "held"
            ]
        ):
            raise Refused("Book context changed")
        return choices

    def raw(self, book):
        snap = self.db.execute("SELECT * FROM snapshot WHERE book_id=%s", (book,)).fetchone()
        if not snap:
            raise Refused("Snapshot unavailable", 503)
        lines = self.db.execute(
            "SELECT * FROM holding WHERE book_id=%s AND snapshot_id=%s ORDER BY instrument",
            (book, snap["id"]),
        ).fetchall()
        return snap, lines

    def check(self, bid, source, balance, items):
        snap, lines = self.raw(bid)
        actual = [(r["instrument"], r["kind"], r["units"], r["mark"]) for r in lines]
        if (
            snap["source"],
            snap["as_of"],
            snap["cash"],
            snap["debt"],
            snap["committed"],
            actual,
        ) != (source, AS_OF, balance, D(0), D(0), items):
            raise Refused("Conflicting fixture")
        return snap, lines

    def verify_opening(self):
        identities = {
            r["label"]: (r["book_id"], r["snapshot_id"])
            for r in self.db.execute("SELECT * FROM opening_identity")
        }
        books = {b["label"]: b["id"] for b in self.list()}
        if (
            books.pop("Synthetic observation", None) != OBSERVATION
            or not self.db.execute(
                "SELECT 1 FROM observation WHERE book_id=%s", (OBSERVATION,)
            ).fetchone()
        ):
            raise Refused("Unexpected fixture scope")
        if set(books) != set(FIXTURES) or identities.keys() != books.keys():
            raise Refused("Unexpected fixture scope")
        values = {}
        for label, (cash, lines, source) in FIXTURES.items():
            snap, rows = self.check(books[label], source, amount(cash), normalized(lines))
            if identities[label] != (books[label], snap["id"]):
                raise Refused("Fixture identity mismatch")
            values[label] = project(snap, rows)["equity"]
        return values

    def read(self, book: UUID, snapshot_id: UUID | None = None):
        snap, lines = self.raw(book)
        if snapshot_id is not None and snapshot_id != snap["id"]:
            raise Refused("Wrong snapshot")
        expected = next(
            (items for _, items, revision in FIXTURES.values() if revision == snap["source"]), None
        )
        result = project(snap, lines, expected)
        result["lines"].sort(key=lambda line: ["stock", "etf", "crypto"].index(line["kind"]))
        return result


# Fixed, synthetic requests. There is no HTTP client or credential resolver.
COIN = "fixture:large-coin"
ACCOUNT = "synthetic-spot"
OPEN = "2026-12-22T15:00:00Z"
END = "2026-12-22T15:05:00Z"
RIGHTS = {"funds", "orders", "trades", "ledger"}
HISTORY = {"trades": "TradesHistory", "fees": "Ledgers"}
OPERATIONS = {
    **{name: ("GET", "/0/public/" + name) for name in ("Assets", "AssetPairs")},
    **{
        name: ("POST", "/0/private/" + name)
        for name in (
            "GetApiKeyInfo",
            "Balance",
            "BalanceEx",
            "OpenOrders",
            "OpenPositions",
            "QueryOrders",
            *HISTORY.values(),
        )
    },
}


class RecordedKraken:
    def __init__(self, incremental, scenario, reserve):
        self.incremental = incremental
        self.scenario = scenario
        self.reserve = reserve
        self.requests: list[dict] = []
        self.backoff_seconds: list[int] = []
        self.bounds = {"start": "2026-12-21T00:00:00Z", "end": END if incremental else OPEN}

    @property
    def calls(self):
        return [r["operation"] for r in self.requests]

    def read(self, operation, cursor=""):
        if operation not in OPERATIONS:
            raise Refused("Operation unavailable")
        method, path = OPERATIONS[operation]
        params = {}
        if operation in HISTORY.values():
            params = {**self.bounds, "with_cursor": True, "cursor": cursor}
            if operation == "TradesHistory":
                params["consolidate_taker"] = False
        for attempt in range(3):
            request = {
                "operation": operation,
                "method": method,
                "path": path,
                "origin": "https://api.kraken.com",
                "nonce": self.reserve(),
                "params": dict(params),
            }
            self.requests.append(request)
            envelope = self.exchange(request)
            errors = envelope.get("error")
            if errors == ["rate"]:
                if attempt < 2:
                    self.backoff_seconds.append(envelope["retry_after"])
                continue
            if errors == ["cursor expired"]:
                raise CursorExpired
            if errors != [] or not isinstance(envelope.get("result"), dict):
                raise Refused("Provider error in recorded response")
            return envelope["result"]
        raise Refused("Rate limit exhausted")

    def exchange(self, request):
        op = request["operation"]
        cursor = request["params"].get("cursor", "")
        if op == "TradesHistory" and self.scenario == "rate":
            return {"error": ["rate"], "retry_after": self.calls.count(op)}
        if op == "Ledgers" and cursor and self.scenario == "interrupt":
            raise Interrupted
        result = self.recording(op, cursor)
        if op == "TradesHistory" and self.scenario == "provider":
            return {"error": ["recorded rejection"], "result": result}
        return {"error": [], "result": result}

    def inspect(self) -> Scope:
        info = self.read("GetApiKeyInfo")
        permissions = info.get("permissions")
        if (
            info.get("identity") != ACCOUNT
            or not isinstance(permissions, list)
            or not all(isinstance(right, str) for right in permissions)
            or set(permissions) != RIGHTS
            or type(info.get("revision")) is not int
            or info["revision"] <= 0
        ):
            raise Refused("Missing or excessive read permissions")
        if info.get("cost") != "free":
            raise Refused("No spending authority")
        asset = self.read("Assets")
        pair = self.read("AssetPairs")
        if (
            asset != {"instrument": COIN, "alias": pair.get("base")}
            or pair.get("instrument") != COIN
        ):
            raise Refused("Instrument mismatch")
        return {
            "instrument": pair["instrument"],
            "terms": {
                "pair": pair["pair"],
                "base": pair["base"],
                "quote": pair["quote"],
                "status": pair["status"],
                "tick": pair["tick"],
                "lot": pair["lot"],
                "account": info["identity"],
                "revision": info["revision"],
            },
            "start": self.bounds["start"],
            "end": self.bounds["end"],
            "opening": OPEN,
            "granularity": "individual",
            "fixture": "observed-read-v1",
        }

    def snapshot(self, scope: Scope) -> Evidence:
        extended = self.read("BalanceEx")
        holds = extended.pop("holds")
        balance = self.read("Balance")
        check_balance(extended)
        if (
            set(balance) != {"cash", "units"}
            or amount(balance["cash"]) != amount(extended["cash"])
            or amount(balance["units"], 8) != amount(extended["units"], 8)
        ):
            raise Refused("Balance sources disagree")
        orders = self.read("OpenOrders")
        missing = holds.keys() - orders.keys()
        if missing:
            resolved = self.read("QueryOrders")
            orders.update({key: resolved[key] for key in missing if key in resolved})
        return {
            "scope": scope,
            "balances": extended,
            "holds": holds,
            "orders": orders,
            "positions": self.read("OpenPositions"),
        }

    def page(self, feed: Feed, cursor: str) -> Page:
        result = self.read(HISTORY[feed], cursor)
        if set(result) != {"rows", "cursor"} or set(result["cursor"]) - {"next"}:
            raise Refused("Invalid history page")
        return {"rows": result["rows"], "next": result["cursor"].get("next")}

    def recording(self, operation, cursor):
        case = self.scenario
        if operation == "GetApiKeyInfo":
            if case == "missing":
                raise Refused("No recorded credential")
            extra = {"excess": "write", "unknown": "unknown"}.get(case)
            return {
                "identity": ACCOUNT,
                "revision": 2 if case == "rotated" and len(self.calls) > 1 else 1,
                "permissions": sorted(RIGHTS | {extra} if extra else RIGHTS),
                "cost": "paid" if case == "paid" else "free",
            }
        if operation == "Assets":
            return {"instrument": COIN, "alias": "COIN"}
        if operation == "AssetPairs":
            return {
                "instrument": COIN,
                "pair": "COINUSD",
                "base": "COIN",
                "quote": "USD",
                "lot": "0.00000001",
                "tick": "0.01",
                "status": "online",
            }
        if operation in ("Balance", "BalanceEx"):
            balance: dict = {
                "cash": "NaN"
                if case == "malformed"
                else ("2949.90" if self.incremental else "3000.00"),
                "units": "65" if self.incremental else "60",
            }
            if operation == "BalanceEx":
                balance.update(
                    held="200.00",
                    holds={"O1": "200.00"},
                    available="2749.90" if self.incremental else "2800.00",
                )
            return balance
        if operation in ("OpenOrders", "QueryOrders"):
            return (
                {}
                if case == "vanished"
                else {
                    "O1": {
                        "asset": "USD",
                        "original": "200.00",
                        "filled": "0.00",
                        "remaining": "200.00",
                        "status": "open",
                        "confirmed_at": self.bounds["end"],
                    }
                }
            )
        if operation == "OpenPositions":
            return {
                "debt": None if case == "liability" else "0.00",
                "credit": "0.00",
                "credit_used": "0.00",
                "unsupported": ["other"] if case == "unsupported" else [],
                "unpaid_charges": "0.00",
                "receivables": "0.00",
                "external_movements": [],
            }
        if cursor not in ("", "second"):
            raise Refused("Unknown cursor")

        def fill(n):
            return {
                "order": "O2" if n else "prior",
                "id": f"T{n}",
                "fee_ref": f"F{n}",
                "instrument": COIN,
                "at": OPEN.replace("15:00", f"15:0{n}") if n else "2026-12-21T14:00:00Z",
                "units": str(n + 1),
                "price": "10.00",
                "fee_asset": "USD",
                "fee": f"0.0{2 * (n + 1)}",
            }

        rows = (
            [fill(1), fill(2)] if cursor else [fill(0), fill(1)] if self.incremental else [fill(0)]
        )
        if operation == "Ledgers":
            rows = [
                {
                    "id": r["fee_ref"],
                    "trade": "conflict" if case == "alias" else r["id"],
                    "amount": r["fee"],
                    "asset": "USD",
                }
                for r in rows
            ]
        return {
            "rows": rows,
            "cursor": {"next": "second"}
            if case == "cursor" or self.incremental and not cursor
            else {},
        }


class Observations:
    def __init__(self, db):
        self.db = db
        self.deadline = None

    def lock(self):
        return self.db.execute(
            "SELECT revision FROM observation WHERE book_id=%s FOR UPDATE", (OBSERVATION,)
        ).fetchone()["revision"]

    def view(self, at=None):
        head = self.db.execute(
            "SELECT revision FROM observation WHERE book_id=%s", (OBSERVATION,)
        ).fetchone()["revision"]
        if at is None:
            at = head
        if at < 0 or at > head:
            raise Refused("Unknown revision")
        rows = self.db.execute(
            """SELECT revision,scope,evidence,published FROM observed_revision
          WHERE book_id=%s AND revision<=%s ORDER BY revision""",
            (OBSERVATION, at),
        ).fetchall()
        if len(rows) != at:
            raise Refused("Incomplete observation history")
        spot = None
        statements = {}
        for row in rows:
            facts = row["evidence"]
            if row["scope"] == "spot":
                spot = facts
            else:
                statements[facts["statement_id"]] = facts
        return {
            "revision": at,
            "spot": spot,
            "statements": list(statements.values()),
            "history": rows,
        }

    def publish(self, base, scope, facts, source, now):
        if not self.db.execute(
            "UPDATE observation SET revision=revision+1 WHERE book_id=%s AND revision=%s RETURNING revision",
            (OBSERVATION, base),
        ).fetchone():
            raise Refused("Observation changed")
        self.db.execute(
            "INSERT INTO observed_revision VALUES(%s,%s,%s,%s,%s,%s)",
            (OBSERVATION, base + 1, scope, Jsonb(facts), source, now),
        )
        return base + 1

    def preview(self, s, base, facts, now):
        key = uuid4()
        expiry = min(now + timedelta(minutes=2), s.expires)
        self.db.execute(
            "INSERT INTO statement_preview VALUES(%s,%s,%s,%s,%s,%s,%s,%s)",
            (key, OBSERVATION, s.session_id, s.version, base, now, expiry, Jsonb(facts)),
        )
        self.deadline = (now, expiry)
        return {
            "issued": now.isoformat(),
            "preview_id": str(key),
            "account": "Synthetic observation",
            "base": base,
            "expires": expiry.isoformat(),
            "statement": facts,
        }

    def confirm(self, s, base, key, now):
        row = self.db.execute(
            "SELECT * FROM statement_preview WHERE id=%s AND book_id=%s AND session_id=%s AND context_version=%s AND base=%s",
            (key, OBSERVATION, s.session_id, s.version, base),
        ).fetchone()
        if not row:
            raise Refused("Preview expired or context changed")
        self.deadline = (row["issued"], row["expires"])
        self.check_consent(s, now)
        facts = row["evidence"]
        for other in self.view(base)["statements"]:
            if other == facts:
                return {"revision": base, "duplicate": True}
            if other["statement_id"] == facts["statement_id"] or other["scope"] == facts["scope"]:
                raise Refused("Overlapping statement requires correction review")
        return {"revision": self.publish(base, "statement", facts, key, now), "duplicate": False}

    def check_consent(self, s, now):
        if self.deadline and (s.release_blocked or not self.deadline[0] <= now < self.deadline[1]):
            raise Refused("Preview expired or context changed")

    def pin(self, run, evidence):
        self.db.execute(
            "INSERT INTO observation_input VALUES(%s,%s) ON CONFLICT DO NOTHING",
            (run, Jsonb(evidence)),
        )
        if self.inputs(run) != evidence:
            raise Refused("Source binding or comparison changed")

    def inputs(self, run):
        row = self.db.execute(
            "SELECT evidence FROM observation_input WHERE run_id=%s", (run,)
        ).fetchone()
        return row["evidence"] if row else None

    def pages(self, run, feed):
        return self.db.execute(
            "SELECT cursor_in,cursor_out,facts,received,restart FROM staged_page WHERE run_id=%s AND feed=%s",
            (run, HISTORY[feed]),
        ).fetchall()

    def stage(self, run, feed, record):
        self.db.execute(
            "INSERT INTO staged_page VALUES(%s,%s,%s,%s,%s,%s,%s)",
            (
                run,
                HISTORY[feed],
                record["cursor_in"],
                record["cursor_out"],
                Jsonb(record["facts"]),
                record["received"],
                record["restart"],
            ),
        )
