from __future__ import annotations

import urllib.parse

import pytest
from chassis_auth.providers.github import GitHubProvider


class TestGitHubProvider:
    @pytest.fixture
    def provider(self) -> GitHubProvider:
        return GitHubProvider(client_id="test-client-id", client_secret="test-secret")

    def test_authorization_url_contains_required_params(self, provider: GitHubProvider) -> None:
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.com/callback",
            state="test-state",
        )
        assert url.startswith("https://github.com/login/oauth/authorize")
        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(url)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        assert params["client_id"] == ["test-client-id"]
        assert params["redirect_uri"] == ["https://app.com/callback"]
        assert params["state"] == ["test-state"]

    @pytest.mark.asyncio
    async def test_exchange_with_invalid_code_raises_error(self, provider: GitHubProvider) -> None:
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.exchange_code("invalid", "https://app.com/callback")
        assert exc.value.code == "AUTH_CODE_EXCHANGE_FAILED"

    @pytest.mark.asyncio
    async def test_get_user_info_with_invalid_token_raises_error(
        self, provider: GitHubProvider
    ) -> None:
        from chassis_core.exceptions import ChassisException

        with pytest.raises(ChassisException) as exc:
            await provider.get_user_info("invalid-token")
        assert exc.value.code == "AUTH_USER_INFO_FAILED"
