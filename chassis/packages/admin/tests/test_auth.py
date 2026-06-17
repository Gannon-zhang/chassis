from __future__ import annotations

import pytest
from chassis_admin.app import AdminAuthConfig, create_admin_app
from fastapi import FastAPI
from starlette.testclient import TestClient


@pytest.fixture
def admin_app() -> FastAPI:
    config: AdminAuthConfig = AdminAuthConfig(username="admin", password="secret")
    return create_admin_app(models={}, auth=config)


@pytest.fixture
def client(admin_app: FastAPI) -> TestClient:
    return TestClient(admin_app, raise_server_exceptions=False)


class TestLoginPage:
    def test_unauthenticated_redirects_to_login(self, client: TestClient) -> None:
        response: object = client.get("/", follow_redirects=False)
        assert response.status_code == 307  # type: ignore[union-attr]

    def test_login_page_renders_form(self, client: TestClient) -> None:
        response: object = client.get("/login")
        assert response.status_code == 200  # type: ignore[union-attr]
        html: str = response.text  # type: ignore[union-attr]
        assert "username" in html.lower()
        assert "password" in html.lower()


class TestLoginSubmit:
    def test_valid_credentials_sets_session(self, client: TestClient) -> None:
        response: object = client.post(
            "/login",
            data={"username": "admin", "password": "secret"},
            follow_redirects=False,
        )
        assert response.status_code == 302  # type: ignore[union-attr]
        assert "session" in response.cookies  # type: ignore[union-attr]

    def test_invalid_credentials_shows_error(self, client: TestClient) -> None:
        response: object = client.post(
            "/login",
            data={"username": "admin", "password": "wrong"},
            follow_redirects=False,
        )
        assert response.status_code == 200  # type: ignore[union-attr]
        html: str = response.text  # type: ignore[union-attr]
        assert "invalid" in html.lower()

    def test_valid_session_accesses_dashboard(self, client: TestClient) -> None:
        # First login
        login_resp: object = client.post(
            "/login",
            data={"username": "admin", "password": "secret"},
            follow_redirects=False,
        )
        session_cookie: str = login_resp.cookies["session"]  # type: ignore[union-attr]
        # Then access dashboard with session cookie
        response: object = client.get("/", cookies={"session": session_cookie})
        assert response.status_code == 200  # type: ignore[union-attr]


class TestLogout:
    def test_logout_clears_session(self, client: TestClient) -> None:
        # Login first
        login_resp: object = client.post(
            "/login",
            data={"username": "admin", "password": "secret"},
            follow_redirects=False,
        )
        session_cookie: str = login_resp.cookies["session"]  # type: ignore[union-attr]
        # Logout — should redirect or clear session
        response: object = client.get("/logout", cookies={"session": session_cookie})
        # Verify session cookie is cleared
        assert "session" not in response.cookies  # type: ignore[union-attr]
