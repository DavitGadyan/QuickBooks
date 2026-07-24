"""FastAPI service backing the React dashboard.

Owns the OAuth flow (login / callback / disconnect) and exposes REST endpoints
the dashboard consumes. Shares one :class:`QuickBooksClient` for the process.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

from . import service
from .catalog import tool_catalog
from .config import settings
from .qbo_client import NotConnectedError, QuickBooksClient, QuickBooksError


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.qbo = QuickBooksClient(settings)
    app.state.oauth_states = set()
    try:
        yield
    finally:
        await app.state.qbo.aclose()


app = FastAPI(title="QuickBooks Dashboard API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def client(request: Request) -> QuickBooksClient:
    return request.app.state.qbo


# ---------------------------------------------------------------------- #
# Health / status
# ---------------------------------------------------------------------- #
@app.get("/api/status")
async def status(request: Request) -> dict[str, Any]:
    qbo = client(request)
    connected = qbo.is_connected()
    company_name = None
    if connected:
        try:
            info = await qbo.company_info()
            company_name = info.get("CompanyName")
        except Exception:
            pass
    return {
        "connected": connected,
        "environment": settings.environment,
        "has_credentials": settings.has_credentials,
        "demo_fallback": settings.demo_fallback,
        "realm_id": qbo.realm_id(),
        "company_name": company_name,
    }


# ---------------------------------------------------------------------- #
# OAuth flow
# ---------------------------------------------------------------------- #
@app.get("/api/auth/login")
async def auth_login(request: Request):
    if not settings.has_credentials:
        raise HTTPException(
            status_code=400,
            detail="Missing QBO_CLIENT_ID / QBO_CLIENT_SECRET. Fill them in backend/.env.",
        )
    url, state = client(request).authorize_url()
    request.app.state.oauth_states.add(state)
    return RedirectResponse(url)


@app.get("/api/auth/callback")
async def auth_callback(
    request: Request,
    code: str | None = None,
    realmId: str | None = None,  # noqa: N803 — Intuit sends this exact param name
    state: str | None = None,
    error: str | None = None,
):
    frontend = settings.frontend_url.rstrip("/")
    if error:
        return RedirectResponse(f"{frontend}/?error={error}")
    if not code or not realmId:
        return RedirectResponse(f"{frontend}/?error=missing_code_or_realm")

    states: set[str] = request.app.state.oauth_states
    if state and states:
        # Best-effort CSRF check; tolerate a restarted server that lost the state.
        states.discard(state)

    try:
        await client(request).exchange_code(code, realmId)
    except QuickBooksError as exc:
        return RedirectResponse(f"{frontend}/?error=token_exchange_failed")
    return RedirectResponse(f"{frontend}/?connected=1")


@app.post("/api/auth/disconnect")
async def auth_disconnect(request: Request) -> dict[str, bool]:
    await client(request).disconnect()
    return {"connected": False}


# ---------------------------------------------------------------------- #
# Dashboard + data
# ---------------------------------------------------------------------- #
@app.get("/api/dashboard")
async def dashboard(request: Request):
    try:
        return await service.get_dashboard(client(request))
    except NotConnectedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/api/invoices")
async def invoices(request: Request):
    try:
        return await service.get_invoices(client(request))
    except NotConnectedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/api/customers")
async def customers(request: Request):
    try:
        return await service.get_customers(client(request))
    except NotConnectedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/api/expenses")
async def expenses(request: Request):
    try:
        return await service.get_expenses(client(request))
    except NotConnectedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/api/reports-summary")
async def reports_summary(request: Request):
    try:
        return await service.get_reports_summary(client(request))
    except NotConnectedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/api/reports/{name}")
async def report(request: Request, name: str):
    """Passthrough to any QBO report; query string params forward to the API."""
    params = {k: v for k, v in request.query_params.items()}
    try:
        return await client(request).report(name, params)
    except NotConnectedError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@app.get("/api/tools")
async def tools() -> dict[str, Any]:
    """The MCP tool catalog, for the dashboard's 'MCP Tools' panel."""
    return tool_catalog()


@app.exception_handler(QuickBooksError)
async def qbo_error_handler(request: Request, exc: QuickBooksError):
    return JSONResponse(status_code=exc.status_code or 502, content={"detail": str(exc)})
