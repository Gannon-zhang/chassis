from __future__ import annotations

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import UserInfo
from chassis_auth.verification import BaseCodeProvider


class TwilioSmsProvider(BaseCodeProvider):
    """Twilio SMS provider.

    Uses Twilio REST API with Basic auth.

    Args:
        account_sid: Twilio Account SID.
        auth_token: Twilio Auth Token.
        from_number: Twilio phone number (e.g., "+1234567890").
    """

    _BASE_URL: str = "https://api.twilio.com/2010-04-01"

    def __init__(
        self,
        *,
        account_sid: str,
        auth_token: str,
        from_number: str,
    ) -> None:
        super().__init__()
        self._account_sid: str = account_sid
        self._auth_token: str = auth_token
        self._from_number: str = from_number

    async def _send(self, target: str, code: str) -> None:
        url: str = f"{self._BASE_URL}/Accounts/{self._account_sid}/Messages.json"
        data: dict[str, str] = {
            "To": target,
            "From": self._from_number,
            "Body": f"Your verification code is: {code}",
        }
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    data=data,
                    auth=(self._account_sid, self._auth_token),
                )
                body: dict[str, object] = response.json()
        except Exception as err:
            raise ChassisException(
                code="SMS_SEND_FAILED",
                message="Failed to send SMS via Twilio",
                details={"error": str(err)},
            ) from err

        if response.status_code >= 400:
            raise ChassisException(
                code="SMS_SEND_FAILED",
                message=f"Twilio SMS failed: {body.get('message', 'unknown')}",
                details=body,
            )

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(provider_id=f"phone:{target}", name=target)
