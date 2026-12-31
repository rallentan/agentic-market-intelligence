"""Portfolio intake. Both publication and restore reconcile the same frozen inputs."""

import re
from datetime import UTC, datetime
from decimal import Decimal, localcontext
from typing import Literal, Protocol, TypedDict, cast

from ami.modules.market_data.public import Catalogue, Pair, Product, recorded_pair
from ami.shared import Refused

from .domain import amount, money
from .public import Cash, Commitment, Positions, Spot, Statement, StatementLine, Trade

type Feed = Literal["trades", "fees"]


class Scope(TypedDict):
    instrument: str
    terms: Pair
    start: str
    opening: str
    end: str
    granularity: Literal["individual"]
    fixture: str


class Evidence(TypedDict):
    scope: Scope
    balances: Cash
    holds: dict[str, str]
    orders: dict[str, Commitment]
    positions: Positions


class Fee(TypedDict):
    id: str
    trade: str
    amount: str
    asset: str


class Page(TypedDict):
    rows: list[Trade | Fee]
    next: str | None


class AccountObservationReader(Protocol):
    def inspect(self) -> Scope: ...
    def snapshot(self, scope: Scope) -> Evidence: ...
    def page(self, feed: Feed, cursor: str) -> Page: ...


class Interrupted(Exception):
    pass


class CursorExpired(Exception):
    pass


class Discrepancy(Refused):
    def __init__(self, reason, **gap):
        super().__init__(reason)
        self.gap = gap


def instant(value: str) -> datetime:
    # Preserve the supplied spelling in evidence. Compare instants in UTC.
    if isinstance(value, str) and re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])",
        value,
    ):
        try:
            return datetime.fromisoformat(value).astimezone(UTC)
        except ValueError, OverflowError:
            pass
    raise Refused("Invalid timestamp")


def statement(products: Catalogue, rows) -> Statement:
    if not 1 <= len(rows) <= 100:
        raise Refused("Expected 1 to 100 synthetic rows")
    supported = {
        p["id"]: p["kind"] for p in products.products() if p["capability"] == "statement only"
    }
    identities: set[str] = set()
    result: list[StatementLine] = []
    first = rows[0]
    for line, row in enumerate(rows, 2):
        field = "as_of"
        try:
            instant(row[field])
            for field in ("as_of", "statement_id", "scope"):
                if row[field] != first[field]:
                    raise Refused("Inconsistent statement")
            field = "instrument_id"
            if supported.get(row[field]) != row["kind"]:
                raise Refused("Unknown instrument")
            field = "source_row"
            if row[field] in identities:
                raise Refused("Duplicate row")
            identities.add(row[field])
            field = "units"
            if not amount(row[field], 8):
                raise Refused("Missing quantity")
            field = "basis_usd"
            if row[field] != "":
                if row["scope"] != "holdings":
                    raise Refused("Unexpected basis")
                amount(row[field])
            result.append(cast(StatementLine, {**row, "basis_usd": row["basis_usd"] or None}))
        except Refused as exc:
            raise Refused(f"Invalid statement line {line}, field {field}") from exc
    return {
        "statement_id": first["statement_id"],
        "scope": first["scope"],
        "as_of": first["as_of"],
        "rows": sorted(result, key=lambda x: x["source_row"]),
        "basis_gaps": sum(r["basis_usd"] is None and r["scope"] == "holdings" for r in result),
    }


def check_product(product: Product | None, scope: Scope):
    terms = scope["terms"]
    if (
        not product
        or product["id"] != scope["instrument"]
        or product["kind"] != "crypto"
        or product["capability"] != "recorded spot"
        or product["eligibility"] != "synthetic"
        or product["alias"] != terms["base"]
        or product["terms"] != terms
    ):
        raise Refused("Source or product capability changed")


def reference(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9:._-]{1,80}", value):
        raise Refused("Invalid native reference")
    return value


def check_scope(scope: Scope):
    terms = scope["terms"]
    if (
        scope["granularity"] != "individual"
        or terms["status"] != "online"
        or type(terms["revision"]) is not int
        or terms["revision"] <= 0
        or terms["quote"] != "USD"
        or not instant(scope["start"]) <= instant(scope["opening"]) <= instant(scope["end"])
    ):
        raise Refused("Unsupported query scope")
    if (
        scope["fixture"] != "observed-read-v1"
        or scope["instrument"] != "fixture:large-coin"
        or terms != recorded_pair(terms["revision"])
    ):
        raise Refused("Source or product capability changed")


def check_balance(balances: Cash):
    if set(balances) != set(Cash.__annotations__):
        raise Refused("Unsupported balance fields")
    amount(balances["cash"])
    amount(balances["units"], 8)
    amount(balances["held"])
    amount(balances["available"])


def check_positions(positions: Positions):
    # This reader supports funded spot only. Unsupported exposure stays a gap.
    if set(positions) != set(Positions.__annotations__):
        raise Discrepancy("Incomplete liability coverage", field="positions")
    if positions["unsupported"] != []:
        raise Discrepancy("Unsupported position", field="positions", status="unsupported")
    if positions["external_movements"] != []:
        raise Discrepancy("Unresolved movement", field="external_movements")
    for key in ("debt", "credit", "credit_used", "receivables", "unpaid_charges"):
        value = positions[key]
        if value is None or amount(value):
            raise Discrepancy(
                "Unverified or unsupported liability or balance",
                field=key,
                amount=value,
                asset="USD",
                status="unknown" if value is None else "unsupported",
            )


def commitments(prior: Spot | None, evidence: Evidence, purchases) -> Decimal:
    orders = evidence["orders"]
    holds = evidence["holds"]
    held = amount(evidence["balances"]["held"])
    total = Decimal(0)
    # Opening history can be partial. After a verified order observation we also
    # know exactly how much its fulfilled USD must have advanced, excluding fees.
    previous = prior["orders"] if prior else {}
    cutoff = instant(prior["as_of"]) if prior else None
    principal: dict[str, Decimal] = {}
    expected = {key: amount(old["filled"]) for key, old in previous.items()}
    for trade in purchases:
        order_id = trade["order"]
        paid = amount(trade["units"], 8) * amount(trade["price"])
        principal[order_id] = principal.get(order_id, Decimal(0)) + paid
        if order_id in expected and cutoff is not None and instant(trade["at"]) > cutoff:
            expected[order_id] += paid
    for key, value in holds.items():
        reference(key)
        amount(value)
        if key not in orders:
            raise Discrepancy(
                "Unresolved open commitment",
                order=key,
                amount=value,
                asset="USD",
                status="unresolved",
            )
    for key, order in orders.items():
        reference(key)
        if set(order) != set(Commitment.__annotations__):
            raise Discrepancy("Incomplete commitment", order=key, status="unknown")
        original = amount(order["original"])
        filled = amount(order["filled"])
        remaining = amount(order["remaining"])
        if (
            order["asset"] != "USD"
            or order["status"] != "open"
            or not remaining
            or original - filled != remaining
            or key not in holds
            or amount(holds[key]) != remaining
            or instant(order["confirmed_at"]) != instant(evidence["scope"]["end"])
        ):
            raise Discrepancy(
                "Unresolved open commitment",
                order=key,
                amount=order["remaining"],
                asset="USD",
                status="unverified",
            )
        known = principal.get(key, Decimal(0))
        if known > filled or (key in expected and expected[key] != filled):
            raise Discrepancy(
                "Fills disagree with reported fulfillment",
                order=key,
                asset="USD",
                amount=str(expected.get(key, known)),
                filled=order["filled"],
                status="disputed",
            )
        total += remaining
    for key, old in previous.items():
        if key not in orders:
            raise Discrepancy(
                "Unresolved open commitment",
                order=key,
                amount=old["remaining"],
                asset=old["asset"],
                confirmed_at=old["confirmed_at"],
                status="unresolved",
            )
    if total != held:
        raise Discrepancy(
            "Hold mismatch", amount=str(held), asset="USD", matched=str(total), status="unresolved"
        )
    return held


def validate_row(feed: Feed, row: dict, scope: Scope):
    reference(row["id"])
    if feed == "fees":
        reference(row["trade"])
        amount(row["amount"])
        if set(row) != set(Fee.__annotations__) or row["asset"] != "USD":
            raise Refused("Invalid fee entry")
        return
    if set(row) != set(Trade.__annotations__):
        raise Refused("Invalid trade fields")
    reference(row["order"])
    reference(row["fee_ref"])
    qty = amount(row["units"], 8)
    price = amount(row["price"])
    amount(row["fee"])
    when = instant(row["at"])
    if (
        not qty
        or not price
        or row["instrument"] != scope["instrument"]
        or row["fee_asset"] != "USD"
        or qty % amount(scope["terms"]["lot"], 8)
        or price % amount(scope["terms"]["tick"])
        or not instant(scope["start"]) <= when <= instant(scope["end"])
    ):
        raise Refused("Unsupported fill or time")


def chain(pages, feed: Feed, scope: Scope):
    """Return each reachable row with its first receipt, and the next request token."""
    pending = {p["cursor_in"]: p for p in pages}
    if len(pending) != len(pages) or len(pages) > 10:
        raise Refused("Invalid page chain")
    cursor: str | None = ""
    seen: set[str] = set()
    rows = []
    while cursor is not None and cursor in pending:
        page = pending.pop(cursor)
        seen.add(cursor)
        if not isinstance(page["facts"], list):
            raise Refused("Invalid page")
        for row in page["facts"]:
            validate_row(feed, row, scope)
            rows.append((row, page["received"].isoformat()))
        cursor = page["cursor_out"]
        if cursor is None:
            break
        if not isinstance(cursor, str) or not cursor or cursor in seen or len(seen) >= 10:
            raise Refused("Invalid page cursor")
    if pending:
        raise Refused("Unreachable page")
    return rows, cursor


def checkpoint(pages, feed: Feed, scope: Scope):
    original = [p for p in pages if not p["restart"]]
    restarted = [p for p in pages if p["restart"]]
    rows, cursor = chain(original, feed, scope)
    if restarted:
        if not original or cursor is None:
            raise Refused("Unexpected cursor restart")
        fresh, cursor = chain(restarted, feed, scope)
        replayed = [r for r, _ in fresh]
        if cursor is None and any(row not in replayed for row, _ in rows):
            raise Refused("Restart lost or contradicted earlier evidence")
        # Keep the first receipt. Reconciliation deduplicates native identities.
        rows.extend(fresh)
    return rows, cursor, bool(restarted)


def download(reader: AccountObservationReader, feed: Feed, scope: Scope, pages, save, clock):
    rows, cursor, restart = checkpoint(pages, feed, scope)
    while cursor is not None:
        try:
            page = reader.page(feed, cursor)
        except CursorExpired as exc:
            if restart or not cursor:
                raise Refused("Cursor restart exhausted") from exc
            restart = True
            cursor = ""
            continue
        record = {
            "cursor_in": cursor,
            "cursor_out": page["next"],
            "facts": page["rows"],
            "received": clock(),
            "restart": restart,
        }
        pages.append(record)
        rows, cursor, restart = checkpoint(pages, feed, scope)
        save(record)
    return rows


def reconcile(prior: Spot | None, evidence: Evidence, trades, fees) -> Spot:
    with localcontext() as ctx:
        ctx.prec = 40
        return _reconcile(prior, evidence, trades, fees)


def _reconcile(prior, evidence, trades, fees):
    scope = evidence["scope"]
    balances = evidence["balances"]
    positions = evidence["positions"]
    check_scope(scope)
    check_balance(balances)
    check_positions(positions)
    opening = instant(scope["opening"])
    end = instant(scope["end"])
    cutoff = instant(prior["as_of"]) if prior else opening
    if (
        not prior
        and end != opening
        or prior
        and (
            prior["instrument"] != scope["instrument"]
            or prior["account"] != scope["terms"]["account"]
            or prior["pair"] != scope["terms"]["pair"]
            or prior["opening"] != scope["opening"]
            or prior["history_start"] != scope["start"]
            or prior["fixture"] != scope["fixture"]
            or cutoff > end
            or cutoff < opening
        )
    ):
        raise Refused("Incompatible spot boundary")
    cash = amount((prior or balances)["cash"])
    units = amount((prior or balances)["units"], 8)
    history = list(prior["acquisitions"]) if prior else []
    fills = list(prior["fills"]) if prior else []
    known = {item["id"]: item for item in history + fills}
    aliases = {item["fee_ref"]: item["id"] for item in known.values()}
    movements: dict = {}
    for fee, _ in fees:
        if movements.setdefault(fee["id"], fee) != fee:
            raise Refused("Conflicting ledger reference")
    matched = set()
    for trade, observed in trades:
        key = trade["id"]
        ref = trade["fee_ref"]
        if aliases.setdefault(ref, key) != key or movements.get(ref) != {
            "id": ref,
            "trade": key,
            "amount": trade["fee"],
            "asset": trade["fee_asset"],
        }:
            raise Discrepancy("Conflicting fee alias", trade=key, fee=ref, status="disputed")
        matched.add(ref)
        if key in known:
            if known[key] != {**trade, "observed_at": known[key]["observed_at"]}:
                raise Discrepancy("Conflicting fill", trade=key, status="disputed")
            continue
        item = known[key] = {**trade, "observed_at": observed}
        when = instant(item["at"])
        if when <= opening:
            history.append(item)
        elif when <= cutoff:
            raise Refused("Unmatched earlier fill")
        else:
            fills.append(item)
            qty = amount(item["units"], 8)
            units += qty
            cash -= qty * amount(item["price"]) + amount(item["fee"])
    held = commitments(prior, evidence, known.values())
    if (
        matched != set(movements)
        or cash != amount(balances["cash"])
        or units != amount(balances["units"], 8)
        or cash - held != amount(balances["available"])
    ):
        raise Refused("Balances or ledger do not reconcile")
    return {
        "account": scope["terms"]["account"],
        "source_revision": scope["terms"]["revision"],
        "pair": scope["terms"]["pair"],
        "opening": scope["opening"],
        "currency": scope["terms"]["quote"],
        "instrument": scope["instrument"],
        "as_of": scope["end"],
        "history_start": scope["start"],
        "cash": money(cash),
        "held": money(held),
        "available": money(cash - held),
        "units": str(units),
        "orders": evidence["orders"],
        "liabilities": positions,
        "fills": fills,
        "acquisitions": history,
        "fees": money(sum((amount(f["fee"]) for f in fills), Decimal(0))),
        "basis_gap": "Opening acquisition history incomplete",
        "coverage": "Spot only",
        "fixture": scope["fixture"],
        "boundaries": {
            feed: scope["end"] for feed in ("trades", "fees", "balances", "orders", "positions")
        },
        "external_movements": positions["external_movements"],
        "acquisition_history": "partial",
        "unpaid_charges": positions["unpaid_charges"],
        "receivables": positions["receivables"],
        "mark": None,
    }
