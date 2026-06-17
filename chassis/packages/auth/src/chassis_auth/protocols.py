from __future__ import annotations

from typing import Protocol

from chassis_auth.models import TokenPair, UserInfo


class AuthProvider(Protocol):
    """Protocol for OAuth 2.0 provider implementations.

    Business projects implement this for each provider (WeChat, Google, GitHub, etc.).
    The class does NOT need to inherit from AuthProvider — structural subtyping is used.

    Methods:
        get_authorization_url: Build the provider's OAuth authorize URL.
        exchange_code: Exchange an authorization code for tokens.
        refresh_token: Refresh an expired access token.
        get_user_info: Retrieve user profile with an access token.
    """

    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        """Return the provider's authorization URL with query parameters."""
        ...

    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
        """Exchange OAuth authorization code for access/refresh tokens."""
        ...

    async def refresh_token(self, refresh_token: str) -> TokenPair | None:
        """Refresh an expired access token. Returns None if not supported."""
        ...

    async def get_user_info(self, access_token: str) -> UserInfo:
        """Retrieve provider-agnostic user profile."""
        ...
