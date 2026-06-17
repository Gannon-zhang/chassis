from __future__ import annotations

import hashlib
import secrets
import urllib.parse

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import TokenPair, UserInfo


class GoogleProvider:
    """Google OAuth 2.0 provider using OpenID Connect.

    Reference implementation for AuthProvider Protocol.
    Business projects use this as a template for other OAuth providers.

    Args:
        client_id: Google OAuth client ID from Google Cloud Console.
        client_secret: Google OAuth client secret.
        use_pkce: Enable PKCE (Proof Key for Code Exchange). Recommended for
            public clients (SPA, mobile).
    """

    AUTHORIZE_URL: str = "https://accounts.google.com/o/oauth2/v2/auth"
    TOKEN_URL: str = "https://oauth2.googleapis.com/token"
    USERINFO_URL: str = "https://openidconnect.googleapis.com/v1/userinfo"

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        *,
        use_pkce: bool = False,
    ) -> None:
        self._client_id: str = client_id
        self._client_secret: str = client_secret
        self._use_pkce: bool = use_pkce

    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        """Build Google's OAuth authorization URL."""
        params: dict[str, str] = {
            "client_id": self._client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "access_type": "offline",
            "prompt": "consent",
        }
        if self._use_pkce:
            verifier: str = secrets.token_urlsafe(32)
            challenge: str = hashlib.sha256(verifier.encode()).digest().hex()
            params["code_challenge"] = challenge
            params["code_challenge_method"] = "S256"
            # Store verifier for exchange — in practice, use session
            self._pkce_verifier = verifier

        return f"{self.AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
        """Exchange authorization code for tokens."""
        data: dict[str, str] = {
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "code": code,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        }
        code_verifier: str | None = getattr(self, "_pkce_verifier", None)
        if code_verifier:
            data["code_verifier"] = code_verifier

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.TOKEN_URL, data=data)
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message="Failed to exchange authorization code",
                details={"error": str(err)},
            ) from err

        if response.status_code != 200:
            error_msg: str = str(body.get("error_description", body.get("error", "unknown")))
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message=f"Token exchange failed: {error_msg}",
                details=body,
            )

        refresh: str | None = body.get("refresh_token")  # type: ignore[assignment]
        expires: int | None = body.get("expires_in")  # type: ignore[assignment]
        return TokenPair(
            access_token=str(body["access_token"]),
            refresh_token=refresh if isinstance(refresh, str) else None,
            token_type=str(body.get("token_type", "Bearer")),
            expires_in=expires if isinstance(expires, int) else None,
        )

    async def refresh_token(self, refresh_token: str) -> TokenPair | None:
        """Refresh an expired access token."""
        data: dict[str, str] = {
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.TOKEN_URL, data=data)
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_TOKEN_REFRESH_FAILED",
                message="Failed to refresh access token",
                details={"error": str(err)},
            ) from err

        if response.status_code != 200:
            return None

        expires_in_refresh: int | None = body.get("expires_in")  # type: ignore[assignment]
        return TokenPair(
            access_token=str(body["access_token"]),
            token_type=str(body.get("token_type", "Bearer")),
            expires_in=expires_in_refresh if isinstance(expires_in_refresh, int) else None,
        )

    async def get_user_info(self, access_token: str) -> UserInfo:
        """Retrieve Google user profile."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.USERINFO_URL,
                    headers={"Authorization": f"Bearer {access_token}"},
                )
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message="Failed to retrieve user info",
                details={"error": str(err)},
            ) from err

        if response.status_code != 200:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message="Failed to retrieve user info",
                details=body,
            )

        user_email: str | None = body.get("email")  # type: ignore[assignment]
        user_name: str | None = body.get("name")  # type: ignore[assignment]
        return UserInfo(
            provider_id=str(body.get("sub", "")),
            email=user_email if isinstance(user_email, str) else None,
            name=user_name if isinstance(user_name, str) else None,
            raw=body,
        )
