from datetime import datetime, timedelta


def deadline(authenticated: datetime) -> datetime:
    return authenticated + timedelta(hours=8)


def valid(authenticated: datetime, expires: datetime, now: datetime) -> bool:
    return authenticated <= now < min(expires, deadline(authenticated))
