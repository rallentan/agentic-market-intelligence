"""Shared acceptance checks for the test runner and the spawned web process."""


def local_only(event, args):
    if event in {"socket.connect", "socket.sendto", "socket.getaddrinfo", "socket.gethostbyname"}:
        host = args[0] if event.startswith("socket.get") else args[-1]
        if isinstance(host, tuple):
            host = host[0]
        if host not in ("127.0.0.1", "::1", "localhost", None):
            raise AssertionError("Only local test traffic is permitted")


def missing(required, passed, skipped):
    if not required:
        raise ValueError("Required test inventory empty")
    return (required - passed) | skipped
