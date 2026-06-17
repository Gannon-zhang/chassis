from __future__ import annotations

import hmac
from dataclasses import dataclass

from starlette.requests import Request
from starlette.responses import RedirectResponse


@dataclass(frozen=True)
class AdminAuthConfig:
    """Admin authentication configuration."""

    username: str
    password: str

    @property
    def secret(self) -> str:
        return f"admin:{self.username}:{self.password}"


def sign_session(config: AdminAuthConfig) -> str:
    """Create a signed session token."""
    payload: str = f"admin:{config.username}"
    signature: str = hmac.new(config.secret.encode(), payload.encode(), "sha256").hexdigest()
    return f"{payload}.{signature}"


def verify_session(token: str, config: AdminAuthConfig) -> bool:
    """Verify a signed session token."""
    if "." not in token:
        return False
    payload: str
    signature: str
    payload, signature = token.rsplit(".", 1)
    expected: str = hmac.new(config.secret.encode(), payload.encode(), "sha256").hexdigest()
    return hmac.compare_digest(signature, expected)


def require_auth(request: Request, config: AdminAuthConfig) -> RedirectResponse | None:
    """Check auth. Returns None if authenticated, RedirectResponse if not."""
    session: str | None = request.cookies.get("session")
    if session and verify_session(session, config):
        return None
    return RedirectResponse(url="/login", status_code=307)
