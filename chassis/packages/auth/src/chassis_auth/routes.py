from __future__ import annotations

from collections.abc import Awaitable, Callable

from chassis_core.exceptions import ChassisException
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel

from chassis_auth.manager import AuthManager
from chassis_auth.models import AuthState, TokenPair, UserInfo
from chassis_auth.protocols import VerificationCodeProvider


class _PhoneSendRequest(BaseModel):
    phone: str


class _PhoneVerifyRequest(BaseModel):
    send_id: str
    code: str


class _EmailSendRequest(BaseModel):
    email: str


class _EmailVerifyRequest(BaseModel):
    send_id: str
    code: str


def setup_auth(
    app: FastAPI,
    *,
    manager: AuthManager | None = None,
    on_auth_success: Callable[[UserInfo, TokenPair], Awaitable[JSONResponse]] | None = None,
    phone_provider: VerificationCodeProvider | None = None,
    email_provider: VerificationCodeProvider | None = None,
) -> None:
    """Register auth routes on a FastAPI app.

    Supports OAuth providers (via AuthManager), phone verification,
    and email verification. At least one must be provided.

    Args:
        app: FastAPI application.
        manager: AuthManager with registered OAuth providers.
        on_auth_success: Callback called when OAuth authentication succeeds.
        phone_provider: PhoneCodeProvider for SMS verification.
        email_provider: EmailCodeProvider for email verification.
    """

    # OAuth routes
    if manager is not None:
        _setup_oauth_routes(app, manager, on_auth_success)

    # Phone verification routes
    if phone_provider is not None:
        _setup_phone_routes(app, phone_provider, on_auth_success)

    # Email verification routes
    if email_provider is not None:
        _setup_email_routes(app, email_provider, on_auth_success)


def _setup_oauth_routes(
    app: FastAPI,
    manager: AuthManager,
    on_auth_success: Callable[[UserInfo, TokenPair], Awaitable[JSONResponse]] | None,
) -> None:
    @app.get("/auth/{provider_name}/login")
    async def login(
        provider_name: str,
        redirect_uri: str = Query(...),
    ) -> RedirectResponse:
        try:
            url: str = manager.get_authorization_url(provider_name, redirect_uri)
        except ChassisException:
            return JSONResponse(
                status_code=404,
                content={
                    "error": {
                        "code": "PROVIDER_NOT_FOUND",
                        "message": f"Auth provider '{provider_name}' not found",
                        "details": None,
                    }
                },
            )
        return RedirectResponse(url=url, status_code=307)

    @app.get("/auth/{provider_name}/callback")
    async def callback(
        provider_name: str,
        code: str = Query(...),
        state: str = Query(default=""),
    ) -> JSONResponse:
        state_data: AuthState | None = manager.validate_state(state, provider_name)
        if state_data is None:
            return JSONResponse(
                status_code=400,
                content={
                    "error": {
                        "code": "INVALID_STATE",
                        "message": "Invalid or expired OAuth state parameter",
                        "details": None,
                    }
                },
            )

        redirect_uri: str = state_data.redirect_uri
        try:
            provider = manager.get_provider(provider_name)
            tokens: TokenPair = await provider.exchange_code(code, redirect_uri)
        except ChassisException as exc:
            return JSONResponse(
                status_code=400,
                content={
                    "error": {
                        "code": exc.code,
                        "message": exc.message,
                        "details": exc.details,
                    }
                },
            )

        user_info: UserInfo = await provider.get_user_info(tokens.access_token)
        if on_auth_success is not None:
            return await on_auth_success(user_info, tokens)
        return JSONResponse(content={"user": user_info.model_dump(), "tokens": tokens.model_dump()})


def _setup_phone_routes(
    app: FastAPI,
    phone_provider: VerificationCodeProvider,
    on_auth_success: Callable[[UserInfo, TokenPair], Awaitable[JSONResponse]] | None,
) -> None:
    @app.post("/auth/phone/send")
    async def phone_send(req: _PhoneSendRequest) -> JSONResponse:
        send_id: str = await phone_provider.send_code(req.phone)
        return JSONResponse(content={"send_id": send_id})

    @app.post("/auth/phone/verify")
    async def phone_verify(req: _PhoneVerifyRequest) -> JSONResponse:
        # Get target before verify (verify clears internal state on success)
        target: str = phone_provider.get_target(req.send_id)
        valid: bool = await phone_provider.verify_code(req.send_id, req.code)
        if not valid:
            return JSONResponse(
                status_code=400,
                content={
                    "error": {
                        "code": "INVALID_CODE",
                        "message": "Invalid or expired verification code",
                        "details": None,
                    }
                },
            )

        user_info: UserInfo = await phone_provider.get_or_create_user(target)
        tokens: TokenPair = TokenPair(access_token="phone_verified")
        if on_auth_success is not None:
            return await on_auth_success(user_info, tokens)
        return JSONResponse(content={"user": user_info.model_dump(), "tokens": tokens.model_dump()})


def _setup_email_routes(
    app: FastAPI,
    email_provider: VerificationCodeProvider,
    on_auth_success: Callable[[UserInfo, TokenPair], Awaitable[JSONResponse]] | None,
) -> None:
    @app.post("/auth/email/send")
    async def email_send(req: _EmailSendRequest) -> JSONResponse:
        send_id: str = await email_provider.send_code(req.email)
        return JSONResponse(content={"send_id": send_id})

    @app.post("/auth/email/verify")
    async def email_verify(req: _EmailVerifyRequest) -> JSONResponse:
        target_email: str = email_provider.get_target(req.send_id)
        valid: bool = await email_provider.verify_code(req.send_id, req.code)
        if not valid:
            return JSONResponse(
                status_code=400,
                content={
                    "error": {
                        "code": "INVALID_CODE",
                        "message": "Invalid or expired verification code",
                        "details": None,
                    }
                },
            )

        user_info: UserInfo = await email_provider.get_or_create_user(target_email)
        tokens: TokenPair = TokenPair(access_token="email_verified")
        if on_auth_success is not None:
            return await on_auth_success(user_info, tokens)
        return JSONResponse(content={"user": user_info.model_dump(), "tokens": tokens.model_dump()})
