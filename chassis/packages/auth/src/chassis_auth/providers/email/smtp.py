from __future__ import annotations

from email.mime.text import MIMEText

import aiosmtplib
from chassis_core.exceptions import ChassisException

from chassis_auth.models import UserInfo
from chassis_auth.verification import BaseCodeProvider


class SmtpEmailProvider(BaseCodeProvider):
    """SMTP email provider.

    Uses aiosmtplib for async SMTP. Works with any SMTP server
    (Gmail, QQ Mail, custom, etc.).

    Args:
        hostname: SMTP server hostname (e.g., smtp.gmail.com).
        port: SMTP port (default 587 for TLS).
        username: SMTP username/email.
        password: SMTP password or app password.
        use_tls: Use STARTTLS (default True).
        from_email: Sender email address.
    """

    def __init__(
        self,
        *,
        hostname: str,
        port: int = 587,
        username: str,
        password: str,
        use_tls: bool = True,
        from_email: str,
        code_ttl: int = 600,
    ) -> None:
        super().__init__(code_ttl=code_ttl)
        self._hostname: str = hostname
        self._port: int = port
        self._username: str = username
        self._password: str = password
        self._use_tls: bool = use_tls
        self._from_email: str = from_email

    async def _send(self, target: str, code: str) -> None:
        msg: MIMEText = MIMEText(
            f"Your verification code is: {code}\n\n"
            f"This code will expire in {self._code_ttl // 60} minutes."
        )
        msg["Subject"] = "Your Verification Code"
        msg["From"] = self._from_email
        msg["To"] = target

        try:
            smtp: aiosmtplib.SMTP = aiosmtplib.SMTP(
                hostname=self._hostname,
                port=self._port,
                use_tls=self._use_tls,
            )
            await smtp.connect()
            await smtp.login(self._username, self._password)
            await smtp.send_message(msg)
            await smtp.quit()
        except Exception as err:
            raise ChassisException(
                code="EMAIL_SEND_FAILED",
                message="Failed to send email via SMTP",
                details={"error": str(err)},
            ) from err

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(
            provider_id=f"email:{target}",
            email=target,
            name=target.split("@")[0],
        )
