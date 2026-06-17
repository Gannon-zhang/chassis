from __future__ import annotations

import pytest
from chassis_auth.manager import AuthManager
from chassis_auth.models import TokenPair, UserInfo
from chassis_auth.routes import setup_auth
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient


class FakeProvider:
    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        return f"https://fake.example.com/auth?redirect={redirect_uri}&state={state}"

    async def exchange_code(self, code: str, redirect_uri: str) -> TokenPair:
        if code == "bad-code":
            from chassis_core.exceptions import ChassisException

            raise ChassisException(code="AUTH_CODE_EXCHANGE_FAILED", message="Bad code")
        return TokenPair(access_token=f"token-for-{code}", refresh_token="refresh")

    async def refresh_token(self, refresh_token: str) -> TokenPair | None:
        return TokenPair(access_token="refreshed")

    async def get_user_info(self, access_token: str) -> UserInfo:
        return UserInfo(provider_id="42", email="test@example.com", name="Test User")


@pytest.fixture
def app() -> FastAPI:
    manager: AuthManager = AuthManager(secret="test-secret")
    manager.register("fake", FakeProvider())

    app: FastAPI = FastAPI()

    async def on_auth_success(user_info: UserInfo, tokens: TokenPair) -> JSONResponse:
        return JSONResponse(
            content={
                "user": user_info.model_dump(),
                "tokens": tokens.model_dump(),
            }
        )

    setup_auth(app, manager=manager, on_auth_success=on_auth_success)
    return app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


class TestLoginRoute:
    def test_login_redirects_to_provider(self, client: TestClient) -> None:
        response: object = client.get(
            "/auth/fake/login?redirect_uri=https://app.com/callback",
            follow_redirects=False,
        )
        assert response.status_code == 307  # type: ignore[union-attr]
        location: str = response.headers["location"]  # type: ignore[union-attr]
        assert location.startswith("https://fake.example.com/auth")
        assert "state=" in location

    def test_login_unknown_provider_returns_404(self, client: TestClient) -> None:
        response: object = client.get("/auth/unknown/login?redirect_uri=https://app.com/cb")
        assert response.status_code == 404  # type: ignore[union-attr]


class TestCallbackRoute:
    def test_callback_with_invalid_state_returns_400(self, client: TestClient) -> None:
        response: object = client.get("/auth/fake/callback?code=abc&state=invalid-state")
        assert response.status_code == 400  # type: ignore[union-attr]
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert body["error"]["code"] == "INVALID_STATE"

    def test_callback_with_valid_state_and_code(self, client: TestClient) -> None:
        # First get a valid state by visiting login
        login_resp: object = client.get(
            "/auth/fake/login?redirect_uri=https://app.com/callback",
            follow_redirects=False,
        )
        location: str = login_resp.headers["location"]  # type: ignore[union-attr]
        import urllib.parse

        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(location)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        state: str = params["state"][0]

        # Now callback with that state
        callback_resp: object = client.get(f"/auth/fake/callback?code=valid-code&state={state}")
        assert callback_resp.status_code == 200  # type: ignore[union-attr]
        body: dict[str, object] = callback_resp.json()  # type: ignore[union-attr]
        assert body["user"]["provider_id"] == "42"
        assert body["tokens"]["access_token"] == "token-for-valid-code"

    def test_callback_with_bad_code_returns_400(self, client: TestClient) -> None:
        # Get valid state first
        login_resp: object = client.get(
            "/auth/fake/login?redirect_uri=https://app.com/callback",
            follow_redirects=False,
        )
        location: str = login_resp.headers["location"]  # type: ignore[union-attr]
        import urllib.parse

        parsed: urllib.parse.ParseResult = urllib.parse.urlparse(location)
        params: dict[str, list[str]] = urllib.parse.parse_qs(parsed.query)
        state: str = params["state"][0]

        # Callback with bad code
        callback_resp: object = client.get(f"/auth/fake/callback?code=bad-code&state={state}")
        assert callback_resp.status_code == 400  # type: ignore[union-attr]
        body: dict[str, object] = callback_resp.json()  # type: ignore[union-attr]
        assert body["error"]["code"] == "AUTH_CODE_EXCHANGE_FAILED"

    def test_callback_missing_state_returns_400(self, client: TestClient) -> None:
        response: object = client.get("/auth/fake/callback?code=abc")
        assert response.status_code == 400  # type: ignore[union-attr]
