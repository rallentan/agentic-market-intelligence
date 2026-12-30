import os
import secrets
import sys
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from gates import local_only, missing
from psycopg import sql

from ami.bootstrap.api import app_for
from ami.bootstrap.cluster import connection, disposable, initialize, install, running
from ami.bootstrap.tls import issue

ORIGIN = "https://127.0.0.1:8443"
START = datetime.fromisoformat("2026-12-22T15:00:00Z")


@pytest.fixture(scope="session")
def cluster():
    with disposable() as home:
        initialize(home)
        issue(home)
        pw = secrets.token_urlsafe()
        with running(home) as admin:
            install(home, admin, pw, START)
            yield home, admin, pw


@pytest.fixture
def env(cluster):
    home, admin, password = cluster
    name = "test_" + uuid4().hex
    with admin.open(True) as db:
        db.execute(sql.SQL("CREATE DATABASE {} TEMPLATE postgres").format(sql.Identifier(name)))

    def role(user):
        return replace(connection(home, admin.port, user), name=name)

    yield SimpleNamespace(
        home=home,
        password=password,
        admin=role("postgres"),
        api=role("ami_api"),
        worker=role("ami_worker"),
        now=START,
    )
    with admin.open(True) as db:
        db.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


@pytest.fixture
def client(env):
    app = app_for(env.api, 8443, lambda: env.now)
    with TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN}) as client:
        yield client


@pytest.fixture
def signed(env, client, request):
    if hasattr(request, "param"):
        env.now = datetime.fromisoformat(request.param)
    r = client.post(
        "/api/v1/session", headers={"X-AMI-CSRF": "login"}, json={"password": env.password}
    )
    assert r.status_code == 200, r.text
    client.headers["X-AMI-CSRF"] = r.json()["csrf"]
    return client


passed = set()
skipped = set()


def pytest_configure(config):
    sys.addaudithook(local_only)


def pytest_runtest_logreport(report):
    if report.skipped or hasattr(report, "wasxfail"):
        skipped.add(report.nodeid)
    elif report.when == "call" and report.passed:
        passed.add(report.nodeid)


def pytest_sessionfinish(session, exitstatus):
    suite = os.environ.get("AMI_CHECK_SUITE")
    if not suite:
        return
    prefix = "tests/" if suite == "All" else f"tests/test_{suite.lower()}.py::"
    required = {
        line
        for line in Path("tests/required.txt").read_text(encoding="utf-8-sig").splitlines()
        if line.startswith(prefix)
    }
    incomplete = missing(required, passed, skipped) | (passed - required)
    if incomplete:
        session.config.get_terminal_writer().line(
            "Missing, skipped or unregistered evidence: " + ", ".join(sorted(incomplete))
        )
        if not exitstatus:
            session.exitstatus = pytest.ExitCode.TESTS_FAILED
