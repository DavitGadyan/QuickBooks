"""Application configuration.

All settings are read from environment variables (prefixed ``QBO_``) or a local
``.env`` file. See ``.env.example`` for the full list. Both the FastAPI service
and the MCP server import ``settings`` from here so they stay in lockstep.
"""

from __future__ import annotations

from functools import cached_property
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# The .env lives next to the backend package (backend/.env), regardless of the
# current working directory the process is launched from.
_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ENV_FILE = _BACKEND_DIR / ".env"

# Stable Intuit OAuth endpoints (same for sandbox and production).
AUTH_BASE = "https://appcenter.intuit.com/connect/oauth2"
TOKEN_URL = "https://oauth.platform.intuit.com/oauth2/v1/tokens/bearer"
REVOKE_URL = "https://developer.api.intuit.com/v2/oauth2/tokens/revoke"

SANDBOX_API_BASE = "https://sandbox-quickbooks.api.intuit.com"
PRODUCTION_API_BASE = "https://quickbooks.api.intuit.com"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_prefix="QBO_",
        extra="ignore",
        case_sensitive=False,
    )

    # OAuth app credentials (from developer.intuit.com).
    client_id: str = ""
    client_secret: str = ""

    # "sandbox" (Intuit test company, default) or "production" (real books).
    environment: str = "sandbox"

    # Must match a Redirect URI registered on the Intuit app.
    redirect_uri: str = "http://localhost:8000/api/auth/callback"

    scopes: str = "com.intuit.quickbooks.accounting"
    minor_version: str = "75"

    # Where the OAuth tokens are persisted. Relative paths resolve against backend/.
    tokens_file: str = "tokens.json"

    # When true, the dashboard falls back to sample data if QBO isn't connected,
    # so the UI always renders something useful.
    demo_fallback: bool = True

    # Where the OAuth callback redirects the browser back to (the React app).
    frontend_url: str = "http://localhost:5173"

    @property
    def is_sandbox(self) -> bool:
        return self.environment.strip().lower() != "production"

    @property
    def api_base(self) -> str:
        return SANDBOX_API_BASE if self.is_sandbox else PRODUCTION_API_BASE

    @property
    def auth_base(self) -> str:
        return AUTH_BASE

    @property
    def token_url(self) -> str:
        return TOKEN_URL

    @property
    def has_credentials(self) -> bool:
        return bool(self.client_id and self.client_secret)

    @cached_property
    def tokens_path(self) -> Path:
        p = Path(self.tokens_file)
        return p if p.is_absolute() else _BACKEND_DIR / p


settings = Settings()
