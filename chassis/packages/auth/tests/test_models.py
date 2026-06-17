from __future__ import annotations

import pytest
from chassis_auth.models import AuthState, TokenPair, UserInfo
from pydantic import ValidationError


class TestTokenPair:
    def test_full_token_pair(self) -> None:
        t: TokenPair = TokenPair(
            access_token="abc123",
            refresh_token="xyz789",
            token_type="Bearer",
            expires_in=3600,
        )
        assert t.access_token == "abc123"
        assert t.refresh_token == "xyz789"
        assert t.token_type == "Bearer"
        assert t.expires_in == 3600

    def test_without_refresh_token_defaults_to_none(self) -> None:
        t: TokenPair = TokenPair(access_token="abc123", token_type="Bearer")
        assert t.refresh_token is None
        assert t.expires_in is None

    def test_access_token_is_required(self) -> None:
        with pytest.raises(ValidationError):
            TokenPair(token_type="Bearer")  # type: ignore[call-arg]

    def test_token_type_defaults_to_bearer(self) -> None:
        t: TokenPair = TokenPair(access_token="abc")
        assert t.token_type == "Bearer"


class TestUserInfo:
    def test_complete_user_info(self) -> None:
        u: UserInfo = UserInfo(provider_id="12345", email="alice@example.com", name="Alice")
        assert u.provider_id == "12345"
        assert u.email == "alice@example.com"
        assert u.name == "Alice"

    def test_minimal_user_info(self) -> None:
        u: UserInfo = UserInfo(provider_id="12345")
        assert u.email is None
        assert u.name is None

    def test_raw_contains_provider_specific_data(self) -> None:
        u: UserInfo = UserInfo(
            provider_id="12345",
            raw={"sub": "12345", "picture": "https://img.example.com/1.jpg"},
        )
        assert u.raw["sub"] == "12345"
        assert u.raw["picture"] == "https://img.example.com/1.jpg"

    def test_raw_defaults_to_empty_dict(self) -> None:
        u: UserInfo = UserInfo(provider_id="12345")
        assert u.raw == {}

    def test_provider_id_is_required(self) -> None:
        with pytest.raises(ValidationError):
            UserInfo()  # type: ignore[call-arg]


class TestAuthState:
    def test_creates_auth_state(self) -> None:
        s: AuthState = AuthState(provider="google", created_at=1234567890.0, nonce="abc")
        assert s.provider == "google"
        assert s.created_at == 1234567890.0
        assert s.nonce == "abc"

    def test_serializes_to_json(self) -> None:
        s: AuthState = AuthState(provider="google", created_at=1234567890.0, nonce="abc")
        json_str: str = s.model_dump_json()
        assert "google" in json_str
        assert "abc" in json_str

    def test_deserializes_from_json(self) -> None:
        json_str: str = '{"provider":"google","created_at":1234567890.0,"nonce":"abc"}'
        s: AuthState = AuthState.model_validate_json(json_str)
        assert s.provider == "google"
        assert s.nonce == "abc"

    def test_non_default_nonce_is_generated(self) -> None:
        s1: AuthState = AuthState(provider="google")
        s2: AuthState = AuthState(provider="google")
        assert s1.nonce != s2.nonce  # Each gets a unique nonce
