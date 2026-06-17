from __future__ import annotations

import time
import urllib.parse

import httpx
import jwt

from chassis_auth.models import TokenPair, UserInfo


class AppleProvider:
    """Sign in with Apple (OAuth 2.0 + OpenID Connect).

    Generates a JWT client_secret signed with the team's private key.

    Args:
        client_id: Apple Services ID (bundle identifier).
        team_id: Apple Developer Team ID.
        key_id: Apple private key ID from developer portal.
        private_key: The private key content (PEM format).
    """

    AUTHORIZE_URL: str = "https://appleid.apple.com/auth/authorize"
    TOKEN_URL: str = "https://appleid.apple.com/auth/token"

    def __init__(
        self,
        *,
        client_id: str,
        team_id: str,
        key_id: str,
        private_key: str,
    ) -> None:
        self._client_id: str = client_id
        self._team_id: str = team_id
        self._key_id: str = key_id
        self._private_key: str = private_key

    def _generate_client_secret(self) -> str:
        """Generate a JWT client_secret for Apple token requests."""
        now: int = int(time.time())
        payload: dict[str, object] = {
            "iss": self._team_id,
            "iat": now,
            "exp": now + 3600,  # 1 hour max per Apple
            "aud": "https://appleid.apple.com",
            "sub": self._client_id,
        }
        headers: dict[str, str] = {
            "kid": self._key_id,
            "alg": "ES256",
        }
        return jwt.encode(payload, self._private_key, algorithm="ES256", headers=headers)

    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        """Build Sign in with Apple authorization URL."""
        params: dict[str, str] = {
            "client_id": self._client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "name email",
            "state": state,
            "response_mode": "form_post",
        }
        return f"{self.AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
        """Exchange authorization code for tokens."""
        client_secret: str = self._generate_client_secret()
        data: dict[str, str] = {
            "client_id": self._client_id,
            "client_secret": client_secret,
            "code": code,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        }
        from chassis_core.exceptions import ChassisException

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.TOKEN_URL, data=data)
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message="Failed to exchange Apple authorization code",
                details={"error": str(err)},
            ) from err

        if "error" in body:
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message=f"Apple token exchange failed: {body['error']}",
                details=body,
            )

        return TokenPair(
            access_token=str(body.get("access_token", "")),
            refresh_token=body.get("refresh_token")
            if isinstance(body.get("refresh_token"), str)
            else None,  # type: ignore[arg-type]
            token_type=str(body.get("token_type", "Bearer")),
            expires_in=body.get("expires_in") if isinstance(body.get("expires_in"), int) else None,  # type: ignore[arg-type]
        )

    async def refresh_token(self, refresh_token: str) -> TokenPair | None:
        """Refresh an Apple access token."""
        client_secret: str = self._generate_client_secret()
        data: dict[str, str] = {
            "client_id": self._client_id,
            "client_secret": client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token",
        }
        from chassis_core.exceptions import ChassisException

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self.TOKEN_URL, data=data)
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_TOKEN_REFRESH_FAILED",
                message="Failed to refresh Apple token",
                details={"error": str(err)},
            ) from err

        if "error" in body:
            return None

        expires_from_apple: int | None = body.get("expires_in")  # type: ignore[assignment]
        return TokenPair(
            access_token=str(body.get("access_token", "")),
            token_type=str(body.get("token_type", "Bearer")),
            expires_in=expires_from_apple if isinstance(expires_from_apple, int) else None,
        )

    async def get_user_info(self, access_token: str) -> UserInfo:
        """Apple provides user info in the ID token from exchange_code.
        This method decodes the ID token if present, otherwise returns minimal info.
        """

        # Apple returns user info in the id_token during code exchange.
        # Here we try to decode the access_token as a JWT (it may or may not be one).
        try:
            decoded: dict[str, object] = jwt.decode(
                access_token, options={"verify_signature": False}
            )  # type: ignore[no-any-return]
        except Exception:
            return UserInfo(provider_id="apple_user")

        user_email: str | None = (
            decoded.get("email") if isinstance(decoded.get("email"), str) else None
        )  # type: ignore[assignment]
        return UserInfo(
            provider_id=str(decoded.get("sub", "apple_user")),
            email=user_email,
            raw=decoded,
        )
