"""Private, loopback-only PostgreSQL. Never uses an existing system cluster."""

import os
import shutil
import socket
import subprocess
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

from .secrets_store import ROLES, create, resolve

ROOT = Path(__file__).resolve().parents[4]
BIN = ROOT / "frontend/node_modules/@embedded-postgres/windows-x64/native/bin"
HOST = "127.0.0.1"


def free_port():
    with socket.socket() as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


@dataclass(frozen=True)
class Connection:
    port: int
    user: str
    password: str = field(repr=False)
    name: str = "postgres"
    data: Path | None = None

    def open(self, autocommit=False):
        if any(
            os.environ.get(k)
            for k in ("PGHOSTADDR", "PGHOST", "PGSERVICE", "PGSERVICEFILE", "PGPORT")
        ):
            raise RuntimeError("Remove inherited PostgreSQL routing settings before using AMI")
        db = psycopg.connect(
            hostaddr=HOST,
            host=HOST,
            port=self.port,
            dbname=self.name,
            user=self.user,
            password=self.password,
            connect_timeout=3,
            sslmode="disable",
            require_auth="scram-sha-256",
            options="-c statement_timeout=5000 -c lock_timeout=2000 -c timezone=UTC",
            autocommit=autocommit,
            row_factory=dict_row,
        )
        try:
            if (
                db.info.hostaddr != HOST
                or db.info.port != self.port
                or db.info.dbname != self.name
                or db.info.user != self.user
            ):
                raise RuntimeError("Unexpected database endpoint")
            if self.user == "postgres":
                row = db.execute("SHOW data_directory").fetchone()
                if not row:
                    raise RuntimeError("Unknown cluster directory")
                actual = Path(row["data_directory"])
                if self.data is None or actual.resolve() != self.data.resolve():
                    raise RuntimeError("Unexpected cluster directory")
                if not autocommit:
                    db.rollback()
            return db
        except BaseException:
            db.close()
            raise


def initialize(home: Path):
    if any(home.iterdir()):
        raise RuntimeError("Expected a new, empty installation directory")
    for role in ROLES:
        create(home, role)
    # initdb requires a filename. This transient file inherits the private directory ACL.
    with tempfile.NamedTemporaryFile(dir=home, delete_on_close=False) as pw:
        pw.write(resolve(home, "postgres").encode("ascii"))
        pw.close()
        subprocess.run(
            [
                BIN / "initdb.exe",
                "-D",
                home / "data",
                "-U",
                "postgres",
                "-A",
                "scram-sha-256",
                "--pwfile",
                pw.name,
                "--locale=C",
                "-E",
                "UTF8",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )


def connection(home: Path, port: int, user: str):
    if user not in ROLES:
        raise ValueError("Unsupported database role")
    return Connection(port, user, resolve(home, user), data=home / "data")


@contextmanager
def disposable(parent=None):
    home = Path(tempfile.mkdtemp(dir=parent, prefix="ami-isolated-"))
    try:
        yield home
        if any(home.rglob("shutdown.pending")) or any(home.rglob("postmaster.pid")):
            raise RuntimeError("Unconfirmed shutdown in disposable cluster")
    finally:
        if any(home.rglob("shutdown.pending")) or any(home.rglob("postmaster.pid")):
            print(f"Unconfirmed shutdown. Preserving isolated cluster at {home}", flush=True)
        else:
            shutil.rmtree(home)


@contextmanager
def running(home: Path, role="postgres"):
    pending = home / "shutdown.pending"
    if (home / "data/postmaster.pid").exists() or pending.exists():
        raise RuntimeError("Check the prior server and shutdown state before starting")
    port = free_port()
    ctl: list[str | Path] = [BIN / "pg_ctl.exe", "-D", home / "data", "-w", "-t", "25"]
    pending.touch(exist_ok=False)
    subprocess.run(
        [
            *ctl,
            "-l",
            home / "server.log",
            "-o",
            f"-h {HOST} -p {port} -c log_min_error_statement=panic -c log_statement=none",
            "start",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    try:
        yield connection(home, port, role)
    finally:
        subprocess.run(
            [*ctl[:-1], "120", "-m", "fast", "stop"], check=True, stdout=subprocess.DEVNULL
        )
        status = subprocess.run([*ctl[:3], "status"], check=False, stdout=subprocess.DEVNULL)
        if status.returncode != 3 or (home / "data/postmaster.pid").exists():
            raise RuntimeError("PostgreSQL exit unconfirmed. Preserve the cluster.")
        pending.unlink()


def install(home, admin, password, now):
    from .migrate import migrate

    with admin.open() as db:
        for role in ("ami_api", "ami_worker"):
            db.execute(
                sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                    sql.Identifier(role), sql.Literal(resolve(home, role))
                )
            )
        migrate(db, password, now)
