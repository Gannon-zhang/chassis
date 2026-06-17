from __future__ import annotations

import urllib.parse

import pytest
from chassis_auth.providers.apple import AppleProvider


class TestAppleProvider:
    @pytest.fixture
    def provider(self) -> AppleProvider:
        return AppleProvider(
            client_id="com.example.app",
            team_id="TEAM123",
            key_id="KEY456",
            private_key="-----BEGIN PRIVATE KEY-----\nMIGTAgEAMBM...\n-----END PRIVATE KEY-----",
        )

    def test_authorization_url_contains_required_params(self, provider: AppleProvider) -> None:
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.com/callback",
            state="test-state",
        )
        assert url.startswith("https://appleid.apple.com/auth/authorize")
        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(url)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        assert params["client_id"] == ["com.example.app"]
        assert params["redirect_uri"] == ["https://app.com/callback"]
        assert params["state"] == ["test-state"]
        assert params["response_type"] == ["code"]
        assert "name" in params["scope"][0]

    def test_get_authorization_url_includes_response_mode(self, provider: AppleProvider) -> None:
        url: str = provider.get_authorization_url(
            redirect_uri="https://app.com/callback",
            state="test-state",
        )
        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(url)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        assert params["response_mode"] == ["form_post"]
