"""Async QuickBooks Online API client.

Shared by the FastAPI service and the MCP server. Handles the OAuth2
authorization-code flow, token persistence + automatic refresh, and thin
wrappers over the v3 REST API (entities, query, reports).

Design notes
------------
* One long-lived ``httpx.AsyncClient`` per ``QuickBooksClient`` instance.
* Access tokens are refreshed lazily, just-in-time, and on a 401.
* Refresh tokens rotate — we persist the newest token set after every refresh.
"""

from __future__ import annotations

import base64
import secrets
import time
from typing import Any, Optional
from urllib.parse import urlencode

import httpx

from .config import Settings, settings as default_settings
from .tokens import TokenSet, TokenStore


class QuickBooksError(Exception):
    """Generic QBO API error (non-2xx response)."""

    def __init__(self, message: str, status_code: int | None = None, payload: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class NotConnectedError(QuickBooksError):
    """Raised when no valid tokens exist — the user must run the OAuth flow."""


class QuickBooksClient:
    def __init__(self, settings: Settings = default_settings):
        self.settings = settings
        self.store = TokenStore(settings.tokens_path)
        self._http = httpx.AsyncClient(timeout=30.0)

    async def aclose(self) -> None:
        await self._http.aclose()

    # ------------------------------------------------------------------ #
    # OAuth 2.0
    # ------------------------------------------------------------------ #
    def authorize_url(self, state: Optional[str] = None) -> tuple[str, str]:
        """Build the Intuit consent URL. Returns ``(url, state)``."""
        state = state or secrets.token_urlsafe(24)
        params = {
            "client_id": self.settings.client_id,
            "response_type": "code",
            "scope": self.settings.scopes,
            "redirect_uri": self.settings.redirect_uri,
            "state": state,
        }
        return f"{self.settings.auth_base}?{urlencode(params)}", state

    def _basic_auth_header(self) -> str:
        raw = f"{self.settings.client_id}:{self.settings.client_secret}".encode()
        return "Basic " + base64.b64encode(raw).decode()

    async def _token_request(self, data: dict[str, str]) -> dict[str, Any]:
        resp = await self._http.post(
            self.settings.token_url,
            data=data,
            headers={
                "Authorization": self._basic_auth_header(),
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )
        if resp.status_code != 200:
            raise QuickBooksError(
                f"Token endpoint returned {resp.status_code}: {resp.text}",
                status_code=resp.status_code,
                payload=_safe_json(resp),
            )
        return resp.json()

    def _persist(self, payload: dict[str, Any], realm_id: str) -> TokenSet:
        now = time.time()
        tokens = TokenSet(
            access_token=payload["access_token"],
            refresh_token=payload["refresh_token"],
            realm_id=realm_id,
            expires_at=now + float(payload.get("expires_in", 3600)),
            refresh_expires_at=now + float(payload.get("x_refresh_token_expires_in", 8640000)),
        )
        self.store.save(tokens)
        return tokens

    async def exchange_code(self, code: str, realm_id: str) -> TokenSet:
        """Exchange an authorization ``code`` (+ ``realmId``) for tokens."""
        payload = await self._token_request(
            {
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": self.settings.redirect_uri,
            }
        )
        return self._persist(payload, realm_id)

    async def refresh(self, tokens: TokenSet) -> TokenSet:
        """Refresh the access token, persisting the (possibly new) refresh token."""
        payload = await self._token_request(
            {"grant_type": "refresh_token", "refresh_token": tokens.refresh_token}
        )
        # Intuit may or may not rotate the refresh token; prefer whatever it returns.
        payload.setdefault("refresh_token", tokens.refresh_token)
        return self._persist(payload, tokens.realm_id)

    async def disconnect(self) -> None:
        self.store.clear()

    # ------------------------------------------------------------------ #
    # Connection state / access token
    # ------------------------------------------------------------------ #
    def is_connected(self) -> bool:
        tokens = self.store.load()
        return tokens is not None and not tokens.refresh_expired()

    def realm_id(self) -> Optional[str]:
        tokens = self.store.load()
        return tokens.realm_id if tokens else None

    async def _valid_tokens(self) -> TokenSet:
        tokens = self.store.load()
        if tokens is None:
            raise NotConnectedError("QuickBooks is not connected. Run the OAuth flow first.")
        if tokens.refresh_expired():
            raise NotConnectedError("The QuickBooks refresh token has expired. Reconnect the app.")
        if tokens.access_expired():
            tokens = await self.refresh(tokens)
        return tokens

    # ------------------------------------------------------------------ #
    # Core request
    # ------------------------------------------------------------------ #
    async def request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json: Any = None,
        content: Any = None,
        headers: Optional[dict[str, str]] = None,
        _retried: bool = False,
    ) -> dict[str, Any]:
        """Make an authenticated call to ``/v3/company/{realmId}/{path}``.

        ``path`` should be relative (e.g. ``"customer"`` or ``"reports/ProfitAndLoss"``).
        """
        tokens = await self._valid_tokens()
        url = f"{self.settings.api_base}/v3/company/{tokens.realm_id}/{path.lstrip('/')}"

        merged_params = {"minorversion": self.settings.minor_version}
        if params:
            merged_params.update({k: v for k, v in params.items() if v is not None})

        merged_headers = {
            "Authorization": f"Bearer {tokens.access_token}",
            "Accept": "application/json",
        }
        if json is not None:
            merged_headers["Content-Type"] = "application/json"
        if content is not None:
            merged_headers.setdefault("Content-Type", "application/text")
        if headers:
            merged_headers.update(headers)

        resp = await self._http.request(
            method,
            url,
            params=merged_params,
            json=json,
            content=content,
            headers=merged_headers,
        )

        # Access token may have been revoked/expired mid-flight; refresh once.
        if resp.status_code == 401 and not _retried:
            await self.refresh(tokens)
            return await self.request(
                method, path, params=params, json=json, content=content,
                headers=headers, _retried=True,
            )

        if resp.status_code >= 400:
            raise QuickBooksError(
                f"QuickBooks API {method} {path} failed ({resp.status_code}): {resp.text}",
                status_code=resp.status_code,
                payload=_safe_json(resp),
            )
        return resp.json() if resp.content else {}

    # ------------------------------------------------------------------ #
    # Convenience wrappers
    # ------------------------------------------------------------------ #
    async def query(self, statement: str) -> list[dict[str, Any]]:
        """Run a SQL-like query and return the matched entity list.

        Example: ``await client.query("SELECT * FROM Invoice MAXRESULTS 20")``.
        """
        data = await self.request("GET", "query", params={"query": statement})
        qr = data.get("QueryResponse", {})
        # QueryResponse holds a key named after the entity, e.g. "Invoice": [...].
        for key, value in qr.items():
            if isinstance(value, list):
                return value
        return []

    async def query_raw(self, statement: str) -> dict[str, Any]:
        """Run a query and return the full ``QueryResponse`` object."""
        data = await self.request("GET", "query", params={"query": statement})
        return data.get("QueryResponse", {})

    async def report(self, name: str, params: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return await self.request("GET", f"reports/{name}", params=params)

    async def get_entity(self, entity: str, entity_id: str) -> dict[str, Any]:
        data = await self.request("GET", f"{entity.lower()}/{entity_id}")
        return _unwrap_entity(data, entity)

    async def create_entity(self, entity: str, body: dict[str, Any]) -> dict[str, Any]:
        data = await self.request("POST", entity.lower(), json=body)
        return _unwrap_entity(data, entity)

    async def update_entity(self, entity: str, body: dict[str, Any]) -> dict[str, Any]:
        # QBO updates are POSTs to the entity collection with Id + SyncToken.
        data = await self.request("POST", entity.lower(), json=body)
        return _unwrap_entity(data, entity)

    async def company_info(self) -> dict[str, Any]:
        realm = self.realm_id()
        if not realm:
            raise NotConnectedError("QuickBooks is not connected.")
        data = await self.request("GET", f"companyinfo/{realm}")
        return _unwrap_entity(data, "CompanyInfo")


def _unwrap_entity(data: dict[str, Any], entity: str) -> dict[str, Any]:
    """QBO wraps single entities as ``{"Customer": {...}, "time": ...}``."""
    if entity in data:
        return data[entity]
    # Case-insensitive fallback.
    for key, value in data.items():
        if key.lower() == entity.lower() and isinstance(value, dict):
            return value
    return data


def _safe_json(resp: httpx.Response) -> Any:
    try:
        return resp.json()
    except Exception:
        return resp.text
