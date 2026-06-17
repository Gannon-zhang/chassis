from __future__ import annotations

import time

import pytest
from chassis_core.app import (
    CorsConfig,
    CspConfig,
    HstsConfig,
    RateLimitConfig,
    setup_security,
)
from fastapi import FastAPI
from fastapi.testclient import TestClient


@pytest.fixture
def app() -> FastAPI:
    app: FastAPI = FastAPI()

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


class TestCors:
    def test_allowed_origin_receives_cors_header(self, app: FastAPI) -> None:
        setup_security(app, cors=CorsConfig(allow_origins=["https://example.com"]))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health", headers={"Origin": "https://example.com"})
        assert response.status_code == 200  # type: ignore[union-attr]
        assert response.headers.get("access-control-allow-origin") == "https://example.com"  # type: ignore[union-attr]

    def test_blocked_origin_does_not_receive_cors_header(self, app: FastAPI) -> None:
        setup_security(app, cors=CorsConfig(allow_origins=["https://example.com"]))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health", headers={"Origin": "https://evil.com"})
        assert "access-control-allow-origin" not in response.headers  # type: ignore[union-attr]

    def test_cors_not_registered_when_cors_is_none(self, app: FastAPI) -> None:
        setup_security(app)
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health", headers={"Origin": "https://evil.com"})
        # Without explicit CORS, FastAPI default allows all
        assert response.status_code == 200  # type: ignore[union-attr]

    def test_cors_with_multiple_allowed_origins(self, app: FastAPI) -> None:
        setup_security(app, cors=CorsConfig(allow_origins=["https://a.com", "https://b.com"]))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health", headers={"Origin": "https://b.com"})
        assert response.headers["access-control-allow-origin"] == "https://b.com"  # type: ignore[union-attr]


class TestCsp:
    def test_csp_header_is_set(self, app: FastAPI) -> None:
        setup_security(app, csp=CspConfig(default_src=["'self'"]))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health")
        assert response.headers["content-security-policy"] == "default-src 'self'"  # type: ignore[union-attr]

    def test_csp_with_multiple_directives(self, app: FastAPI) -> None:
        setup_security(
            app,
            csp=CspConfig(
                default_src=["'self'"],
                script_src=["'self'", "https://cdn.example.com"],
            ),
        )
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health")
        header: str = response.headers["content-security-policy"]  # type: ignore[union-attr]
        assert "default-src 'self'" in header
        assert "script-src 'self' https://cdn.example.com" in header

    def test_csp_not_set_when_csp_is_none(self, app: FastAPI) -> None:
        setup_security(app)
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health")
        assert "content-security-policy" not in response.headers  # type: ignore[union-attr]


class TestHsts:
    def test_hsts_header_is_set(self, app: FastAPI) -> None:
        setup_security(app, hsts=HstsConfig(max_age=31536000))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health")
        assert "max-age=31536000" in response.headers["strict-transport-security"]  # type: ignore[union-attr]

    def test_hsts_not_set_when_hsts_is_none(self, app: FastAPI) -> None:
        setup_security(app)
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get("/health")
        assert "strict-transport-security" not in response.headers  # type: ignore[union-attr]


class TestRateLimit:
    def test_requests_within_limit_succeed(self, app: FastAPI) -> None:
        setup_security(app, rate_limit=RateLimitConfig(max_requests=3, window_seconds=60))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        for _ in range(3):
            response: object = client.get("/health")
            assert response.status_code == 200  # type: ignore[union-attr]

    def test_requests_exceeding_limit_return_429(self, app: FastAPI) -> None:
        setup_security(app, rate_limit=RateLimitConfig(max_requests=2, window_seconds=60))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        for _ in range(2):
            response: object = client.get("/health")
            assert response.status_code == 200  # type: ignore[union-attr]
        response_429: object = client.get("/health")
        assert response_429.status_code == 429  # type: ignore[union-attr]

    def test_rate_limit_429_response_has_error_envelope(self, app: FastAPI) -> None:
        setup_security(app, rate_limit=RateLimitConfig(max_requests=1, window_seconds=60))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        client.get("/health")  # consume the one allowed request
        response: object = client.get("/health")
        assert response.status_code == 429  # type: ignore[union-attr]
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert body["error"]["code"] == "RATE_LIMITED"

    def test_rate_limit_not_enforced_when_not_configured(self, app: FastAPI) -> None:
        setup_security(app)
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        for _ in range(100):
            response: object = client.get("/health")
            assert response.status_code == 200  # type: ignore[union-attr]

    def test_different_ips_have_separate_limits(self, app: FastAPI) -> None:
        setup_security(app, rate_limit=RateLimitConfig(max_requests=1, window_seconds=60))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response_a: object = client.get("/health", headers={"X-Forwarded-For": "1.1.1.1"})
        assert response_a.status_code == 200  # type: ignore[union-attr]
        response_b: object = client.get("/health", headers={"X-Forwarded-For": "2.2.2.2"})
        assert response_b.status_code == 200  # type: ignore[union-attr]

    def test_window_resets_after_time_passes(self, app: FastAPI) -> None:
        setup_security(app, rate_limit=RateLimitConfig(max_requests=1, window_seconds=1))
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response1: object = client.get("/health")
        assert response1.status_code == 200  # type: ignore[union-attr]
        response2: object = client.get("/health")
        assert response2.status_code == 429  # type: ignore[union-attr]
        time.sleep(1.1)
        response3: object = client.get("/health")
        assert response3.status_code == 200  # type: ignore[union-attr]


class TestMiddlewareOrder:
    def test_all_middleware_registered_together(self, app: FastAPI) -> None:
        """Verify that all four middleware can be registered without errors."""
        setup_security(
            app,
            cors=CorsConfig(allow_origins=["https://example.com"]),
            csp=CspConfig(default_src=["'self'"]),
            hsts=HstsConfig(max_age=31536000),
            rate_limit=RateLimitConfig(max_requests=10, window_seconds=60),
        )
        client: TestClient = TestClient(app, raise_server_exceptions=False)
        response: object = client.get(
            "/health",
            headers={"Origin": "https://example.com"},
        )
        assert response.status_code == 200  # type: ignore[union-attr]
        assert response.headers["access-control-allow-origin"] == "https://example.com"  # type: ignore[union-attr]
        assert "content-security-policy" in response.headers  # type: ignore[union-attr]
        assert "strict-transport-security" in response.headers  # type: ignore[union-attr]
