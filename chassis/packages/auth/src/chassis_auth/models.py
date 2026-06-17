from __future__ import annotations

import secrets
import time

from pydantic import BaseModel, Field


class TokenPair(BaseModel):
    """OAuth token response."""

    access_token: str
    refresh_token: str | None = None
    token_type: str = "Bearer"
    expires_in: int | None = None


class UserInfo(BaseModel):
    """Provider-agnostic user profile."""

    provider_id: str
    email: str | None = None
    name: str | None = None
    raw: dict[str, object] = Field(default_factory=dict)


class AuthState(BaseModel):
    """OAuth state parameter data."""

    provider: str
    redirect_uri: str = ""
    created_at: float = Field(default_factory=time.time)
    nonce: str = Field(default_factory=lambda: secrets.token_urlsafe(16))
