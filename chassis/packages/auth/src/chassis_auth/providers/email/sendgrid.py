from __future__ import annotations

import httpx
from chassis_core.exceptions import ChassisException

from chassis_auth.models import UserInfo
from chassis_auth.verification import BaseCodeProvider


class SendGridEmailProvider(BaseCodeProvider):
    """SendGrid email provider.

    Uses SendGrid Mail Send REST API.

    Args:
        api_key: SendGrid API key.
        from_email: Verified sender email address in SendGrid.
        code_ttl: Code validity in seconds (default 600).
    """

    _API_URL: str = "https://api.sendgrid.com/v3/mail/send"

    def __init__(
        self,
        *,
        api_key: str,
        from_email: str,
        code_ttl: int = 600,
    ) -> None:
        super().__init__(code_ttl=code_ttl)
        self._api_key: str = api_key
        self._from_email: str = from_email

    async def _send(self, target: str, code: str) -> None:
        payload: dict[str, object] = {
            "personalizations": [
                {
                    "to": [{"email": target}],
                    "subject": "Your Verification Code",
                }
            ],
            "from": {"email": self._from_email},
            "content": [
                {
                    "type": "text/plain",
                    "value": (
                        f"Your verification code is: {code}\n\n"
                        f"This code will expire in {self._code_ttl // 60} minutes."
                    ),
                }
            ],
        }
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self._API_URL,
                    json=payload,
                    headers={"Authorization": f"Bearer {self._api_key}"},
                )
        except Exception as err:
            raise ChassisException(
                code="EMAIL_SEND_FAILED",
                message="Failed to send email via SendGrid",
                details={"error": str(err)},
            ) from err

        if response.status_code >= 400:
            body: dict[str, object] = response.json() if response.text else {}
            raise ChassisException(
                code="EMAIL_SEND_FAILED",
                message=f"SendGrid failed: {body.get('errors', 'unknown')}",
                details=body,
            )

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(
            provider_id=f"email:{target}",
            email=target,
            name=target.split("@")[0],
        )
