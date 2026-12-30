from datetime import datetime, timedelta

from ami.shared import Refused


def release_deadline(
    authenticated: datetime, expires: datetime, now: datetime, last_seen: datetime, blocked: bool
) -> datetime:
    recent_until = min(authenticated + timedelta(minutes=10), expires)
    if blocked or not authenticated <= last_seen <= now < recent_until:
        raise Refused("Sign out and sign in again before reviewing a release", 403)
    return min(now + timedelta(minutes=2), recent_until)
