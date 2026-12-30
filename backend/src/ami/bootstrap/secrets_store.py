"""User-scoped Windows DPAPI. Only fixture secrets have a resolver."""

import ctypes as ct
from pathlib import Path
from secrets import token_urlsafe

ROLES = ("postgres", "ami_api", "ami_worker")


class Blob(ct.Structure):
    _fields_ = [("length", ct.c_uint32), ("data", ct.c_void_p)]


def _transform(raw: bytes, *, protect: bool) -> bytes:
    buf = ct.create_string_buffer(raw)
    source = Blob(len(raw), ct.addressof(buf))
    result = Blob()
    api = ct.windll.crypt32
    transform = api.CryptProtectData if protect else api.CryptUnprotectData
    # CRYPTPROTECT_UI_FORBIDDEN. Never opt into machine-wide decryption.
    if not transform(ct.byref(source), None, None, None, None, 1, ct.byref(result)):
        raise ct.WinError()
    try:
        return ct.string_at(result.data, result.length)
    finally:
        ct.windll.kernel32.LocalFree(ct.c_void_p(result.data))


def _path(home: Path, name: str) -> Path:
    if name not in (*ROLES, "tls"):
        raise ValueError("Unsupported fixture secret")
    return home / (name + ".dpapi")


def save(home: Path, name: str, secret: str) -> None:
    path = _path(home, name)
    path.write_bytes(_transform(secret.encode("ascii"), protect=True))


def create(home: Path, name: str) -> str:
    secret = token_urlsafe(40)
    save(home, name, secret)
    return secret


def resolve(home: Path, name: str) -> str:
    return _transform(_path(home, name).read_bytes(), protect=False).decode("ascii")
