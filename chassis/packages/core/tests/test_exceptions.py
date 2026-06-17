from __future__ import annotations

import pytest
from chassis_core.exceptions import (
    ChassisException,
    ConflictError,
    ForbiddenError,
    InternalError,
    NotFoundError,
    UnauthorizedError,
    ValidationError,
    register_exception_handlers,
)
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.responses import JSONResponse


class TestChassisExceptionBase:
    def test_creates_exception_with_code_and_message(self) -> None:
        exc: ChassisException = ChassisException(code="TEST_ERROR", message="Something failed")
        assert exc.code == "TEST_ERROR"
        assert exc.message == "Something failed"

    def test_details_default_to_none(self) -> None:
        exc: ChassisException = ChassisException(code="E", message="M")
        assert exc.details is None

    def test_details_accepts_dict(self) -> None:
        exc: ChassisException = ChassisException(
            code="E",
            message="M",
            details={"field": "name", "reason": "required"},
        )
        assert exc.details == {"field": "name", "reason": "required"}

    def test_str_contains_code_and_message(self) -> None:
        exc: ChassisException = ChassisException(code="E", message="Something failed")
        assert "E" in str(exc)
        assert "Something failed" in str(exc)

    def test_is_subclass_of_exception(self) -> None:
        assert issubclass(ChassisException, Exception)


class TestExceptionSubclasses:
    def test_not_found_error_has_not_found_code(self) -> None:
        exc: NotFoundError = NotFoundError(message="Resource not found")
        assert exc.code == "NOT_FOUND"

    def test_validation_error_has_validation_error_code(self) -> None:
        exc: ValidationError = ValidationError(message="Invalid input")
        assert exc.code == "VALIDATION_ERROR"

    def test_validation_error_accepts_field_details(self) -> None:
        exc: ValidationError = ValidationError(
            message="Invalid input",
            details={"field": "email", "error": "invalid format"},
        )
        assert exc.details == {"field": "email", "error": "invalid format"}

    def test_unauthorized_error_has_unauthorized_code(self) -> None:
        exc: UnauthorizedError = UnauthorizedError(message="Missing token")
        assert exc.code == "UNAUTHORIZED"

    def test_forbidden_error_has_forbidden_code(self) -> None:
        exc: ForbiddenError = ForbiddenError(message="Insufficient permissions")
        assert exc.code == "FORBIDDEN"

    def test_conflict_error_has_conflict_code(self) -> None:
        exc: ConflictError = ConflictError(message="Already exists")
        assert exc.code == "CONFLICT"

    def test_internal_error_has_internal_error_code(self) -> None:
        exc: InternalError = InternalError(message="Unexpected failure")
        assert exc.code == "INTERNAL_ERROR"

    def test_all_subclasses_are_chassis_exceptions(self) -> None:
        subclasses: list[type[ChassisException]] = [
            NotFoundError,
            ValidationError,
            UnauthorizedError,
            ForbiddenError,
            ConflictError,
            InternalError,
        ]
        for cls in subclasses:
            assert issubclass(cls, ChassisException)


class TestExceptionHandlers:
    @pytest.fixture
    def app(self) -> FastAPI:
        app: FastAPI = FastAPI()

        @app.get("/not-found")
        async def raise_not_found() -> JSONResponse:
            raise NotFoundError(
                message="Collection 'abc' not found",
                details={"collection_id": "abc"},
            )

        @app.get("/validation-error")
        async def raise_validation() -> JSONResponse:
            raise ValidationError(
                message="Invalid input",
                details={"field": "email", "reason": "invalid format"},
            )

        @app.get("/unauthorized")
        async def raise_unauthorized() -> JSONResponse:
            raise UnauthorizedError(message="Invalid token")

        @app.get("/conflict")
        async def raise_conflict() -> JSONResponse:
            raise ConflictError(message="Name already taken")

        @app.get("/unexpected-error")
        async def raise_unexpected() -> JSONResponse:
            msg: str = "boom"
            raise ValueError(msg)

        register_exception_handlers(app)
        return app

    @pytest.fixture
    def client(self, app: FastAPI) -> TestClient:
        return TestClient(app, raise_server_exceptions=False)

    def test_not_found_returns_404_with_envelope(self, client: TestClient) -> None:
        response: object = client.get("/not-found")
        assert response.status_code == 404  # type: ignore[union-attr]
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert body["error"]["code"] == "NOT_FOUND"
        assert body["error"]["message"] == "Collection 'abc' not found"
        assert body["error"]["details"] == {"collection_id": "abc"}

    def test_validation_error_returns_422(self, client: TestClient) -> None:
        response: object = client.get("/validation-error")
        assert response.status_code == 422  # type: ignore[union-attr]
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert body["error"]["code"] == "VALIDATION_ERROR"

    def test_unauthorized_returns_401(self, client: TestClient) -> None:
        response: object = client.get("/unauthorized")
        assert response.status_code == 401  # type: ignore[union-attr]

    def test_conflict_returns_409(self, client: TestClient) -> None:
        response: object = client.get("/conflict")
        assert response.status_code == 409  # type: ignore[union-attr]
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert body["error"]["code"] == "CONFLICT"

    def test_unexpected_error_returns_500_with_internal_error_code(
        self, client: TestClient
    ) -> None:
        response: object = client.get("/unexpected-error")
        assert response.status_code == 500  # type: ignore[union-attr]
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert body["error"]["code"] == "INTERNAL_ERROR"

    def test_error_envelope_has_required_structure(self, client: TestClient) -> None:
        response: object = client.get("/not-found")
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert "error" in body
        assert "code" in body["error"]  # type: ignore[index]
        assert "message" in body["error"]  # type: ignore[index]
