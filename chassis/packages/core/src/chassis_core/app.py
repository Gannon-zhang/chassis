from __future__ import annotations

import time
from collections import defaultdict
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp


class CorsConfig(BaseModel):
    """CORS middleware configuration."""

    allow_origins: list[str]
    allow_methods: list[str] = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    allow_headers: list[str] = ["*"]
    allow_credentials: bool = True


class CspConfig(BaseModel):
    """Content Security Policy header configuration."""

    default_src: list[str] = ["'self'"]
    script_src: list[str] | None = None
    style_src: list[str] | None = None
    img_src: list[str] | None = None


class HstsConfig(BaseModel):
    """HTTP Strict Transport Security header configuration."""

    max_age: int = 31536000
    include_subdomains: bool = True


class RateLimitConfig(BaseModel):
    """In-memory rate limiting configuration."""

    max_requests: int
    window_seconds: int = 60


def _build_csp_header(config: CspConfig) -> str:
    parts: list[str] = [f"default-src {' '.join(config.default_src)}"]
    if config.script_src:
        parts.append(f"script-src {' '.join(config.script_src)}")
    if config.style_src:
        parts.append(f"style-src {' '.join(config.style_src)}")
    if config.img_src:
        parts.append(f"img-src {' '.join(config.img_src)}")
    return "; ".join(parts)


def _build_hsts_header(config: HstsConfig) -> str:
    header: str = f"max-age={config.max_age}"
    if config.include_subdomains:
        header += "; includeSubDomains"
    return header


class _CspMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, config: CspConfig) -> None:
        super().__init__(app)
        self._header_value: str = _build_csp_header(config)

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        response: Response = await call_next(request)
        response.headers["Content-Security-Policy"] = self._header_value
        return response


class _HstsMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, config: HstsConfig) -> None:
        super().__init__(app)
        self._header_value: str = _build_hsts_header(config)

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        response: Response = await call_next(request)
        response.headers["Strict-Transport-Security"] = self._header_value
        return response


class _RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, config: RateLimitConfig) -> None:
        super().__init__(app)
        self._max_requests: int = config.max_requests
        self._window_seconds: int = config.window_seconds
        self._store: defaultdict[str, list[float]] = defaultdict(list)

    @staticmethod
    def _get_client_ip(request: Request) -> str:
        forwarded: str | None = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        client = request.client
        if client:
            return client.host
        return "unknown"

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        ip: str = self._get_client_ip(request)
        now: float = time.monotonic()
        window_start: float = now - self._window_seconds

        # Prune old entries
        self._store[ip] = [t for t in self._store[ip] if t > window_start]

        if len(self._store[ip]) >= self._max_requests:
            return JSONResponse(
                status_code=429,
                content={
                    "error": {
                        "code": "RATE_LIMITED",
                        "message": "Too many requests. Please try again later.",
                        "details": None,
                    }
                },
            )

        self._store[ip].append(now)
        return await call_next(request)


def setup_security(
    app: FastAPI,
    *,
    cors: CorsConfig | None = None,
    csp: CspConfig | None = None,
    hsts: HstsConfig | None = None,
    rate_limit: RateLimitConfig | None = None,
) -> None:
    """Register security middleware on a FastAPI app.

    Middleware processes requests in order: CORS -> CSP -> HSTS -> Rate Limit.
    Registered in reverse order due to Starlette's wrapping semantics.
    Each middleware is only registered if its config is provided.
    """
    if rate_limit is not None:
        app.add_middleware(_RateLimitMiddleware, config=rate_limit)

    if hsts is not None:
        app.add_middleware(_HstsMiddleware, config=hsts)

    if csp is not None:
        app.add_middleware(_CspMiddleware, config=csp)

    if cors is not None:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=cors.allow_origins,
            allow_methods=cors.allow_methods,
            allow_headers=cors.allow_headers,
            allow_credentials=cors.allow_credentials,
        )
