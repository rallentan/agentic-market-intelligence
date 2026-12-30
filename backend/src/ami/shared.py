from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime


def utcnow() -> datetime:
    return datetime.now(UTC)


type Clock = Callable[[], datetime]


@dataclass
class Refused(Exception):
    reason: str
    status: int = 409
