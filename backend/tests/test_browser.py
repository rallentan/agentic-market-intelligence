import multiprocessing as mp
import ssl
import sys
import urllib.request
from contextlib import contextmanager

import pytest
import uvicorn
from gates import local_only
from playwright.sync_api import expect, sync_playwright

from ami.bootstrap.api import app_for
from ami.bootstrap.cluster import HOST, ROOT, free_port
from ami.bootstrap.runtime import tick
from ami.bootstrap.secrets_store import resolve
from ami.bootstrap.tls import pin


def run_server(env, port, ready):
    from datetime import timedelta

    sys.addaudithook(local_only)
    app = (
        app_for(env.api, port, lambda: env.now + timedelta(seconds=env.elapsed.value))
        if hasattr(env, "elapsed")
        else app_for(env.api, port)
    )
    config = uvicorn.Config(
        app,
        host=HOST,
        port=port,
        proxy_headers=False,
        access_log=False,
        ssl_certfile=str(env.home / "server.pem"),
        ssl_keyfile=str(env.home / "server.key"),
        ssl_keyfile_password=resolve(env.home, "tls"),
    )

    class Server(uvicorn.Server):
        async def startup(self, sockets=None):
            await super().startup(sockets)
            assert all(sock.getsockname()[0] == HOST for s in self.servers for sock in s.sockets)
            ready.set()

    Server(config).run()


@contextmanager
def server(env, port):
    ready = mp.Event()
    process = mp.Process(target=run_server, args=(env, port, ready))
    process.start()
    try:
        assert ready.wait(12)
        yield
    finally:
        # Simulate an abrupt web process loss, independent of the database.
        process.terminate()
        process.join(5)
        assert not process.is_alive()


def test_I01_T01_T04_T05_T06_T09(env):
    port = free_port()
    origin = f"https://{HOST}:{port}"
    tick(env.worker, env.now)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page(viewport={"width": 1240, "height": 920})
        page.set_default_timeout(7000)
        calls = []
        errors = []
        page.on("request", lambda request: calls.append(request.url))
        page.on("pageerror", lambda error: errors.append(error))

        def button(name):
            return page.get_by_role("button", name=name)

        status = page.get_by_role("status")
        with server(env, port):
            ctx = ssl.create_default_context(cafile=str(env.home / "server.pem"))
            with urllib.request.urlopen(origin, context=ctx) as check:
                assert check.status == 200
            page.goto(origin)
            page.get_by_label("Password", exact=True).fill(env.password)
            button("Sign in").click()
            expect(page.locator("strong")).to_have_text("$12,000.00")
            expect(status).to_contain_text("Manual stop clear")
            expect(page.locator(".asof")).to_contain_text("09:00:00 CST")
            expect(page.locator(".health")).to_contain_text("Current")
            assert env.password not in page.content()
            assert all(cookie["value"] not in page.content() for cookie in page.context.cookies())
            page.screenshot(path=ROOT / ".tools/dashboard.png", full_page=True)
            page.context.set_offline(True)
            expect(status).to_contain_text("Stop status unknown")
            page.context.set_offline(False)
            expect(status).to_contain_text("Manual stop clear")
            page.get_by_label("Paper book").select_option(label="Paper B")
            expect(page.locator("strong")).to_have_text("$500.00")
            page.evaluate("""() => {
                const send = window.fetch
                let first = true
                window.fetch = async (url, opts) => {
                    const res = await send(url, opts)
                    if (url.includes('/portfolio?') && first) {
                        first = false
                        await new Promise(resolve => window.resume = resolve)
                    }
                    if (url.endsWith('/control/stop') && res.ok) throw Error('lost ack')
                    return res
                }
            }""")
            page.get_by_label("Paper book").select_option(label="Paper A")
            for _ in range(100):
                if page.evaluate("typeof window.resume === 'function'"):
                    break
                page.wait_for_timeout(25)
            assert page.evaluate("typeof window.resume === 'function'")
            page.get_by_label("Paper book").select_option(label="Paper B")
            expect(page.locator("strong")).to_have_text("$500.00")
            page.evaluate("window.resume()")
            button("Stop automation").click()
            expect(page.get_by_role("alert")).to_contain_text("Connection interrupted")
            expect(status).to_contain_text("Stop status unknown")
            expect(page.locator("strong")).to_have_text("$500.00")
            page.goto("about:blank")
        with server(env, port):
            page.goto(origin)
            expect(status).to_contain_text("Generation 1")
            expect(status).to_contain_text("Automation stopped")
            expect(page.locator("strong")).to_have_text("$500.00")
            with env.admin.open() as db:
                assert db.execute("SELECT generation,stopped FROM control").fetchone() == {
                    "generation": 1,
                    "stopped": True,
                }
                assert (
                    db.execute(
                        "SELECT label FROM book JOIN owner_session ON book.id=book_id"
                    ).fetchone()["label"]
                    == "Paper B"
                )
            page.set_viewport_size({"width": 375, "height": 760})
            page.get_by_label("Paper book").select_option(label="Paper A")
            expect(page.locator("strong")).to_have_text("$12,000.00")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            button("Review release").click()
            button("Cancel").click()
            expect(status).to_contain_text("Automation stopped")
            button("Review release").click()
            page.get_by_role("dialog").get_by_text("Stop automation").press("Enter")
            expect(status).to_contain_text("Generation 2")
            button("Review release").click()
            button("Confirm release").click()
            expect(status).to_contain_text("Manual stop clear")
            button("Sign out").click()
            expect(button("Sign in")).to_be_visible()
            assert not errors and all(
                url.startswith(origin + "/") or url == "about:blank" for url in calls
            )
            browser.close()


def test_M4_M5_L2_chrome(env):
    from datetime import datetime, timedelta

    port = free_port()
    origin = f"https://{HOST}:{port}"
    now = datetime.fromisoformat("2026-11-01T06:30:00Z")
    tick(env.worker, now, lambda: now)
    now += timedelta(hours=1)
    tick(env.worker, now, lambda: now)
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page(viewport={"width": 568, "height": 260})
        page.set_default_timeout(8000)
        page.goto(origin)

        def btn(name):
            return page.get_by_role("button", name=name, exact=True)

        status = page.get_by_role("status")
        page.get_by_label("Password", exact=True).fill(env.password)
        btn("Sign in").click()
        expect(page.locator("strong")).to_have_text("$12,000.00")
        btn("Stop automation").click()
        expect(status).to_contain_text("Generation 1")
        btn("Review release").click()
        dialog = page.get_by_role("dialog")
        expect(btn("Cancel")).to_be_focused()
        page.keyboard.press("Tab")
        expect(btn("Confirm release")).to_be_focused()
        page.keyboard.press("Tab")
        expect(dialog.locator(".stop")).to_be_focused()
        page.keyboard.press("Escape")
        expect(btn("Review release")).to_be_focused()
        btn("Review release").click()
        expect(dialog.locator(".stop")).to_be_in_viewport(ratio=1)
        assert dialog.locator(".stop").evaluate("""b=>{const r=b.getBoundingClientRect()
          return b.contains(document.elementFromPoint(r.x+3,r.y+r.height/2))}""")
        dialog.locator(".stop").click()
        expect(status).to_contain_text("Generation 2")
        page.set_viewport_size({"width": 375, "height": 760})
        btn("Review release").click()
        expect(dialog).to_be_visible()
        page.route(
            "**/api/v1/control",
            lambda route: route.fulfill(status=503, json={"detail": "Stop status unknown"}),
        )
        expect(status).to_contain_text("Stop status unknown", timeout=12000)
        expect(dialog).to_have_count(0)
        page.unroute("**/api/v1/control")
        btn("Recheck").click()
        expect(status).to_contain_text("Generation 2")
        page.evaluate("""() => {
            const real=window.fetch
            window.fetch=async (url,opts)=>{
               const response=await real(url,opts)
               if(url.endsWith('/release-preview') && !window.resume){
                  await new Promise(resolve=>window.resume=resolve)
               }
               return response
            }
        }""")
        btn("Review release").click()
        for _ in range(200):
            if page.evaluate("!!window.resume"):
                break
            page.wait_for_timeout(25)
        assert page.evaluate("!!window.resume")
        btn("Stop automation").click()
        expect(status).to_contain_text("Generation 3")
        page.evaluate("window.resume()")
        page.evaluate(
            "new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))"
        )
        expect(dialog).to_have_count(0)
        expect(page.locator("footer")).to_contain_text("01:30:00 CDT")
        expect(page.locator("footer")).to_contain_text("01:30:00 CST")
        expect(page.locator("footer")).to_contain_text("UTC-05:00")
        expect(page.locator("footer")).to_contain_text("UTC-06:00")
        expect(page.locator("footer")).to_contain_text("Last success")
        expect(page.locator("footer")).to_contain_text("Control verified")

        # Preserve Chrome's TLS handling. Shorten only the response lifetime for this timer test.
        page.evaluate("""() => {
            const real = window.fetch
            window.fetch = async (url, opts) => {
                const response = await real(url, opts)
                if (!url.endsWith('/release-preview') || !response.ok) return response
                const data = await response.json()
                data.expires = new Date(Date.parse(data.verified_at)+2000).toISOString()
                return Response.json(data)
            }
        }""")
        btn("Review release").click()
        expect(dialog).to_be_visible()
        expect(page.get_by_role("alert")).to_contain_text("expired")
        expect(dialog).to_have_count(0)
        expect(status).to_contain_text("Generation 3")
        browser.close()


def test_L1_chrome_launcher_and_tls(env, monkeypatch):
    import os
    import subprocess
    from datetime import timedelta
    from pathlib import Path
    from tempfile import TemporaryDirectory

    import pytest
    from playwright.sync_api import Error

    from ami.bootstrap import tls

    port = free_port()
    origin = f"https://{HOST}:{port}"
    with (
        TemporaryDirectory(prefix="ami-chrome-") as directory,
        server(env, port),
        sync_playwright() as pw,
    ):
        home = Path(directory) / "AMI/fixture-v1"
        home.mkdir(parents=True)
        tls.issue(home)
        other = tls.pin(home)
        for flags in ([], ["--ignore-certificate-errors-spki-list=" + other]):
            browser = pw.chromium.launch(channel="chrome", args=flags)
            with pytest.raises(Error, match="ERR_CERT_AUTHORITY_INVALID"):
                browser.new_page().goto(origin, timeout=10000)
            browser.close()
        tls.issue(home)
        assert tls.pin(home) != other
        with monkeypatch.context() as m:
            m.setattr(tls, "utcnow", lambda: env.now + timedelta(days=5000))
            with pytest.raises(RuntimeError, match="expired"):
                tls.pin(home)
        (home / "server.pem").write_bytes((env.home / "server.pem").read_bytes())
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-File",
                ROOT / "scripts/Open.ps1",
                "-VerifyPort",
                str(port),
            ],
            env={**os.environ, "LOCALAPPDATA": directory},
            capture_output=True,
            timeout=45,
            check=True,
        )
        assert b"AMI" in result.stdout and b"Portfolio overview" in result.stdout
        assert list(home.glob("chrome-*/Default"))


@pytest.mark.parametrize("delayed", [False, True])
def test_R2_05_server_expiry(env, delayed):
    env.elapsed = mp.Value("i", 0)
    port = free_port()
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.goto(f"https://{HOST}:{port}/")

        def btn(label):
            return page.get_by_role("button", name=label, exact=True)

        page.get_by_label("Password", exact=True).fill(env.password)
        btn("Sign in").click()
        btn("Stop automation").click()
        expect(page.get_by_role("status")).to_contain_text("Generation 1")
        if delayed:
            page.evaluate("""() => {
                const send=window.fetch
                window.fetch=async (...args)=>{
                    const result=await send(...args)
                    if(args[0].endsWith("/release-preview") && !window.resume) {
                        window.expiry=(await result.clone().json()).expires
                        await new Promise(r=>window.resume=r)
                    }
                    return result
                }
            }""")
        dialog = page.get_by_role("dialog")
        with page.expect_response("**/api/v1/control/release-preview") as reply:
            btn("Review release").click()
        assert reply.value.ok
        if delayed:
            for _ in range(100):
                if page.evaluate("!!window.resume"):
                    break
                page.wait_for_timeout(25)
            expiry = page.evaluate("window.expiry")
        else:
            expect(dialog).to_be_visible()
            expiry = dialog.locator("time").get_attribute("datetime")
        assert expiry == "2026-12-22T15:02:00Z"
        env.elapsed.value = 120 if delayed else 121
        with page.expect_response("**/api/v1/control") as status:
            page.evaluate("window.dispatchEvent(new Event('online'))")
        expect(page.locator("footer")).to_contain_text("15:02:0")
        assert status.value.ok
        if delayed:
            page.evaluate("window.resume()")
            page.evaluate(
                "new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))"
            )
        expect(dialog).to_have_count(0, timeout=2000)
        expect(page.get_by_role("status")).to_contain_text("Generation 1")
        btn("Review release").click()
        btn("Confirm release").click()
        expect(page.get_by_role("status")).to_contain_text("Generation 2")
        browser.close()


def serve_until_requested(env, port, ready, shutdown):
    """Use the production web configuration with the test-owned cluster."""
    from contextlib import nullcontext
    from unittest.mock import patch

    from ami.bootstrap import main

    sys.addaudithook(local_only)
    original_start = uvicorn.Server.startup
    original_tick = uvicorn.Server.on_tick

    async def startup(self, sockets=None):
        await original_start(self, sockets)
        ready.set()

    async def tick_server(self, counter):
        return shutdown.is_set() or await original_tick(self, counter)

    with (
        patch.object(main, "HOME", env.home),
        patch.object(main, "PORT", port),
        patch.object(main, "running", return_value=nullcontext(env.api)),
        patch.object(uvicorn.Server, "startup", startup),
        patch.object(uvicorn.Server, "on_tick", tick_server),
    ):
        main.serve(web_only=True)


def test_R2_07_drain(env):
    import socket

    # A TCP peer that has not finished TLS keeps asyncio's listener open
    # even after all HTTP protocol handlers disappear.
    port = free_port()
    for attempt in range(2):
        ready, shutdown = mp.Event(), mp.Event()
        process = mp.Process(target=serve_until_requested, args=(env, port, ready, shutdown))
        process.start()
        try:
            assert ready.wait(12)
            with socket.create_connection((HOST, port)), sync_playwright() as pw:
                browser = pw.chromium.launch(
                    channel="chrome",
                    args=["--ignore-certificate-errors-spki-list=" + pin(env.home)],
                )
                page = browser.new_page()
                page.goto(f"https://{HOST}:{port}/")
                page.get_by_label("Password", exact=True).fill(env.password)
                page.get_by_role("button", name="Sign in", exact=True).click()
                expect(page.locator("strong")).to_have_text("$12,000.00")
                if attempt:
                    page.goto("about:blank")
                shutdown.set()
                process.join(10)
                assert process.exitcode == 0, "Web drain stalled with browser still open"
                browser.close()
        finally:
            shutdown.set()
            if process.is_alive():
                process.terminate()
                process.join(5)
            assert not process.is_alive()


def test_R3_catalog_outage(env):
    from test_integration import wait_for_lock

    port = free_port()
    origin = f"https://{HOST}:{port}/"
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        session = browser.new_context()
        first = session.new_page()
        first.goto(origin)
        first.get_by_label("Password", exact=True).fill(env.password)
        first.get_by_role("button", name="Sign in", exact=True).click()
        expect(first.locator("strong")).to_have_text("$12,000.00")
        first.close()
        page = session.new_page()
        page.set_viewport_size({"width": 375, "height": 620})
        status = page.get_by_role("status")
        stop = page.get_by_role("button", name="Stop automation")
        with env.admin.open() as db:
            db.execute("LOCK TABLE book IN ACCESS EXCLUSIVE MODE")
            for generation in (1, 2, 3):
                # Let each catalog request finish under the barrier. A previous
                # request cannot satisfy the next wait or race the retry button.
                with page.expect_response("**/api/v1/context") as catalog:
                    if generation == 1:
                        page.goto(origin)
                    elif generation == 2:
                        page.reload()
                    else:
                        page.evaluate("window.dispatchEvent(new Event('offline'))")
                        expect(status).to_contain_text("unknown")
                        page.evaluate("window.dispatchEvent(new Event('online'))")
                    wait_for_lock(env, "FROM book")
                    expect(stop).to_be_visible()
                    stop.press("Enter")
                    expect(status).to_contain_text(f"Generation {generation}")
                    expect(status).to_contain_text("Automation stopped")
                    expect(page.get_by_text("Review release")).to_have_count(0)
                    assert (
                        db.execute("""SELECT generation, stopped,
                        (SELECT count(*) FROM receipt) receipts,
                        (SELECT count(*) FROM audit WHERE event='stop') events FROM control""").fetchone()
                        == {
                            "generation": generation,
                            "stopped": True,
                            "receipts": generation,
                            "events": generation,
                        }
                    )
                assert catalog.value.status == 503
                expect(page.get_by_text("Portfolio unavailable", exact=True)).to_be_visible()
        page.get_by_role("button", name="Retry portfolio").click()
        expect(page.locator("strong")).to_have_text("$12,000.00")
        expect(page.get_by_text("Review release")).to_be_visible()
        browser.close()


def test_R3_initial_service_failure(env):
    port = free_port()
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.route(
            "**/api/v1/session", lambda r: r.fulfill(status=503, json={"detail": "Unavailable"})
        )
        page.goto(f"https://{HOST}:{port}/")
        expect(page.get_by_text("Stop status unknown", exact=False)).to_be_visible()
        expect(page.get_by_label("Password", exact=True)).to_have_count(0)
        page.unroute("**/api/v1/session")
        page.get_by_role("button", name="Retry session").click()
        expect(page.get_by_label("Password", exact=True)).to_be_visible()
        expect(page.locator(".stop")).to_have_count(0)
        browser.close()


def test_R3_reverse_delivery(env):
    """Hold a real successful status response across Stop and a newer poll."""
    port = free_port()
    env.elapsed = mp.Value("i", 0)
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.goto(f"https://{HOST}:{port}/")
        page.get_by_label("Password", exact=True).fill(env.password)
        page.get_by_role("button", name="Sign in", exact=True).click()
        status = page.get_by_role("status")
        expect(status).to_contain_text("Generation 0")
        expect(page.locator("strong")).to_have_text("$12,000.00")
        page.evaluate("""()=>{
            const send=window.fetch;
            window.polls=0;
            window.fetch=async(url,opts)=>{
                const result=await send(url,opts)
                if(url.endsWith('/control') && result.ok && ++window.polls===1){
                    const body=await result.json()
                    window.older=body.generation; document.body.dataset.held="yes"
                    await new Promise(r=>window.resume=r)
                    return Response.json(body)
                }
                return result
            }
            window.dispatchEvent(new Event("online"))
        }""")
        expect(page.locator("body")).to_have_attribute("data-held", "yes", timeout=7000)
        assert page.evaluate("window.older") == 0
        env.elapsed.value = 1
        page.get_by_role("button", name="Stop automation").press("Enter")
        expect(status).to_contain_text("Generation 1")
        env.elapsed.value = 2
        page.evaluate("window.dispatchEvent(new Event('online'))")
        expect(page.locator("footer")).to_contain_text("15:00:02")
        page.evaluate("window.resume()")
        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        expect(status).to_contain_text("Generation 1")
        expect(page.locator("footer")).to_contain_text("15:00:02")
        with env.admin.open() as db:
            assert db.execute("SELECT last_seen,release_blocked FROM owner_session").fetchone() == {
                "last_seen": env.now.replace(second=2),
                "release_blocked": False,
            }
        browser.close()


def test_R4_dashboard(env):
    port = free_port()
    env.elapsed = mp.Value("i", 0)
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )

        def login(page):
            page.goto(f"https://{HOST}:{port}/")
            page.get_by_label("Password", exact=True).fill(env.password)
            page.get_by_role("button", name="Sign in", exact=True).click()
            return page.get_by_role("status")

        page = browser.new_page()
        page.route(
            "**/portfolio?*",
            lambda r: r.fulfill(
                status=503, json={"detail": "Service unavailable. Stop status unknown"}
            ),
        )
        status = login(page)
        expect(page.get_by_text("Snapshot unavailable", exact=False).first).to_be_visible()

        def click(name):
            page.get_by_role("button", name=name, exact=True).click()

        click("Stop automation")
        expect(status).to_contain_text("Generation 1")
        page.evaluate("""()=>{
            const send=window.fetch
            window.hold=true
            window.fetch=async(url,opts)=>{
                const result=await send(url,opts)
                if(url.endsWith('/control') && window.hold){
                    const body=await result.json()
                    document.body.dataset.held=String(body.generation)
                    await new Promise(r=>window['resume'+body.generation]=r)
                    return Response.json(body)
                }
                if(url.endsWith('/control/stop') && window.lose && result.ok) throw Error('lost')
                return result
            }
            window.dispatchEvent(new Event('online'))
        }""")
        body = page.locator("body")
        expect(body).to_have_attribute("data-held", "1")
        other = browser.new_page()
        second = login(other)
        expect(second).to_contain_text("Generation 1")
        other.get_by_text("Review release").click()
        other.get_by_text("Confirm release").click()
        expect(second).to_contain_text("Generation 2")

        def unknown():
            expect(status).to_contain_text("Stop status unknown")
            expect(status).not_to_contain_text("Generation")
            expect(page.get_by_text("Review release")).to_have_count(0)
            expect(page.get_by_role("dialog")).to_have_count(0)
            expect(page.locator(".stop")).to_be_enabled()

        with page.expect_response("**/release-preview") as reply:
            click("Review release")
        assert reply.value.status == 409
        unknown()
        expect(body).to_have_attribute("data-held", "2", timeout=3000)
        page.evaluate("window.resume2()")
        expect(status).to_contain_text("Manual stop clear")
        expect(status).to_contain_text("Generation 2")
        click("Stop automation")
        expect(status).to_contain_text("Generation 3")
        page.evaluate("window.resume1()")
        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        expect(status).to_contain_text("Generation 3")
        expect(body).not_to_contain_text("Manual stop clear")
        page.route(
            "**/release-preview",
            lambda r: r.fulfill(status=503, json={"detail": "Review unavailable"}),
        )
        click("Review release")
        unknown()
        expect(body).to_have_attribute("data-held", "3", timeout=3000)
        page.evaluate("()=>{window.hold=false; window.lose=true; window.resume3()}")
        expect(status).to_contain_text("Generation 3")
        expect(body).not_to_contain_text("Review unavailable")
        click("Stop automation")
        unknown()
        expect(body).to_contain_text("Connection interrupted")
        click("Recheck")
        expect(status).to_contain_text("Generation 4")
        expect(body).not_to_contain_text("Connection interrupted")
        expect(body).to_contain_text("Snapshot unavailable")
        expect(body).not_to_contain_text("Stop status unknown")
        page.unroute("**/release-preview")
        env.elapsed.value = 600
        click("Review release")
        expect(body).to_contain_text("sign in again before reviewing")
        expect(page.get_by_text("Review release")).to_have_count(0)
        expect(status).to_contain_text("Generation 4")
        expect(page.locator(".stop")).to_be_enabled()
        browser.close()


def test_R4_incomplete_dashboard(env):
    port = free_port()
    tick(env.worker, env.now, lambda: env.now)
    with env.admin.open() as db:
        db.execute("DELETE FROM holding WHERE kind='etf'")
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.goto(f"https://{HOST}:{port}/")
        page.get_by_label("Password", exact=True).fill(env.password)
        page.get_by_role("button", name="Sign in", exact=True).click()
        expect(page.locator("strong")).to_have_text("Unavailable")
        body = page.locator("body")
        expect(body).to_contain_text("incomplete")
        expect(body).to_contain_text("Partially verified")
        expect(body).not_to_contain_text("Cash only")
        expect(page.locator(".count")).to_have_count(0)
        expect(body).to_contain_text("Example Coin")
        expect(body).to_contain_text("$3,000.00")
        expect(body).not_to_contain_text("$9,000.00")
        page.get_by_role("button", name="Stop automation").click()
        expect(page.get_by_role("status")).to_contain_text("Generation 1")
        page.get_by_label("Paper book").select_option(label="Paper B")
        expect(page.locator("strong")).to_have_text("$500.00")
        browser.close()


def test_R5_independent_feedback(env):
    env.elapsed = mp.Value("i", 0)
    tick(env.worker, env.now, lambda: env.now)
    port = free_port()
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.goto(f"https://{HOST}:{port}/")
        page.get_by_label("Password", exact=True).fill(env.password)
        page.get_by_role("button", name="Sign in", exact=True).click()
        body = page.locator("body")
        status = page.get_by_role("status")
        expect(page.locator(".health")).to_contain_text("Current")
        expect(status).to_contain_text("Manual stop clear")
        expect(page.locator("strong")).to_have_text("$12,000.00")

        def poll(path):
            with page.expect_response("**/api/v1/" + path) as reply:
                page.evaluate("window.dispatchEvent(new Event('online'))")
            return reply.value

        def verdict(expected):
            expect(status).to_contain_text(expected)
            for other in ("Manual stop clear", "Automation stopped", "Stop status unknown"):
                if other != expected:
                    expect(body).not_to_contain_text(other)

        with env.admin.open() as db:
            db.execute("LOCK TABLE pulse IN ACCESS EXCLUSIVE MODE")
            failure = poll("health")
            assert failure.status == 503
            expect(page.locator(".health")).to_contain_text("Unknown")
            verdict("Manual stop clear")
            assert failure.json() == {"detail": "Service unavailable"}
            expect(body).to_contain_text("Worker health unavailable")
            page.locator(".stop").press("Enter")
            expect(status).to_contain_text("Generation 1")
            verdict("Automation stopped")
            assert db.execute("SELECT stopped,generation FROM control").fetchone() == {
                "stopped": True,
                "generation": 1,
            }
            assert (
                db.execute("""SELECT count(*) FROM receipt r JOIN audit a ON r.id=a.reference
                WHERE r.generation=1 AND a.event='stop'""").fetchone()["count"]
                == 1
            )
            assert poll("health").status == 503
            verdict("Automation stopped")
            page.route(
                "**/portfolio?*",
                lambda r: r.fulfill(status=503, json={"detail": "Snapshot unavailable"}),
            )
            page.get_by_label("Paper book").select_option(label="Paper B")
            expect(body).to_contain_text("Snapshot unavailable")
            expect(body).to_contain_text("Worker health unavailable")
        assert poll("health").ok
        expect(page.locator(".health")).to_contain_text("Current")
        expect(body).not_to_contain_text("Worker health unavailable")
        expect(body).not_to_contain_text("Service unavailable")
        expect(body).to_contain_text("Snapshot unavailable")
        verdict("Automation stopped")
        with env.admin.open() as db:
            db.execute("LOCK TABLE control IN ACCESS EXCLUSIVE MODE")
            assert poll("control").status == 503
            verdict("Stop status unknown")
            expect(body).to_contain_text("Control request failed")
            expect(body).to_contain_text("Snapshot unavailable")
            expect(page.locator(".stop")).to_be_enabled()
        assert poll("control").ok
        verdict("Automation stopped")
        expect(body).not_to_contain_text("Control request failed")
        expect(body).not_to_contain_text("Service unavailable")
        expect(body).to_contain_text("Snapshot unavailable")
        page.unroute("**/portfolio?*")
        page.get_by_text("Retry portfolio").click()
        expect(page.locator("strong")).to_have_text("$500.00")
        expect(body).not_to_contain_text("Snapshot unavailable")
        browser.close()


def test_R5_holdings(env):
    port = free_port()
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.goto(f"https://{HOST}:{port}/")
        page.get_by_label("Password", exact=True).fill(env.password)
        page.get_by_role("button", name="Sign in", exact=True).click()
        body = page.locator("body")
        equity = page.locator("strong")
        book = page.get_by_label("Paper book")

        def cash_only():
            book.select_option(label="Paper B")
            expect(equity).to_have_text("$500.00")
            expect(body).to_contain_text("Cash only")
            expect(body).not_to_contain_text("Holdings unavailable")
            expect(body).not_to_contain_text("Partially verified")
            expect(page.locator(".count")).to_have_text("0")

        def incomplete():
            book.select_option(label="Paper A")
            expect(equity).to_have_text("Unavailable")
            expect(body).to_contain_text("$3,000.00")
            expect(body).not_to_contain_text("Cash only")
            expect(body).not_to_contain_text("No open holdings")
            expect(page.locator(".count, .legend")).to_have_count(0)

        expect(equity).to_have_text("$12,000.00")
        expect(page.locator(".count")).to_have_text("3")
        cash_only()
        with env.admin.open(True) as db:
            db.execute("CREATE TEMP TABLE original AS SELECT * FROM holding")
            db.execute("DELETE FROM holding")
            incomplete()
            expect(body).to_contain_text("Holdings unavailable")
            expect(page.locator("table")).to_have_count(0)
            cash_only()
            db.execute("INSERT INTO holding SELECT * FROM original")
            db.execute("UPDATE holding SET mark=NULL WHERE kind='etf'")
            incomplete()
            expect(body).to_contain_text("Partially verified")
            expect(body).to_contain_text("no verified mark")
            row = page.get_by_role("row").filter(has_text="Example Technology Fund")
            expect(row.get_by_text("20", exact=True)).to_be_visible()
            expect(row.get_by_text("Unavailable", exact=True)).to_have_count(2)
            cash_only()
            db.execute("UPDATE holding SET mark=150 WHERE kind='etf'")
        book.select_option(label="Paper A")
        expect(equity).to_have_text("$12,000.00")
        expect(page.locator(".count")).to_have_text("3")
        expect(body).not_to_contain_text("Partially verified")
        expect(body).not_to_contain_text("Cash only")
        browser.close()


def test_R5_preview_elapsed(env):
    env.elapsed = mp.Value("i", 0)
    port = free_port()
    with server(env, port), sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.goto(f"https://{HOST}:{port}/")
        page.get_by_label("Password", exact=True).fill(env.password)
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.locator(".stop").click()
        expect(page.get_by_role("status")).to_contain_text("Generation 1")
        # Simulate 80 s inside the request. The second reply adds a further 41 s
        # in transit. The actual issuance, expiry and HTTP headers come from AMI.
        page.evaluate("""()=>{
            let shift=0;
            const clock=performance.now.bind(performance), send=window.fetch;
            performance.now=()=>clock()+shift;
            window.fetch=async (...args)=>{
                const response=await send(...args);
                if(!args[0].endsWith("/release-preview") || !response.ok) return response;
                const data=await response.json();
                data.verified_at=new Date(Date.parse(data.verified_at)+80000).toISOString();
                shift+=shift===0?80000:121000;
                return Response.json(data,{headers:response.headers});
            }
        }""")
        review = page.get_by_text("Review release")
        review.click()
        expect(page.get_by_role("dialog")).to_be_visible()
        page.get_by_text("Cancel").click()
        review.click()
        expect(page.get_by_text("Release preview expired.", exact=False)).to_be_visible()
        expect(page.get_by_role("dialog")).to_have_count(0)
        expect(page.get_by_role("status")).to_contain_text("Generation 1")
        browser.close()


def test_I02_T02_T05_T07_T09(env):
    from ami.bootstrap.refresh import run_refresh

    port = free_port()
    with sync_playwright() as pw, server(env, port):
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        page.set_default_timeout(12000)
        origin = f"https://{HOST}:{port}"
        calls = []
        page.on("request", lambda req: calls.append(req.url))
        page.goto(origin)
        page.get_by_label("Password", exact=True).fill(env.password)

        def click(name):
            page.get_by_role("button", name=name, exact=True).click()

        click("Sign in")
        pick = page.get_by_label("Paper book")
        pick.select_option(label="Synthetic observation")
        panel = page.locator(".sources")
        expect(panel).to_contain_text("No verified spot")

        def refresh(name):
            with page.expect_response(lambda r: r.url.endswith("/account/refresh")) as r:
                click(name)
            assert r.value.ok
            run_refresh(env.worker)

        refresh("Refresh spot")
        expect(panel).to_contain_text("2800.00", timeout=12000)
        click("Preview statement")
        expect(panel).to_contain_text("2 missing acquisition costs")
        click("Confirm import")
        expect(panel).to_contain_text("Statement confirmed")
        page.get_by_label("Recording").select_option("interrupt")
        refresh("Refresh spot")
        expect(panel).to_contain_text("previous verified spot", timeout=12000)
        click("Stop automation")
        expect(page.get_by_role("status")).to_contain_text("Automation stopped")
        refresh("Resume refresh")
        expect(panel).to_contain_text("2749.90", timeout=12000)
        pick.select_option(label="Paper A")
        expect(page.locator("strong")).to_have_text("$12,000.00")
        expect(panel).to_have_count(0)
        assert all(u.startswith(origin + "/") for u in calls)
        browser.close()


def test_I02_R1_consent_and_stop(env, signed):
    from test_integration import account, enqueue, observed, process

    ctx = observed(signed)
    env.elapsed = mp.Value("i", 0)
    port = free_port()
    with sync_playwright() as pw, server(env, port):
        browser = pw.chromium.launch(
            channel="chrome", args=["--ignore-certificate-errors-spki-list=" + pin(env.home)]
        )
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.set_default_timeout(12000)
        page.goto(f"https://{HOST}:{port}")

        def press(label):
            page.get_by_role("button", name=label, exact=True).press("Enter")

        page.get_by_label("Password", exact=True).fill(env.password)
        press("Sign in")
        page.get_by_label("Paper book").select_option(label="Synthetic observation")
        panel = page.locator(".sources")
        confirm = page.get_by_role("button", name="Confirm import")
        expect(panel).to_contain_text("No verified spot")
        press("Preview statement")
        expect(confirm).to_be_enabled()
        enqueue(signed, ctx)
        process(env)
        expect(panel).to_contain_text("2800.00", timeout=12000)
        expect(confirm).to_have_count(0)
        expect(panel).to_contain_text("superseded")
        panel.locator("summary").click()
        expect(panel).to_contain_text("Eligibility synthetic")
        expect(panel).to_contain_text("Route disabled")
        page.evaluate("""() => {
            const original=window.fetch;
            window.arrived=new Promise(resolve=>{window.received=resolve});
            window.fetch=async (...args)=>{
                const response=await original(...args);
                if(String(args[0]).endsWith('/account/import-preview')){
                    window.fetch=original;
                    await new Promise(resolve=>{window.deliver=resolve; window.received()});
                }
                return response;
            };
        }""")
        press("Preview statement")
        page.evaluate("window.arrived")
        enqueue(signed, ctx)
        process(env)
        expect(panel).to_contain_text("2749.90", timeout=12000)
        page.evaluate("window.deliver()")
        expect(panel).to_contain_text("superseded")
        expect(confirm).to_have_count(0)
        press("Preview statement")
        expect(confirm).to_be_enabled()
        env.elapsed.value = 120
        expect(panel).to_contain_text("expired", timeout=12000)
        expect(confirm).to_have_count(0)
        assert not account(signed, ctx)["statements"]
        press("Preview statement")
        press("Confirm import")
        expect(panel).to_contain_text("Statement confirmed")
        expect(panel).to_contain_text("Published")
        with env.admin.open() as db:
            db.execute(
                """UPDATE observed_revision SET evidence=jsonb_set(evidence,'{as_of}','"20261221T150000-0600"') WHERE scope='statement'"""
            )
        expect(panel).to_contain_text("Unverified timestamp", timeout=12000)
        assert not errors
        with env.admin.open() as db:
            db.execute(
                """UPDATE observed_revision SET evidence=jsonb_set(evidence,'{rows}','null') WHERE scope='statement'"""
            )
        expect(panel).to_contain_text("Reselect the book", timeout=12000)
        press("Stop automation")
        expect(page.get_by_role("status")).to_contain_text("Automation stopped")
        with env.admin.open() as db:
            assert (
                db.execute("SELECT generation FROM control_history").fetchone()["generation"] == 1
            )
        browser.close()
