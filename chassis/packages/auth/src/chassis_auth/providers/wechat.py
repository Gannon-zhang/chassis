from __future__ import annotations

import urllib.parse

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import TokenPair, UserInfo


class WeChatProvider:
    """WeChat Open Platform OAuth 2.0 provider.

    Uses WeChat's QR code login flow. Returns `openid` and `unionid`
    in the token response.

    Args:
        appid: WeChat Open Platform AppID.
        secret: WeChat Open Platform AppSecret.
    """

    AUTHORIZE_URL: str = "https://open.weixin.qq.com/connect/qrconnect"
    TOKEN_URL: str = "https://api.weixin.qq.com/sns/oauth2/access_token"
    USERINFO_URL: str = "https://api.weixin.qq.com/sns/userinfo"

    def __init__(self, *, appid: str, secret: str) -> None:
        self._appid: str = appid
        self._secret: str = secret

    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        """Build WeChat's QR code authorization URL."""
        params: dict[str, str] = {
            "appid": self._appid,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "snsapi_login",
            "state": state,
        }
        return f"{self.AUTHORIZE_URL}?{urllib.parse.urlencode(params)}#wechat_redirect"

    async def exchange_code(self, code: str, _redirect_uri: str) -> TokenPair:
        """Exchange authorization code for access token and openid."""
        params: dict[str, str] = {
            "appid": self._appid,
            "secret": self._secret,
            "code": code,
            "grant_type": "authorization_code",
        }
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(self.TOKEN_URL, params=params)
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message="Failed to exchange WeChat authorization code",
                details={"error": str(err)},
            ) from err

        if "errcode" in body and int(str(body["errcode"])) != 0:
            raise ChassisException(
                code="AUTH_CODE_EXCHANGE_FAILED",
                message=f"WeChat token exchange failed: {body.get('errmsg', 'unknown')}",
                details=body,
            )

        return TokenPair(
            access_token=str(body["access_token"]),
            refresh_token=str(body.get("refresh_token", body["access_token"])),
            expires_in=body.get("expires_in") if isinstance(body.get("expires_in"), int) else None,  # type: ignore[arg-type]
        )

    async def refresh_token(self, refresh_token: str) -> TokenPair | None:
        """WeChat access tokens are long-lived. Refresh not typically needed."""
        return TokenPair(access_token=refresh_token)

    async def get_user_info(self, access_token: str) -> UserInfo:
        """Retrieve WeChat user profile. Requires openid from token exchange."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self.USERINFO_URL,
                    params={"access_token": access_token, "openid": "me"},
                )
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message="Failed to retrieve WeChat user info",
                details={"error": str(err)},
            ) from err

        if "errcode" in body and int(str(body["errcode"])) != 0:
            raise ChassisException(
                code="AUTH_USER_INFO_FAILED",
                message=f"WeChat user info failed: {body.get('errmsg', 'unknown')}",
                details=body,
            )

        nickname: str | None = (
            body.get("nickname") if isinstance(body.get("nickname"), str) else None
        )  # type: ignore[assignment]
        return UserInfo(
            provider_id=str(body.get("openid", body.get("unionid", ""))),
            name=nickname,
            raw=body,
        )
