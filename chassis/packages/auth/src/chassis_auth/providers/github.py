from __future__ import annotations

import urllib.parse

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import TokenPair, UserInfo


class GitHubProvider:
    """GitHub OAuth 2.0 provider.

    Args:
        client_id: GitHub OAuth App client ID.
        client_secret: GitHub OAuth App client secret.
    """

    AUTHORIZE_URL: str = "https://github.com/login/oauth/authorize"
    TOKEN_URL: str = "https://github.com/login/oauth/access_token"
    USER_URL: str = "https://api.github.com/user"
    EMAILS_URL: str = "https://api.github.com/user/emails"

    def __init__(self, *, client_id: str, client_secret: str) -> None:
        self._client_id: str = client_id
        self._client_secret: str = client_secret

    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        """Build GitHub's OAuth authorization URL."""
        params: dict[str, str] = {
            "client_id": self._client_id,
            "redirect_uri": redirect_uri,
            "scope": "user:email",
            "state": state,
        }
        return f"{self.AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
        """Exchange authorization code for access token. GitHub uses Accept header."""
        data: dict[str, str] = {
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "code": code,
            "redirect_uri": redirect_uri,
        }
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.TOKEN_URL,
                    data=data,
                    headers={"Accept": "application/json"},
                )
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message="Failed to exchange GitHub authorization code",
                details={"error": str(err)},
            ) from err

        if "error" in body:
            gh_err: str = str(body.get("error_description", body["error"]))
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message=f"GitHub token exchange failed: {gh_err}",
                details=body,
            )

        return TokenPair(
            access_token=str(body["access_token"]),
            token_type=str(body.get("token_type", "bearer")),
        )

    async def refresh_token(self, _refresh_token: str) -> TokenPair | None:
        """GitHub tokens don't expire for OAuth Apps. Returns None."""
        return None

    async def get_user_info(self, access_token: str) -> UserInfo:
        """Retrieve GitHub user profile and primary email."""
        try:
            async with httpx.AsyncClient() as client:
                user_resp = await client.get(
                    self.USER_URL,
                    headers={"Authorization": f"Bearer {access_token}"},
                )
                user_body: dict[str, object] = user_resp.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message="Failed to retrieve GitHub user info",
                details={"error": str(err)},
            ) from err

        if user_resp.status_code != 200:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message="Failed to retrieve GitHub user info",
                details=user_body,
            )

        login: str | None = (
            user_body.get("login") if isinstance(user_body.get("login"), str) else None
        )  # type: ignore[assignment]
        user_email: str | None = (
            user_body.get("email") if isinstance(user_body.get("email"), str) else None
        )  # type: ignore[assignment]

        # Try to get email if not public
        if not user_email:
            try:
                async with httpx.AsyncClient() as client:
                    email_resp = await client.get(
                        self.EMAILS_URL,
                        headers={"Authorization": f"Bearer {access_token}"},
                    )
                    emails: list[dict[str, object]] = email_resp.json()
                    for e in emails:
                        if e.get("primary"):
                            user_email = str(e["email"])
                            break
                    if not user_email and emails:
                        user_email = str(emails[0]["email"])
            except Exception:
                pass

        return UserInfo(
            provider_id=str(user_body["id"]),
            email=user_email,
            name=login,
            raw=user_body,
        )
