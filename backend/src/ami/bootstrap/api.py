from collections import deque
from threading import Lock
from time import monotonic
from typing import Literal, TypedDict
from uuid import UUID

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, SecretStr

from ami.modules.operations.public import Health
from ami.modules.policy.public import Preview, State
from ami.shared import Clock, Refused, utcnow
from ami.workflows import Context, ControlResult, Portfolio

from .account import mount_account
from .cluster import HOST, ROOT, Connection
from .runtime import Queries, command, sign_in, switch_book

COOKIE = "__Host-ami"
API = "/api/v1"


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Login(Body):
    password: SecretStr = Field(max_length=256)


class Switch(Body):
    book_id: UUID
    version: int


class Stop(Body):
    command_id: UUID


class Release(Stop):
    preview_id: UUID
    confirm: Literal["release"]


class SessionInfo(TypedDict):
    csrf: str


class Revocation(TypedDict):
    revoked: bool


class ErrorBody(TypedDict):
    detail: str


def reject(reason: str, status: int):
    return JSONResponse(ErrorBody(detail=reason), status_code=status)


def app_for(config: Connection, port: int, clock: Clock = utcnow):
    app = FastAPI(openapi_url=None, debug=False)
    host = f"{HOST}:{port}"
    attempts: deque[float] = deque()
    guard = Lock()

    @app.exception_handler(Refused)
    async def refused(request, exc):
        return reject(exc.reason, exc.status)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        if request.url.path == API + "/account/import-preview":
            location = exc.errors()[0]["loc"]
            if len(location) >= 4 and location[1] == "rows" and isinstance(location[2], int):
                from .account import Row

                field = location[3] if location[3] in Row.model_fields else "unknown"
                return reject(f"Invalid statement line {location[2] + 2}, field {field}", 422)
        return reject("Invalid request", 422)

    @app.middleware("http")
    async def boundary(request: Request, call_next):
        h = request.headers
        if request.url.scheme != "https" or h.get("host") != host:
            return reject("Local HTTPS required", 403)
        if request.method != "GET" and (
            h.get("origin") != "https://" + host or not h.get("x-ami-csrf")
        ):
            return reject("Origin or token missing", 403)
        try:
            response = await call_next(request)
        except Exception:  # noqa: BLE001 - report unavailability without disclosing underlying errors
            response = reject("Service unavailable", 503)
        response.headers.update(
            {
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
                "Referrer-Policy": "no-referrer",
            }
        )
        return response

    def queries(req):
        return Queries(config, clock, req.cookies.get(COOKIE, ""))

    def authenticated(req, execute):
        return command(
            config, clock, req.cookies.get(COOKIE, ""), req.headers["x-ami-csrf"], execute
        )

    @app.get(API + "/session", response_model=SessionInfo)
    def session(request: Request):
        return queries(request).session()

    @app.post(API + "/session", response_model=Context)
    def login(data: Login, request: Request, response: Response):
        if request.headers["x-ami-csrf"] != "login":
            raise Refused("Invalid login request", 403)
        with guard:
            now = monotonic()
            while attempts and attempts[0] < now - 60:
                attempts.popleft()
            if len(attempts) >= 8:
                raise Refused("Too many attempts. Wait one minute.", 429)
            attempts.append(now)
        raw, result = sign_in(
            config, clock, data.password.get_secret_value(), request.cookies.get(COOKIE, "")
        )
        response.set_cookie(COOKIE, raw, secure=True, httponly=True, samesite="strict", path="/")
        return result

    @app.delete(API + "/session", response_model=Revocation)
    def logout(request: Request, response: Response, data: Body | None = None):
        def revoke(w, s):
            w.identity.revoke(s.token)
            w.records.audit("sign-out", s.book_id, w.evidence(s))

        authenticated(request, revoke)
        response.delete_cookie(COOKIE, secure=True, httponly=True, samesite="strict")
        return {"revoked": True}

    @app.get(API + "/context", response_model=Context)
    def context(request: Request):
        return queries(request).context(request.headers.get("x-ami-observations") == "fixture")

    @app.post(API + "/context/book", response_model=Context)
    def switch(data: Switch, request: Request):
        return switch_book(
            config,
            clock,
            request.cookies.get(COOKIE, ""),
            request.headers["x-ami-csrf"],
            data.book_id,
            data.version,
            request.headers.get("x-ami-observations") == "fixture",
        )

    @app.get(API + "/portfolio", response_model=Portfolio)
    def portfolio(request: Request, book_id: UUID | None = None, snapshot_id: UUID | None = None):
        return queries(request).portfolio(book_id, snapshot_id)

    @app.get(API + "/health", response_model=Health)
    def health(request: Request):
        return queries(request).health()

    @app.get(API + "/control", response_model=State)
    def control(request: Request):
        return queries(request).control()

    def apply_control(request, command_id, preview_id=None):
        result, observed = authenticated(request, lambda w, s: w.control(s, command_id, preview_id))
        return {
            "receipt": result["receipt"],
            "current": {**result["current"], "verified_at": observed},
        }

    @app.post(API + "/control/stop", response_model=ControlResult)
    def stop(data: Stop, request: Request):
        return apply_control(request, data.command_id)

    @app.post(API + "/control/release-preview", response_model=Preview)
    def preview(request: Request, response: Response, data: Body | None = None):
        terms, observed = authenticated(request, lambda w, s: w.policy.prepare(w.scope(s)))
        # Policy checked the locked state at issuance. Preserve that instant separately
        # so a browser can bound elapsed time without changing the v1 response body.
        response.headers["X-AMI-Preview-Issued"] = terms["verified_at"].isoformat()
        return {**terms, "verified_at": observed}

    @app.post(API + "/control/release", response_model=ControlResult)
    def release(data: Release, request: Request):
        return apply_control(request, data.command_id, data.preview_id)

    mount_account(app, API, queries, clock)
    app.mount("/", StaticFiles(directory=ROOT / "frontend/dist", html=True))
    return app
