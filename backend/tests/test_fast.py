"""I01 architecture gates. No direct peer imports are needed yet."""

import ast
import re
from decimal import Decimal
from graphlib import CycleError, TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path

import pytest

from ami.modules.portfolio.domain import money


def imports(tree, package):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (item.name for item in node.names)
        if isinstance(node, ast.ImportFrom):
            root = resolve_name("." * node.level + (node.module or ""), package)
            yield from (root + "." + item.name for item in node.names)


LAYERS = {
    "domain": {"domain"},
    "public": set(),
    "application": {"public", "domain", "application"},
    "infrastructure": {"public", "domain", "application", "infrastructure"},
    "presentation": {"public", "application", "presentation"},
}
VALUES = {"typing", "collections", "uuid", "datetime", "dataclasses", "decimal", "re"}
GENERATORS = {"uuid1", "uuid4", "uuid6", "uuid7", "uuid8", "getnode"}
VOLATILE = GENERATORS | {"now", "utcnow", "today"}


DATABASE_METHODS = {"execute", "executemany", "copy", "callproc", "executescript"}
DRIVERS = {"psycopg", "psycopg2", "sqlite3", "asyncpg", "sqlalchemy"}


def bindings(tree):
    """Simple single assignments only. Ambiguous SQL requires review."""
    values = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
        elif isinstance(node, ast.AnnAssign):
            target = node.target
        else:
            continue
        if isinstance(target, ast.Name):
            values[target.id] = None if target.id in values else node.value
    return values


def check_zone(call, names):
    target = call.func
    if isinstance(target, ast.Name):
        target = names.get(target.id)
    if isinstance(target, ast.Attribute) and target.attr == "astimezone":
        zone = next((k.value for k in call.keywords if k.arg == "tz"), None)
        if call.args:
            zone = call.args[-1]
        assert zone is not None and not (isinstance(zone, ast.Constant) and zone.value is None), (
            "Supply an explicit time zone"
        )


def boundaries(sources):
    edges = {}
    for path, code in sources.items():
        tree = ast.parse(code)
        parts = path.split(".")
        area = parts[1]
        layer = parts[3] if area == "modules" and len(parts) > 3 else None
        pure = layer in ("public", "domain")
        no_storage = area == "workflows" or layer in {
            "domain",
            "public",
            "application",
            "presentation",
        }
        assigned = bindings(tree)
        # Shared supplies the system clock. Like pure layers it imports only ID values.
        forbidden = VOLATILE if pure else GENERATORS if area == "shared" else set()
        if layer and layer != "__init__":
            assert layer in LAYERS, path
        for target in imports(tree, path.rpartition(".")[0]):
            names = target.split(".")
            root = names[0]
            if forbidden:
                assert names[-1] not in forbidden | {"*"}, target
            if no_storage:
                assert root not in DRIVERS, target
            if root != "ami":
                if pure or area in ("shared", "workflows") or layer == "application":
                    assert root in VALUES, target
                assert root not in {
                    "urllib",
                    "http",
                    "httpx",
                    "httpx2",
                    "requests",
                    "aiohttp",
                    "ftplib",
                    "smtplib",
                    "websockets",
                    "importlib",
                }, target
                if root == "socket":
                    assert path == "ami.bootstrap.cluster"
                continue
            assert parts[-1] != "__init__" and area != "shared", target
            if area == "bootstrap":
                continue
            if target.startswith("ami.shared."):
                assert target in {"ami.shared.Refused", "ami.shared.Clock"}, target
                continue
            assert names[:2] == ["ami", "modules"] and len(names) >= 4, target
            peer, dependency = names[2:4]
            if area == "workflows":
                assert dependency == "public", target
            elif peer == parts[2]:
                assert dependency in LAYERS[layer], target
            else:
                assert layer == "application" and dependency == "public", target
                edges.setdefault(parts[2], set()).add(peer)
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                assert node.id not in {"__import__", "eval", "exec"}, path
                if pure:
                    assert node.id not in {
                        "open",
                        "input",
                        "print",
                        "__builtins__",
                        "getattr",
                        "globals",
                        "vars",
                    }, path
            if pure and isinstance(node, ast.Call):
                check_zone(node, assigned)
            if isinstance(node, ast.Attribute):
                if no_storage:
                    assert node.attr not in DATABASE_METHODS, path
                assert node.attr not in forbidden, path
    list(TopologicalSorter(edges).static_order())
    assert all(owner == "portfolio" and peers == {"market_data"} for owner, peers in edges.items())


def test_ARCH1_ARCH2():
    src = Path("src")
    boundaries(
        {
            ".".join(p.relative_to(src).with_suffix("").parts): p.read_text()
            for p in src.rglob("*.py")
        }
    )
    with pytest.raises(AssertionError):
        boundaries({"ami.modules.a.application": "from ..b.infrastructure import bad"})
    with pytest.raises(CycleError):
        boundaries(
            {
                "ami.modules.a.application": "import ami.modules.b.public",
                "ami.modules.b.application": "import ami.modules.a.public",
            }
        )
    with pytest.raises(AssertionError):
        boundaries({"ami.modules.a.domain": "import fastapi"})


TABLE = r'(?:(?:"public"|public)\s*\.\s*)?"?(\w+)"?'


def owners(scripts):
    result = {}
    for script in scripts:
        owner = None
        for item in re.finditer(
            r"^-- owner: (\w+)$|\bcreate\s+table\s+" + TABLE, script, re.IGNORECASE | re.MULTILINE
        ):
            if item[1]:
                owner = item[1]
            else:
                table = item[2].lower()
                assert (
                    owner in {"policy", "identity", "portfolio", "operations", "market_data"}
                    and table not in result
                ), table
                result[table] = owner
    return result


def write_targets(statement):
    """Only simple literal DML is supported. Unknown write forms require review."""
    sql = " ".join(statement.lower().split())
    sql = sql.replace("for update", "").replace("do update set", "")
    assert not re.search(
        r"\b(merge|alter table|drop table|create table)\b|^(copy|grant|revoke|call)\b", sql
    ), sql
    for match in re.finditer(r"\b(insert|update|delete|truncate)\b", sql):
        assert "/*" not in sql and "--" not in sql, sql
        rest = sql[match.start() :]
        prefix = re.match(r"(insert into|update|delete from|truncate(?: table)?) ", rest)
        assert prefix, sql
        rest = rest[prefix.end() :]
        while True:
            item = re.match(r"(?:only )?" + TABLE + r"(?:\s*\*)?\s*(,)?", rest)
            assert item and not rest[item.end() :].startswith("."), sql
            yield item[1]
            if not item[2]:
                break
            assert match[1] == "truncate", sql
            rest = rest[item.end() :].lstrip()


def writes(path, code, tables):
    parts = path.split(".")
    tree = ast.parse(code)
    names = bindings(tree)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        target = node.func
        if isinstance(target, ast.Name):
            target = names.get(target.id)
        if not isinstance(target, ast.Attribute) or target.attr not in DATABASE_METHODS:
            continue
        assert target.attr in {"execute", "executemany"} and node.args, "Review database operation"
        query = node.args[0]
        if isinstance(query, ast.Name):
            query = names.get(query.id)
        if isinstance(query, ast.Call) and isinstance(query.func, ast.Attribute):
            if path == "ami.bootstrap.migrate" and query.func.attr == "read_text":
                continue  # Numbered migrations reviewed with the schema owner map.
            if (
                path in {"ami.bootstrap.main", "ami.bootstrap.cluster"}
                and query.func.attr == "format"
            ):
                continue  # Provisioning and rotation of local roles.
        assert isinstance(query, ast.Constant) and isinstance(query.value, str), (
            "Review nonliteral SQL"
        )
        statement = query.value
        assert ";" not in statement.rstrip().removesuffix(";"), "Review multiple statements"
        assert not re.search(r"\bselect\b.*\binto\b", statement, re.IGNORECASE | re.DOTALL), (
            "Review SELECT INTO"
        )
        assert statement in {
            "SHOW data_directory",
            "SET TRANSACTION READ ONLY",
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY",
        } or re.match(r"\s*(select|insert|update|delete|truncate)\b", statement, re.IGNORECASE), (
            "Review unsupported SQL form"
        )
        for table in write_targets(statement):
            if path == "ami.bootstrap.migrate":
                assert table in {"owner_account", "schema_revision", "control", "audit"}
            else:
                assert parts[:2] == ["ami", "modules"] and tables.get(table) == parts[2], (
                    path,
                    table,
                )


def test_ARCH3_owners():
    tables = owners(p.read_text() for p in sorted(Path("migrations").glob("*.sql")))
    for file in Path("src/ami").rglob("*.py"):
        writes(".".join(file.relative_to("src").with_suffix("").parts), file.read_text(), tables)


def test_ARCH4_precision():
    assert money(Decimal(3000)) == "3000.00"
    assert money(Decimal(0)) == "0.00"
    assert money(None) is None


def test_ARCH7_workflows():
    files = [Path("tests/test_" + n + ".py") for n in ("integration", "browser")]
    required = Path("tests/required.txt").read_text(encoding="utf-8-sig").splitlines()
    for iteration in ("I01", "I02"):
        cases = {
            part
            for f in files
            for node in ast.parse(f.read_text()).body
            if isinstance(node, ast.FunctionDef)
            and node.name.startswith(f"test_{iteration}_")
            and any(line.split("[")[0] == f"{f.as_posix()}::{node.name}" for line in required)
            for part in node.name.split("_")
        }
        assert all(f"T{i:02}" in cases for i in range(1, 10)), iteration


@pytest.mark.parametrize(
    ("module", "statement"),
    [
        ("modules.a.application", "from .infrastructure import Adapter"),
        ("modules.a.infrastructure", "from ami import modules"),
        ("modules.a.domain.rules", "import fastapi"),
        ("modules.a.domain", "from datetime import datetime as d; d.now()"),
        ("modules.a.domain", "from ami.shared import utcnow as clock; clock()"),
        ("modules.a.domain", "import ami.shared as shared; shared.utcnow()"),
        ("modules.a.__init__", "from .infrastructure import Adapter"),
        ("modules.a.infrastructure", "from urllib.request import urlopen"),
        ("workflows", "from ami.modules.a.hidden.public import Adapter"),
    ],
)
def test_M8_layers(module, statement):
    with pytest.raises(AssertionError):
        boundaries({"ami." + module: statement})


def test_M8_sql():
    tables = owners(["-- owner: policy\ncreate table control(id int);"])
    for code in [
        "update\n control set id=2",
        'DELETE FROM "public"."control"',
        "INSERT INTO public.control VALUES (1)",
    ]:
        with pytest.raises(AssertionError):
            writes("ami.modules.identity.infrastructure", "db.execute(" + repr(code) + ")", tables)
    with pytest.raises(AssertionError):
        owners(["create table orphan (x int)"])


def test_M8_outcome_and_egress():
    from gates import local_only, missing

    assert missing({"auth", "stop"}, {"auth"}, set()) == {"stop"}
    assert missing({"auth", "stop"}, {"auth", "stop"}, {"auth"}) == {"auth"}
    with pytest.raises(ValueError):
        missing(set(), set(), set())
    local_only("socket.connect", (None, ("127.0.0.1", 5432)))
    with pytest.raises(AssertionError):
        local_only("socket.connect", (None, ("192.0.2.1", 1234)))
    with pytest.raises(AssertionError):
        local_only("socket.getaddrinfo", ("external.invalid", 443))


@pytest.mark.parametrize(
    "layer,source",
    [
        ("presentation", "from .infrastructure import Repository"),
        ("presentation.views", "from ..infrastructure import Repository as R"),
        ("domain", "open('settings.txt')"),
        ("domain.rules", "read = open; read('file')"),
    ],
)
def test_R2_08_layers(layer, source):
    with pytest.raises(AssertionError):
        boundaries({"ami.modules.a." + layer: source})
    boundaries({"ami.modules.a.presentation": "from .public import Result"})


@pytest.mark.parametrize(
    "statement",
    [
        "TRUNCATE job, control",
        'truncate table public.job,\n "public"."control" restart identity',
        "TRUNCATE ONLY job, ONLY control CASCADE",
    ],
)
def test_R2_08_ownership(statement):
    check = "ami.modules.operations.infrastructure"
    tables = {"job": "operations", "audit": "operations", "control": "policy"}
    with pytest.raises(AssertionError):
        writes(check, "db.execute(" + repr(statement) + ")", tables)
    writes(check, "db.execute(" + repr("TRUNCATE ONLY job, ONLY audit") + ")", tables)


@pytest.mark.parametrize(
    "path,allowed,forbidden",
    [
        (
            "workflows.books.refresh",
            "from ...modules.policy.public import Scope as S",
            "from ...modules.policy.infrastructure import Repository as R",
        ),
        (
            "modules.a.infrastructure.reader",
            "from ..domain import amount as parse",
            "from ..presentation import page as view",
        ),
        (
            "modules.a.application.use",
            "from ..public import Context",
            "from ..presentation import Login",
        ),
        (
            "modules.a.presentation.panel",
            "from ..application import select",
            "from ..domain import decide",
        ),
        (
            "modules.a.domain.rules",
            "from uuid import UUID as ID; ID(int=7)",
            "from uuid import uuid7 as fresh; fresh()",
        ),
        ("modules.a.domain", "import uuid; uuid.UUID(int=1)", "import uuid as ids; ids.uuid6()"),
        (
            "modules.a.domain",
            "def read(now): return now",
            "from datetime import datetime as d; getattr(d,'now')()",
        ),
        (
            "modules.a.domain",
            "from datetime import datetime as d; d(2020,1,1)",
            "from datetime import datetime as d; clock=d.now; clock()",
        ),
        ("modules.a.infrastructure", "import psycopg", "import httpx2 as client"),
        ("shared.ids", "from uuid import UUID", "from ami.modules.policy.public import Scope"),
        ("shared", "from uuid import UUID", "from uuid import uuid4 as generate"),
        (
            "modules.a.application.__init__",
            "from typing import Protocol",
            "from ..infrastructure import Repository as Repo",
        ),
    ],
)
def test_R3_layers(path, allowed, forbidden):
    boundaries({"ami." + path: allowed})
    with pytest.raises(AssertionError):
        boundaries({"ami." + path: forbidden})


@pytest.mark.parametrize(
    "foreign",
    [
        "MERGE INTO control USING job ON false WHEN MATCHED THEN DELETE",
        "COPY public.control FROM STDIN",
        "UPDATE /* change */ control SET stopped=true",
        "DELETE FROM ONLY public.control",
        "WITH j AS (DELETE FROM job RETURNING id) INSERT INTO public.control SELECT * FROM j",
        'TRUNCATE job, public."control"',
        "ALTER TABLE control DROP COLUMN stopped",
        "UPDATE other.job SET attempts=1",
    ],
)
def test_R3_writers(foreign):
    tables = {"job": "operations", "audit": "operations", "control": "policy"}
    module = "ami.modules.operations.infrastructure"
    writes(module, "db.execute(" + repr('UPDATE ONLY "public".job SET attempts=1') + ")", tables)
    with pytest.raises(AssertionError):
        writes(module, "db.execute(" + repr(foreign) + ")", tables)


def test_R3_sql_scope():
    tables = {"job": "operations", "control": "policy"}
    path = "ami.modules.operations.infrastructure"
    writes(path, 'db.execute("UPDATE job SET attempts=1")', tables)
    for source in [
        "db.execute(statement)",
        'db.execute(f"UPDATE {table} SET x=1")',
        'db.execute("SELECT * INTO control FROM job")',
        'db.execute("SELECT 1; COPY control FROM STDIN")',
    ]:
        with pytest.raises(AssertionError):
            writes(path, source, tables)


def test_R3_inventory():
    from gates import missing

    cases = Path("tests/required.txt").read_text(encoding="utf-8-sig").splitlines()
    assert len(set(cases)) == len(cases) >= 150
    for prefix in (
        "tests/test_browser.py::",
        "tests/test_integration.py::",
        "tests/test_fast.py::",
    ):
        required = {c for c in cases if c.startswith(prefix)}
        assert any("test_R3_" in c for c in required)
        assert missing(required, required, set()) == set()
        omitted = next(iter(required))
        assert missing(required, required - {omitted}, set()) == {omitted}
        assert missing(required, required, {omitted}) == {omitted}


@pytest.mark.parametrize(
    "path,approved,violation",
    [
        (
            "ami.workflows.read",
            "from ami.modules.policy.public import Reader\nreader.state()",
            "db.execute('SELECT * FROM control')",
        ),
        (
            "ami.modules.policy.presentation",
            "from .public import Reader",
            "import psycopg as driver",
        ),
        (
            "ami.modules.policy.presentation",
            "reader.state()",
            "cursor.execute('SELECT generation FROM control')",
        ),
        ("ami.modules.policy.domain", "value.astimezone(zone)", "value.astimezone()"),
        (
            "ami.modules.policy.domain",
            "convert=value.astimezone\nconvert(tz=zone)",
            "convert=value.astimezone\nconvert(None)",
        ),
    ],
)
def test_R4_layers(path, approved, violation):
    boundaries({path: approved, "ami.modules.policy.infrastructure": "import psycopg"})
    with pytest.raises(AssertionError):
        boundaries({path: violation})


def test_R4_sql_context():
    tables = {"control": "policy", "job": "operations"}
    path = "ami.modules.operations.infrastructure"
    writes(
        path,
        'message = "Please update your records"\n# delete from control\nraise ValueError(message)',
        tables,
    )
    writes("ami.modules.policy.domain", 'message = "Please update your records"', tables)
    writes(path, 'sql = "UPDATE job SET attempts=2"\ndb.execute(sql)', tables)
    for source in [
        'db.execute("UPDATE control SET stopped=true")',
        'query="UPDATE control SET stopped=true"\ndb.execute(query)',
        'run=db.execute\nrun("UPDATE control SET stopped=true")',
        'db.execute("MERGE INTO control")',
        "db.execute(runtime_query)",
    ]:
        with pytest.raises(AssertionError):
            writes(path, source, tables)


@pytest.mark.parametrize("change", ["duplicate", "unexpected", "substitute", "wrong kind"])
def test_R4_fixture_membership(change):
    from ami.modules.portfolio.infrastructure import OPENING, Repository

    rows = [
        {"instrument": i, "kind": k, "units": Decimal(u), "mark": Decimal(m)}
        for i, k, u, m in OPENING
    ]
    snap = {
        "id": 1,
        "book_id": 2,
        "source": "opening-v1",
        "as_of": None,
        "cash": Decimal(3000),
        "committed": Decimal(0),
        "debt": Decimal(0),
    }
    repo = Repository(None)
    repo.raw = lambda book: (snap, rows)
    assert repo.read(2)["equity"] == "12000.00"
    if change == "duplicate":
        rows.append(rows[1])
    elif change == "unexpected":
        rows.append(dict(rows[1], instrument="fixture:extra"))
    elif change == "substitute":
        rows[1]["instrument"] = "fixture:other"
    else:
        rows[1]["kind"] = "stock"
    result = repo.read(2)
    assert result["equity"] is result["invested"] is None
    assert "incomplete" in result["reason"].lower()
    assert result["cash"] == "3000.00"
    assert {r["instrument"] for r in result["lines"]} >= {
        "fixture:protected-share",
        "fixture:large-coin",
    }


def test_I02_T01_recording_boundary():
    from ami.modules.portfolio.infrastructure import RecordedKraken
    from ami.shared import Refused

    for scenario in ("missing", "unknown", "excess", "paid"):
        reader = RecordedKraken(False, scenario, lambda: 1)
        with pytest.raises(Refused):
            reader.inspect()
        with pytest.raises(Refused):
            reader.read("AddOrder")
        assert reader.calls == ["GetApiKeyInfo"]
    reader = RecordedKraken(False, "rate", lambda: 1)
    with pytest.raises(Refused):
        reader.read("TradesHistory")
    assert reader.calls == ["TradesHistory"] * 3
    assert reader.backoff_seconds == [1, 2]


def test_I02_R1_recorded_protocol():
    from datetime import UTC, datetime
    from itertools import count

    from ami.modules.portfolio.application import download
    from ami.modules.portfolio.infrastructure import RecordedKraken
    from ami.shared import Refused

    def clock():
        return datetime(2026, 12, 22, tzinfo=UTC)

    class Recording(RecordedKraken):
        def exchange(self, request):
            response = super().exchange(request)
            if request["operation"] == "TradesHistory":
                data = response["result"]
                if case == "malformed":
                    del data["rows"]
                if case == "empty":
                    data["rows"] = []
                if request["params"]["cursor"] and (
                    case == "twice"
                    or case in ("once", "changed")
                    and self.calls.count("TradesHistory") == 2
                ):
                    return {"error": ["cursor expired"]}
                if case == "changed" and self.calls.count("TradesHistory") == 3:
                    data["rows"][0]["price"] = "99.00"
            return response

    for case in ("provider", "malformed", "cursor", "twice", "changed", "once", "empty"):
        reader = Recording(True, case, count(1).__next__)
        scope = reader.inspect()
        saved = []

        if case in ("empty", "once"):
            rows = download(reader, "trades", scope, [], saved.append, clock)
            if case == "empty":
                assert rows == []
            else:
                assert {r["id"] for r, _ in rows} == {"T0", "T1", "T2"}
                assert [p["restart"] for p in saved] == [False, True, True]
                history = reader.requests[3:]
                assert [r["params"]["cursor"] for r in history] == ["", "second", "", "second"]
                for r in history:
                    assert r["method"] == "POST" and r["path"] == "/0/private/TradesHistory"
                    assert r["params"] == {
                        "start": scope["start"],
                        "end": scope["end"],
                        "cursor": r["params"]["cursor"],
                        "with_cursor": True,
                        "consolidate_taker": False,
                    }
        else:
            with pytest.raises(
                Refused,
                match={
                    "provider": "Provider error",
                    "malformed": "Invalid history",
                    "cursor": "Invalid page cursor",
                    "twice": "exhausted",
                    "changed": "contradicted",
                }[case],
            ):
                download(reader, "trades", scope, [], saved.append, clock)
            assert (
                len(saved)
                == {"provider": 0, "malformed": 0, "cursor": 1, "twice": 2, "changed": 2}[case]
            )
        assert (
            reader.requests[2]["method"] == "GET"
            and reader.requests[2]["path"] == "/0/public/AssetPairs"
        )
        assert all(r["origin"] == "https://api.kraken.com" for r in reader.requests)
        assert [r["nonce"] for r in reader.requests] == list(range(1, len(reader.requests) + 1))
