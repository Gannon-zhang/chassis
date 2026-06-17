from __future__ import annotations

import hashlib
import hmac
import time
import urllib.parse
from uuid import uuid4

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import UserInfo
from chassis_auth.verification import BaseCodeProvider


class AliyunSmsProvider(BaseCodeProvider):
    """阿里云短信服务 provider.

    Uses Aliyun SMS REST API with HMAC-SHA1 signature.

    Args:
        access_key_id: Aliyun AccessKey ID.
        access_key_secret: Aliyun AccessKey Secret.
        sign_name: SMS signature name (registered in Aliyun console).
        template_code: SMS template code (e.g., SMS_123456).
    """

    _ENDPOINT: str = "https://dysmsapi.aliyuncs.com/"

    def __init__(
        self,
        *,
        access_key_id: str,
        access_key_secret: str,
        sign_name: str,
        template_code: str,
    ) -> None:
        super().__init__()
        self._access_key_id: str = access_key_id
        self._access_key_secret: str = access_key_secret
        self._sign_name: str = sign_name
        self._template_code: str = template_code

    async def _send(self, target: str, code: str) -> None:
        params: dict[str, str] = self._build_params(target, code)
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    self._ENDPOINT,
                    params=params,
                )
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="SMS_SEND_FAILED",
                message="Failed to send SMS via Aliyun",
                details={"error": str(err)},
            ) from err

        if body.get("Code") != "OK":
            raise ChassisException(
                code="SMS_SEND_FAILED",
                message=f"Aliyun SMS failed: {body.get('Message', 'unknown')}",
                details=body,
            )

    def _build_params(self, phone: str, code: str) -> dict[str, str]:
        params: dict[str, str] = {
            "AccessKeyId": self._access_key_id,
            "Action": "SendSms",
            "Format": "JSON",
            "PhoneNumbers": phone,
            "SignName": self._sign_name,
            "TemplateCode": self._template_code,
            "TemplateParam": f'{{"code":"{code}"}}',
            "SignatureMethod": "HMAC-SHA1",
            "SignatureVersion": "1.0",
            "SignatureNonce": str(uuid4()),
            "Timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "Version": "2017-05-25",
        }
        params["Signature"] = self._sign(params)
        return params

    def _sign(self, params: dict[str, str]) -> str:
        sorted_keys: list[str] = sorted(params.keys())
        query: str = "&".join(
            f"{urllib.parse.quote(k, safe='')}={urllib.parse.quote(params[k], safe='')}"
            for k in sorted_keys
        )
        encoded_query: str = urllib.parse.quote(query, safe="")
        string_to_sign: str = f"GET&{urllib.parse.quote('/', safe='')}&{encoded_query}"
        key: bytes = (self._access_key_secret + "&").encode()
        sig: str = hmac.new(key, string_to_sign.encode(), hashlib.sha1).digest().hex()  # type: ignore[arg-type]
        return sig

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(provider_id=f"phone:{target}", name=target)
