import getpass
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from shutil import copytree

import uvicorn
from psycopg import sql

from ami.shared import Refused, utcnow

from .api import app_for
from .cluster import HOST, connection, initialize, install, running
from .migrate import VERSION, migrate
from .recovery import drill
from .runtime import transaction, worker
from .secrets_store import ROLES, create, resolve, save
from .tls import issue, pin

HOME = Path(os.environ["LOCALAPPDATA"]) / "AMI" / "fixture-v1"
PORT = 8443


def setup():
    if HOME.exists():
        raise FileExistsError("Installation already exists. Do not reseed.")
    if not sys.stdin.isatty():
        raise RuntimeError("Use an interactive terminal")
    password = getpass.getpass("New AMI password (12-256 characters): ")
    if not 12 <= len(password) <= 256 or password != getpass.getpass("Confirm: "):
        raise ValueError("Password length or confirmation invalid")
    stage = private_stage(HOME, "install-")
    initialize(stage)
    issue(stage)
    with running(stage) as admin:
        install(stage, admin, password, utcnow())
    # Windows rename refuses a destination created by another initializer.
    stage.rename(HOME)


def private_stage(home, prefix):
    home.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=prefix, dir=home.parent))
    user = subprocess.check_output(["whoami"], text=True).strip()
    subprocess.run(
        ["icacls", str(stage), "/inheritance:r", "/grant:r", user + ":(OI)(CI)F"], check=True
    )
    return stage


def stage_upgrade(home):
    """Upgrade a supported stopped revision only on a private sibling."""
    pid = home / "data/postmaster.pid"
    legacy = (home / "postgres").is_file()
    protected = (home / "postgres.dpapi").is_file()
    if pid.exists() or (home / "shutdown.pending").exists() or legacy == protected:
        raise RuntimeError("Expected a supported stopped installation")
    stage = private_stage(home, "upgrade-")
    copytree(home / "data", stage / "data")
    if pid.exists():
        raise RuntimeError("Source started during upgrade")
    save(
        stage,
        "postgres",
        (home / "postgres").read_text(encoding="ascii") if legacy else resolve(home, "postgres"),
    )
    issue(stage)
    with running(stage) as admin, admin.open() as db:
        revisions = db.execute("SELECT version FROM schema_revision").fetchall()
        if len(revisions) != 1 or revisions[0]["version"] not in (
            (1,) if legacy else range(2, VERSION)
        ):
            raise RuntimeError("Expected a supported older revision")
        migrate(db, None, utcnow())
        for role in ROLES:
            db.execute(
                sql.SQL("ALTER ROLE {} PASSWORD {}").format(
                    sql.Identifier(role), sql.Literal(create(stage, role))
                )
            )
    print(drill(stage))
    return stage


def serve(web_only=False):
    pin(HOME)
    with running(HOME, "ami_api") as api:
        with api.open() as db:
            if not db.execute(
                "SELECT 1 FROM schema_revision WHERE version=%s", (VERSION,)
            ).fetchone():
                raise RuntimeError("Unsupported installation")
        try:
            with transaction(api, utcnow) as w:
                w.policy.state()
        except Refused:
            web_only = True
            print("Stop status unknown. Worker withheld. Check recovery evidence.")
        child = None
        stop = None
        if not web_only:
            stop = mp.Event()
            child = mp.Process(target=worker, args=(connection(HOME, api.port, "ami_worker"), stop))
            child.start()
        try:
            config = uvicorn.Config(
                app_for(api, PORT),
                host=HOST,
                port=PORT,
                proxy_headers=False,
                access_log=False,
                timeout_graceful_shutdown=4,
                ssl_certfile=str(HOME / "server.pem"),
                ssl_keyfile=str(HOME / "server.key"),
                ssl_keyfile_password=resolve(HOME, "tls"),
            )

            class Server(uvicorn.Server):
                async def shutdown(self, sockets=None):
                    if stop is not None:
                        stop.set()
                    await super().shutdown(sockets)

            Server(config).run()
        finally:
            if child is not None and stop is not None:
                stop.set()
                child.join(10)
                if child.is_alive():
                    child.terminate()
                    child.join(5)
                    if child.is_alive():
                        raise RuntimeError("Worker exit unconfirmed. Keep AMI offline.")


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["init"]:
            setup()
        case ["start"]:
            serve()
        case ["web"]:
            serve(True)
        case ["pin"]:
            print(pin(HOME))
        case ["drill"]:
            print(drill(HOME))
        case ["stage-upgrade"]:
            print(stage_upgrade(HOME))
        case ["renew"]:
            issue(HOME)
        case _:
            raise SystemExit("Expected init, start, web, pin, drill, stage-upgrade or renew")
