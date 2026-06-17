from __future__ import annotations

from collections.abc import Awaitable, Callable

from chassis_core.exceptions import ChassisException
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse, RedirectResponse

from chassis_auth.manager import AuthManager
from chassis_auth.models import AuthState, TokenPair, UserInfo


def setup_auth(
    app: FastAPI,
    *,
    manager: AuthManager,
    on_auth_success: Callable[[UserInfo, TokenPair], Awaitable[JSONResponse]],
) -> None:
    """Register OAuth login and callback routes on a FastAPI app."""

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
        return await on_auth_success(user_info, tokens)
