from __future__ import annotations

import hashlib
import hmac
import time

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import UserInfo
from chassis_auth.verification import BaseCodeProvider


class TencentSmsProvider(BaseCodeProvider):
    """腾讯云短信服务 provider.

    Uses Tencent Cloud SMS REST API with TC3-HMAC-SHA256 signature.

    Args:
        secret_id: Tencent Cloud SecretId.
        secret_key: Tencent Cloud SecretKey.
        app_id: SMS application ID.
        sign_name: SMS signature (registered in Tencent console).
        template_id: SMS template ID.
    """

    _ENDPOINT: str = "https://sms.tencentcloudapi.com/"

    def __init__(
        self,
        *,
        secret_id: str,
        secret_key: str,
        app_id: str,
        sign_name: str,
        template_id: str,
    ) -> None:
        super().__init__()
        self._secret_id: str = secret_id
        self._secret_key: str = secret_key
        self._app_id: str = app_id
        self._sign_name: str = sign_name
        self._template_id: str = template_id

    async def _send(self, target: str, code: str) -> None:
        payload: str = (
            '{"PhoneNumberSet":["'
            + target
            + '"],"SmsSdkAppId":"'
            + self._app_id
            + '","SignName":"'
            + self._sign_name
            + '","TemplateId":"'
            + self._template_id
            + '","TemplateParamSet":["'
            + code
            + '"]}'
        )
        headers: dict[str, str] = self._build_headers(payload)
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(self._ENDPOINT, content=payload, headers=headers)
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="SMS_SEND_FAILED",
                message="Failed to send SMS via Tencent Cloud",
                details={"error": str(err)},
            ) from err

        resp: dict[str, object] | None = body.get("Response")  # type: ignore[assignment]
        if resp is None or resp.get("Error") is not None:
            err_info: dict[str, object] = resp.get("Error", {}) if resp else {}  # type: ignore[assignment]
            raise ChassisException(
                code="SMS_SEND_FAILED",
                message=f"Tencent SMS failed: {err_info.get('Message', 'unknown')}",
                details=body,
            )

    def _build_headers(self, payload: str) -> dict[str, str]:
        timestamp: int = int(time.time())
        date: str = time.strftime("%Y-%m-%d", time.gmtime(timestamp))
        service: str = "sms"
        host: str = "sms.tencentcloudapi.com"
        algorithm: str = "TC3-HMAC-SHA256"

        # Step 1: canonical request
        canonical_headers: str = f"content-type:application/json; charset=utf-8\nhost:{host}\n"
        signed_headers: str = "content-type;host"
        hashed_payload: str = hashlib.sha256(payload.encode()).hexdigest()
        canonical_request: str = (
            f"POST\n/\n\n{canonical_headers}\n{signed_headers}\n{hashed_payload}"
        )

        # Step 2: string to sign
        credential_scope: str = f"{date}/{service}/tc3_request"
        hashed_request: str = hashlib.sha256(canonical_request.encode()).hexdigest()
        string_to_sign: str = f"{algorithm}\n{timestamp}\n{credential_scope}\n{hashed_request}"

        # Step 3: signature
        def _hmac(key: bytes, msg: str) -> bytes:
            return hmac.new(key, msg.encode(), hashlib.sha256).digest()

        secret_date: bytes = _hmac(("TC3" + self._secret_key).encode(), date)
        secret_service: bytes = _hmac(secret_date, service)
        secret_signing: bytes = _hmac(secret_service, "tc3_request")
        signature: str = _hmac(secret_signing, string_to_sign).hex()

        # Step 4: authorization header
        authorization: str = (
            f"{algorithm} Credential={self._secret_id}/{credential_scope}, "
            f"SignedHeaders={signed_headers}, Signature={signature}"
        )

        return {
            "Authorization": authorization,
            "Content-Type": "application/json; charset=utf-8",
            "Host": host,
            "X-TC-Action": "SendSms",
            "X-TC-Timestamp": str(timestamp),
            "X-TC-Version": "2021-01-11",
        }

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(provider_id=f"phone:{target}", name=target)
