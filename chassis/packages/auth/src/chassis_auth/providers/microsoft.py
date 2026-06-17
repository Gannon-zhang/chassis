from __future__ import annotations

import urllib.parse

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import TokenPair, UserInfo


class MicrosoftProvider:
    """Microsoft identity platform (Azure AD) OAuth 2.0 + OIDC provider.

    Supports both personal Microsoft accounts and Azure AD work/school accounts.

    Args:
        client_id: Application (client) ID from Azure portal.
        client_secret: Client secret from Azure portal.
        tenant: Azure AD tenant. Use "common" for multi-tenant, "consumers"
            for personal accounts only, or your tenant ID/domain.
    """

    _BASE_URL: str = "https://login.microsoftonline.com"

    def __init__(
        self,
        *,
        client_id: str,
        client_secret: str,
        tenant: str = "common",
    ) -> None:
        self._client_id: str = client_id
        self._client_secret: str = client_secret
        self._tenant: str = tenant

    @property
    def _authorize_url(self) -> str:
        return f"{self._BASE_URL}/{self._tenant}/oauth2/v2.0/authorize"

    @property
    def _token_url(self) -> str:
        return f"{self._BASE_URL}/{self._tenant}/oauth2/v2.0/token"

    _USERINFO_URL: str = "https://graph.microsoft.com/oidc/userinfo"

    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        """Build Microsoft OAuth authorization URL."""
        params: dict[str, str] = {
            "client_id": self._client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile User.Read offline_access",
            "state": state,
            "response_mode": "query",
        }
        return f"{self._authorize_url}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
        """Exchange authorization code for tokens."""
        data: dict[str, str] = {
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "code": code,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        }
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self._token_url, data=data)
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message="Failed to exchange Microsoft authorization code",
                details={"error": str(err)},
            ) from err

        if "error" in body:
            ms_err: str = str(body.get("error_description", body["error"]))
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message=f"Microsoft token exchange failed: {ms_err}",
                details=body,
            )

        refresh: str | None = body.get("refresh_token")  # type: ignore[assignment]
        expires: int | None = body.get("expires_in")  # type: ignore[assignment]
        return TokenPair(
            access_token=str(body["access_token"]),
            refresh_token=refresh if isinstance(refresh, str) else None,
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
                response = await client.post(self._token_url, data=data)
                body: dict[str, object] = response.json()
        except Exception:
            return None

        if "error" in body:
            return None

        expires_ms: int | None = body.get("expires_in")  # type: ignore[assignment]
        return TokenPair(
            access_token=str(body["access_token"]),
            refresh_token=body.get("refresh_token")
            if isinstance(body.get("refresh_token"), str)
            else None,  # type: ignore[arg-type]
            expires_in=expires_ms if isinstance(expires_ms, int) else None,
        )

    async def get_user_info(self, access_token: str) -> UserInfo:
        """Retrieve Microsoft user profile via OpenID Connect userinfo endpoint."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self._USERINFO_URL,
                    headers={"Authorization": f"Bearer {access_token}"},
                )
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message="Failed to retrieve Microsoft user info",
                details={"error": str(err)},
            ) from err

        if response.status_code != 200:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message="Failed to retrieve Microsoft user info",
                details=body,
            )

        ms_email: str | None = body.get("email") if isinstance(body.get("email"), str) else None  # type: ignore[assignment]
        ms_name: str | None = body.get("name") if isinstance(body.get("name"), str) else None  # type: ignore[assignment]
        return UserInfo(
            provider_id=str(body.get("sub", "")),
            email=ms_email,
            name=ms_name,
            raw=body,
        )
