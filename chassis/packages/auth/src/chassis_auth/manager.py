from __future__ import annotations

import base64
import hmac
import time

from chassis_core.exceptions import ConflictError, NotFoundError

from chassis_auth.models import AuthState
from chassis_auth.protocols import AuthProvider

_STATE_TTL: int = 600  # 10 minutes


class AuthManager:
    """Orchestrates OAuth flow across registered providers.

    Args:
        secret: HMAC secret for signing state tokens.
        state_ttl: State token TTL in seconds (default 600).
    """

    def __init__(self, *, secret: str, state_ttl: int = _STATE_TTL) -> None:
        self._providers: dict[str, AuthProvider] = {}
        self._secret: str = secret
        self._state_ttl: int = state_ttl

    def register(self, name: str, provider: AuthProvider) -> None:
        """Register an OAuth provider."""
        if name in self._providers:
            raise ConflictError(
                message=f"Auth provider '{name}' is already registered",
                details={"provider_name": name},
            )
        self._providers[name] = provider

    def get_provider(self, name: str) -> AuthProvider:
        """Get a registered provider by name."""
        if name not in self._providers:
            raise NotFoundError(
                message=f"Auth provider '{name}' is not registered",
                details={"provider_name": name},
            )
        return self._providers[name]

    def create_state(self, provider_name: str, redirect_uri: str = "") -> str:
        """Generate an HMAC-signed state token for an OAuth flow."""
        state: AuthState = AuthState(provider=provider_name, redirect_uri=redirect_uri)
        payload: str = state.model_dump_json()
        signature: str = hmac.new(
            self._secret.encode(),
            payload.encode(),
            "sha256",
        ).hexdigest()
        token: str = (
            base64.urlsafe_b64encode(f"{payload}.{signature}".encode()).decode().rstrip("=")
        )
        return token

    def validate_state(self, token: str, provider_name: str) -> AuthState | None:
        """Validate an HMAC-signed state token. Returns AuthState if valid, None otherwise."""
        if not token:
            return None
        try:
            # Add padding if needed
            padding: int = 4 - len(token) % 4
            if padding != 4:
                token += "=" * padding
            decoded: str = base64.urlsafe_b64decode(token).decode()
        except Exception:
            return None

        if "." not in decoded:
            return None

        payload_str: str
        signature: str
        payload_str, signature = decoded.rsplit(".", 1)

        expected_sig: str = hmac.new(
            self._secret.encode(),
            payload_str.encode(),
            "sha256",
        ).hexdigest()

        if not hmac.compare_digest(signature, expected_sig):
            return None

        try:
            state: AuthState = AuthState.model_validate_json(payload_str)
        except Exception:
            return None

        if state.provider != provider_name:
            return None

        now: float = time.time()
        if now - state.created_at > self._state_ttl:
            return None

        return state

    def get_authorization_url(self, provider_name: str, redirect_uri: str) -> str:
        """Build the OAuth authorization URL with a signed state parameter."""
        provider: AuthProvider = self.get_provider(provider_name)
        state: str = self.create_state(provider_name, redirect_uri)
        return provider.get_authorization_url(redirect_uri, state)
