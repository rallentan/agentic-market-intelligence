from datetime import datetime
from decimal import Decimal as D
from uuid import UUID, uuid4

from ami.shared import Refused

from .domain import amount, project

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
