"""Persistent OAuth token storage.

QuickBooks refresh tokens *rotate*: each refresh may return a brand-new refresh
token, and the old one stops working. We therefore persist the whole token set
to disk on every exchange/refresh and always read the latest value back.

For a single-user local tool a JSON file is plenty. Swap this class for an
encrypted store / database for multi-user or production deployments.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from threading import Lock
from typing import Optional


@dataclass
class TokenSet:
    access_token: str
    refresh_token: str
    realm_id: str
    # Absolute unix timestamps (seconds).
    expires_at: float
    refresh_expires_at: float

    def access_expired(self, skew: int = 60) -> bool:
        """True if the access token is expired (or within ``skew`` seconds of it)."""
        return time.time() >= (self.expires_at - skew)

    def refresh_expired(self) -> bool:
        return time.time() >= self.refresh_expires_at


class TokenStore:
    def __init__(self, path: Path):
        self._path = Path(path)
        self._lock = Lock()

    @property
    def path(self) -> Path:
        return self._path

    def load(self) -> Optional[TokenSet]:
        with self._lock:
            if not self._path.exists():
                return None
            try:
                data = json.loads(self._path.read_text())
                return TokenSet(**data)
            except (json.JSONDecodeError, TypeError, ValueError):
                # Corrupt/legacy file — treat as "not connected".
                return None

    def save(self, tokens: TokenSet) -> None:
        with self._lock:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps(asdict(tokens), indent=2))

    def clear(self) -> None:
        with self._lock:
            self._path.unlink(missing_ok=True)

    def exists(self) -> bool:
        return self._path.exists()
