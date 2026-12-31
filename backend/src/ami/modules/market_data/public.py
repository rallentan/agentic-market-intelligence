from typing import Protocol, TypedDict


class Pair(TypedDict):
    pair: str
    base: str
    quote: str
    lot: str
    tick: str
    status: str
    account: str
    revision: int


def recorded_pair(revision: int) -> Pair:
    """Stable terms of observed-read-v1, independent of today's catalogue status."""
    return {
        "pair": "COINUSD",
        "base": "COIN",
        "quote": "USD",
        "lot": "0.00000001",
        "tick": "0.01",
        "status": "online",
        "account": "synthetic-spot",
        "revision": revision,
    }


class Product(TypedDict):
    id: str
    kind: str
    alias: str
    capability: str
    eligibility: str
    pricing: str
    route: str
    terms: Pair | None


class Catalogue(Protocol):
    def products(self) -> list[Product]: ...
    def hold(self, key: str) -> Product | None: ...
