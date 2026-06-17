from __future__ import annotations

import urllib.parse

import pytest
from chassis_auth.models import TokenPair
from chassis_auth.providers.google import GoogleProvider


class TestGoogleProviderAuthorizationUrl:
    def test_url_contains_required_params(self) -> None:
        provider: GoogleProvider = GoogleProvider(
            client_id="test-client-id",
            client_secret="test-secret",
        )
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.example.com/auth/callback",
            state="test-state-123",
        )
        assert url.startswith("https://accounts.google.com/o/oauth2/v2/auth")
        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(url)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        assert params["client_id"] == ["test-client-id"]
        assert params["redirect_uri"] == ["https://app.example.com/auth/callback"]
        assert params["state"] == ["test-state-123"]
        assert params["response_type"] == ["code"]
        assert "openid" in params["scope"][0]

    def test_url_includes_pkce_when_configured(self) -> None:
        provider: GoogleProvider = GoogleProvider(
            client_id="test-client-id",
            client_secret="test-secret",
            use_pkce=True,
        )
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.example.com/auth/callback",
            state="test-state",
        )
        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(url)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        assert "code_challenge" in params
        assert params["code_challenge_method"] == ["S256"]


class TestGoogleProviderExchangeCode:
    @pytest.mark.asyncio
    async def test_exchange_with_invalid_code_raises_error(self) -> None:
        provider: GoogleProvider = GoogleProvider(
            client_id="test-client-id",
            client_secret="test-secret",
        )
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.exchange_code(
                code="invalid-code",
                redirect_uri="https://app.example.com/auth/callback",
            )
        assert exc.value.code == "AUTH_CODE_EXCHANGE_FAILED"


class TestGoogleProviderTokenRefresh:
    @pytest.mark.asyncio
    async def test_refresh_with_invalid_token_returns_none(self) -> None:
        """Google returns 400 for invalid refresh tokens — provider returns None."""
        provider: GoogleProvider = GoogleProvider(
            client_id="test-client-id",
            client_secret="test-secret",
        )
        result: TokenPair | None = await provider.refresh_token("invalid-refresh-token")
        assert result is None


class TestGoogleProviderUserInfo:
    @pytest.mark.asyncio
    async def test_get_user_info_with_invalid_token_raises_error(self) -> None:
        provider: GoogleProvider = GoogleProvider(
            client_id="test-client-id",
            client_secret="test-secret",
        )
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.get_user_info("invalid-access-token")
        assert exc.value.code == "AUTH_USER_INFO_FAILED"
