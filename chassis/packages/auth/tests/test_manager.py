from __future__ import annotations

import pytest
from chassis_auth.manager import AuthManager
from chassis_auth.models import TokenPair, UserInfo
from chassis_core.exceptions import ConflictError, NotFoundError


class FakeProvider:
    """A simple AuthProvider implementation for testing."""

    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        return f"https://fake.example.com/auth?redirect={redirect_uri}&state={state}"

    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
        return TokenPair(access_token="fake-access-token", refresh_token="fake-refresh")

    async def refresh_token(self, refresh_token: str) -> TokenPair | None:
        return TokenPair(access_token="new-fake-token")

    async def get_user_info(self, access_token: str) -> UserInfo:
        return UserInfo(provider_id="fake-42", email="fake@example.com", name="Fake User")


@pytest.fixture
def manager() -> AuthManager:
    m: AuthManager = AuthManager(secret="test-secret-key-for-hmac")
    m.register("fake", FakeProvider())
    return m


class TestAuthManagerRegistration:
    def test_register_and_get_provider(self, manager: AuthManager) -> None:
        provider: object = manager.get_provider("fake")
        assert provider is not None

    def test_register_duplicate_name_raises(self, manager: AuthManager) -> None:
        with pytest.raises(ConflictError):
            manager.register("fake", FakeProvider())

    def test_get_unknown_provider_raises(self, manager: AuthManager) -> None:
        with pytest.raises(NotFoundError):
            manager.get_provider("unknown")


class TestAuthManagerState:
    def test_state_token_roundtrip(self, manager: AuthManager) -> None:
        token: str = manager.create_state("fake", "https://app.com/cb")
        state: object = manager.validate_state(token, "fake")
        assert state is not None
        from chassis_auth.models import AuthState

        assert isinstance(state, AuthState)
        assert state.provider == "fake"  # type: ignore[union-attr]
        assert state.redirect_uri == "https://app.com/cb"  # type: ignore[union-attr]

    def test_state_token_wrong_provider(self, manager: AuthManager) -> None:
        token: str = manager.create_state("fake")
        assert manager.validate_state(token, "github") is None

    def test_state_token_tampered(self, manager: AuthManager) -> None:
        token: str = manager.create_state("fake")
        # Flip a character in the middle of the token
        mid: int = len(token) // 2
        flipped_char: str = "X" if token[mid] != "X" else "Y"
        tampered: str = token[:mid] + flipped_char + token[mid + 1 :]
        assert manager.validate_state(tampered, "fake") is None

    def test_state_token_empty_string(self, manager: AuthManager) -> None:
        assert manager.validate_state("", "fake") is None


class TestAuthManagerLogin:
    def test_get_authorization_url(self, manager: AuthManager) -> None:
        url: str = manager.get_authorization_url("fake", "https://app.com/callback")
        assert url.startswith("https://fake.example.com/auth")
        assert "state=" in url

    def test_get_authorization_url_unknown_provider_raises(self, manager: AuthManager) -> None:
        with pytest.raises(NotFoundError):
            manager.get_authorization_url("unknown", "https://app.com/callback")
