from __future__ import annotations

import urllib.parse

import pytest
from chassis_auth.providers.wechat import WeChatProvider


class TestWeChatProvider:
    @pytest.fixture
    def provider(self) -> WeChatProvider:
        return WeChatProvider(appid="wx123456", secret="secret123")

    def test_authorization_url_contains_required_params(self, provider: WeChatProvider) -> None:
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.com/callback",
            state="test-state",
        )
        assert url.startswith("https://open.weixin.qq.com/connect/qrconnect")
        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(url)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        assert params["appid"] == ["wx123456"]
        assert params["redirect_uri"] == ["https://app.com/callback"]
        assert params["state"] == ["test-state"]
        assert params["response_type"] == ["code"]
        assert "snsapi_login" in params["scope"][0]

    def test_authorization_url_ends_with_fragment(self, provider: WeChatProvider) -> None:
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.com/callback",
            state="test-state",
        )
        assert url.endswith("#wechat_redirect")

    @pytest.mark.asyncio
    async def test_exchange_with_invalid_code_raises_error(self, provider: WeChatProvider) -> None:
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.exchange_code("invalid", "https://app.com/callback")
        assert exc.value.code == "AUTH_CODE_EXCHANGE_FAILED"

    @pytest.mark.asyncio
    async def test_get_user_info_with_invalid_token_raises_error(
        self, provider: WeChatProvider
    ) -> None:
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.get_user_info("invalid-token")
        assert exc.value.code == "AUTH_USER_INFO_FAILED"
