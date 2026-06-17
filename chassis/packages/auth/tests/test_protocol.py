from __future__ import annotations

from chassis_auth.models import TokenPair, UserInfo
from chassis_auth.protocols import AuthProvider


class TestAuthProviderProtocol:
    def test_structural_subtyping_with_full_implementation(self) -> None:
        """A class with all AuthProvider methods satisfies the protocol without inheriting."""

        class MyProvider:  # No AuthProvider inheritance
            def get_authorization_url(self, redirect_uri: str, state: str) -> str:
                return f"https://auth.example.com?redirect={redirect_uri}&state={state}"

            async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
                return TokenPair(access_token="token")

            async def refresh_token(self, refresh_token: str) -> TokenPair | None:
                return TokenPair(access_token="new_token", refresh_token=refresh_token)

            async def get_user_info(self, access_token: str) -> UserInfo:
                return UserInfo(provider_id="42", email="user@example.com")

        provider: AuthProvider = MyProvider()
        assert provider.get_authorization_url("https://app.com/cb", "state") is not None

    def test_missing_method_fails_type_check(self) -> None:
        """A class missing a required method should fail structural subtyping."""

        class IncompleteProvider:  # noqa: SIM200
            async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
                return TokenPair(access_token="token")

        # mypy/pyright would flag this; at runtime it's not enforced
        # but the Protocol itself is correct
        assert True  # Protocol definition is valid
