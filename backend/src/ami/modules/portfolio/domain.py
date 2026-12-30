import re
from collections import Counter
from decimal import Decimal, localcontext

from ami.shared import Refused

NAMES = {
    "fixture:protected-share": "Example Semiconductor",
    "fixture:tech-fund": "Example Technology Fund",
    "fixture:large-coin": "Example Coin",
}


def amount(value: str, scale: int = 2) -> Decimal:
    if not isinstance(value, str) or not re.fullmatch(
        rf"[0-9]{{1,12}}(?:\.[0-9]{{1,{scale}}})?", value
    ):
        raise Refused("Invalid fixture decimal")
    return Decimal(value)


def money(value: Decimal | None) -> str | None:
    return None if value is None else format(value, ".2f")


def project(snapshot: dict, holdings: list[dict], expected=None) -> dict:
    with localcontext() as ctx:
        # 20 significant quantity digits times 14 price digits, plus room to sum.
        ctx.prec = 40
        reason = None
        if expected is not None:
            kinds = {instrument: kind for instrument, kind, *_ in expected}
            counts = Counter(row["instrument"] for row in holdings)
            # Only unique, recognized lines are independently attributable.
            reliable = [
                row
                for row in holdings
                if counts[row["instrument"]] == 1 and kinds.get(row["instrument"]) == row["kind"]
            ]
            if len(reliable) != len(kinds) or len(reliable) != len(holdings):
                reason = "Snapshot incomplete. Holdings do not match this fixture revision."
            holdings = reliable
        return _project(snapshot, holdings, reason)


def _project(snapshot, holdings, reason):
    invested = Decimal(0)
    lines = []
    for item in holdings:
        mark = item["mark"]
        value = None if mark is None else item["units"] * mark
        if value is None:
            reason = reason or "A holding has no verified mark."
        else:
            invested += value
        lines.append(
            {
                "instrument": item["instrument"],
                "name": NAMES[item["instrument"]],
                "kind": item["kind"],
                "units": str(item["units"]),
                "mark": money(mark),
                "value": money(value),
            }
        )
    return {
        "snapshot_id": snapshot["id"],
        "book_id": snapshot["book_id"],
        "source": snapshot["source"],
        "as_of": snapshot["as_of"],
        "currency": "USD",
        "lines": lines,
        "cash": money(snapshot["cash"]),
        "committed": money(snapshot["committed"]),
        "debt": money(snapshot["debt"]),
        "invested": money(invested) if reason is None else None,
        "equity": money(invested + snapshot["cash"] - snapshot["debt"]) if reason is None else None,
        "reason": reason,
    }
