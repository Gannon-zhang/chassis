from __future__ import annotations

import urllib.parse

import pytest
from chassis_auth.providers.microsoft import MicrosoftProvider


class TestMicrosoftProvider:
    @pytest.fixture
    def provider(self) -> MicrosoftProvider:
        return MicrosoftProvider(client_id="test-client-id", client_secret="test-secret")

    def test_authorization_url_default_tenant(self, provider: MicrosoftProvider) -> None:
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.com/callback",
            state="test-state",
        )
        assert "https://login.microsoftonline.com/common/oauth2/v2.0/authorize" in url
        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(url)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        assert params["client_id"] == ["test-client-id"]
        assert params["redirect_uri"] == ["https://app.com/callback"]
        assert params["state"] == ["test-state"]
        assert "offline_access" in params["scope"][0]

    def test_authorization_url_custom_tenant(self) -> None:
        provider: MicrosoftProvider = MicrosoftProvider(
            client_id="test-client-id",
            client_secret="test-secret",
            tenant="contoso.onmicrosoft.com",
        )
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.com/callback",
            state="test-state",
        )
        assert "contoso.onmicrosoft.com" in url

    @pytest.mark.asyncio
    async def test_exchange_with_invalid_code_raises_error(
        self, provider: MicrosoftProvider
    ) -> None:
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.exchange_code("invalid", "https://app.com/callback")
        assert exc.value.code == "AUTH_CODE_EXCHANGE_FAILED"

    @pytest.mark.asyncio
    async def test_get_user_info_with_invalid_token_raises_error(
        self, provider: MicrosoftProvider
    ) -> None:
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.get_user_info("invalid-token")
        assert exc.value.code == "AUTH_USER_INFO_FAILED"
