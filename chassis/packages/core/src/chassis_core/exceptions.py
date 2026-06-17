from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class ChassisException(Exception):  # noqa: N818
    """Base exception for all chassis errors.

    Attributes:
        code: Machine-readable error code (e.g., "NOT_FOUND").
        message: Human-readable error description.
        details: Optional dict with field-level or contextual information.
    """

    def __init__(
        self,
        *,
        code: str,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        self.code: str = code
        self.message: str = message
        self.details: dict[str, object] | None = details
        super().__init__(message)

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


class NotFoundError(ChassisException):
    """Resource not found. Maps to HTTP 404."""

    def __init__(
        self,
        *,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        super().__init__(code="NOT_FOUND", message=message, details=details)


class ValidationError(ChassisException):
    """Request validation failed. Maps to HTTP 422."""

    def __init__(
        self,
        *,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        super().__init__(code="VALIDATION_ERROR", message=message, details=details)


class UnauthorizedError(ChassisException):
    """Authentication required or failed. Maps to HTTP 401."""

    def __init__(
        self,
        *,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        super().__init__(code="UNAUTHORIZED", message=message, details=details)


class ForbiddenError(ChassisException):
    """Authenticated but insufficient permissions. Maps to HTTP 403."""

    def __init__(
        self,
        *,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        super().__init__(code="FORBIDDEN", message=message, details=details)


class ConflictError(ChassisException):
    """Resource conflict (e.g., duplicate). Maps to HTTP 409."""

    def __init__(
        self,
        *,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        super().__init__(code="CONFLICT", message=message, details=details)


class InternalError(ChassisException):
    """Unexpected internal error. Maps to HTTP 500."""

    def __init__(
        self,
        *,
        message: str,
        details: dict[str, object] | None = None,
    ) -> None:
        super().__init__(code="INTERNAL_ERROR", message=message, details=details)


_STATUS_MAP: dict[str, int] = {
    "NOT_FOUND": 404,
    "VALIDATION_ERROR": 422,
    "UNAUTHORIZED": 401,
    "FORBIDDEN": 403,
    "CONFLICT": 409,
    "INTERNAL_ERROR": 500,
}


async def _chassis_exception_handler(
    _request: Request,
    exc: ChassisException,
) -> JSONResponse:
    status_code: int = _STATUS_MAP.get(exc.code, 500)
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            }
        },
    )


async def _unhandled_exception_handler(
    _request: Request,
    _exc: Exception,
) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
                "details": None,
            }
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register chassis exception handlers on a FastAPI app.

    Catches ChassisException and renders the standard error envelope.
    Unhandled exceptions are caught and returned as 500 InternalError.
    """
    app.add_exception_handler(ChassisException, _chassis_exception_handler)
    app.add_exception_handler(Exception, _unhandled_exception_handler)
