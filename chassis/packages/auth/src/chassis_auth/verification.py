from __future__ import annotations

import secrets
import time
from collections.abc import Callable, Coroutine
from typing import Any

from chassis_auth.models import UserInfo


class PhoneCodeProvider:
    """Phone number verification code provider.

    Generates 6-digit codes, stores them in memory with TTL.
    Delegates actual SMS sending to a business-provided callback.

    Args:
        send_sms: Async callback(phone: str, code: str) -> None.
            Business implements this using Twilio, Aliyun SMS, etc.
        code_ttl: Code validity in seconds (default 300 = 5 min).
        code_length: Number of digits in the code (default 6).
    """

    def __init__(
        self,
        *,
        send_sms: Callable[[str, str], Coroutine[Any, Any, None]],
        code_ttl: int = 300,
        code_length: int = 6,
    ) -> None:
        self._send_sms: Callable[[str, str], Coroutine[Any, Any, None]] = send_sms
        self._code_ttl: int = code_ttl
        self._code_length: int = code_length
        self._codes: dict[str, str] = {}
        self._targets: dict[str, str] = {}
        self._expiry: dict[str, float] = {}
        self._rate_limit: dict[str, float] = {}

    async def send_code(self, target: str) -> str:
        """Generate and send a verification code. Returns a send_id."""
        # Rate limit: 1 per 60 seconds per target
        now: float = time.monotonic()
        last_sent: float | None = self._rate_limit.get(target)
        if last_sent is not None and now - last_sent < 60:
            # Return existing send_id if still valid
            for sid, t in self._targets.items():
                if t == target and self._expiry.get(sid, 0) > now:
                    return sid

        code: str = "".join(str(secrets.randbelow(10)) for _ in range(self._code_length))
        send_id: str = secrets.token_urlsafe(16)

        self._codes[send_id] = code
        self._targets[send_id] = target
        self._expiry[send_id] = now + self._code_ttl
        self._rate_limit[target] = now

        await self._send_sms(target, code)
        return send_id

    async def verify_code(self, send_id: str, code: str) -> bool:
        """Verify the code. Returns True if valid and not expired."""
        now: float = time.monotonic()
        if send_id not in self._codes:
            return False
        if self._expiry.get(send_id, 0) < now:
            del self._codes[send_id]
            return False
        stored: str = self._codes[send_id]
        valid: bool = secrets.compare_digest(stored, code)
        if valid:
            # One-time use: remove after successful verification
            del self._codes[send_id]
            del self._targets[send_id]
            del self._expiry[send_id]
        return valid

    def get_target(self, send_id: str) -> str:
        """Get the phone number associated with a send_id."""
        return self._targets.get(send_id, "")

    async def get_or_create_user(self, target: str) -> UserInfo:
        """Get or create a user by phone number."""
        return UserInfo(
            provider_id=f"phone:{target}",
            name=target,
        )


class EmailCodeProvider:
    """Email verification code provider.

    Generates 6-digit codes, stores them in memory with TTL.
    Delegates actual email sending to a business-provided callback.

    Args:
        send_email: Async callback(email: str, code: str) -> None.
            Business implements this using SMTP, SendGrid, etc.
        code_ttl: Code validity in seconds (default 600 = 10 min).
        code_length: Number of digits in the code (default 6).
    """

    def __init__(
        self,
        *,
        send_email: Callable[[str, str], Coroutine[Any, Any, None]],
        code_ttl: int = 600,
        code_length: int = 6,
    ) -> None:
        self._send_email: Callable[[str, str], Coroutine[Any, Any, None]] = send_email
        self._code_ttl: int = code_ttl
        self._code_length: int = code_length
        self._codes: dict[str, str] = {}
        self._targets: dict[str, str] = {}
        self._expiry: dict[str, float] = {}
        self._rate_limit: dict[str, float] = {}

    async def send_code(self, target: str) -> str:
        """Generate and send a verification code. Returns a send_id."""
        now: float = time.monotonic()
        last_sent: float | None = self._rate_limit.get(target)
        if last_sent is not None and now - last_sent < 60:
            for sid, t in self._targets.items():
                if t == target and self._expiry.get(sid, 0) > now:
                    return sid

        code: str = "".join(str(secrets.randbelow(10)) for _ in range(self._code_length))
        send_id: str = secrets.token_urlsafe(16)

        self._codes[send_id] = code
        self._targets[send_id] = target
        self._expiry[send_id] = now + self._code_ttl
        self._rate_limit[target] = now

        await self._send_email(target, code)
        return send_id

    async def verify_code(self, send_id: str, code: str) -> bool:
        """Verify the code. Returns True if valid and not expired."""
        now: float = time.monotonic()
        if send_id not in self._codes:
            return False
        if self._expiry.get(send_id, 0) < now:
            del self._codes[send_id]
            return False
        stored: str = self._codes[send_id]
        valid: bool = secrets.compare_digest(stored, code)
        if valid:
            del self._codes[send_id]
            del self._targets[send_id]
            del self._expiry[send_id]
        return valid

    def get_target(self, send_id: str) -> str:
        """Get the email associated with a send_id."""
        return self._targets.get(send_id, "")

    async def get_or_create_user(self, target: str) -> UserInfo:
        """Get or create a user by email."""
        return UserInfo(
            provider_id=f"email:{target}",
            email=target,
            name=target.split("@")[0],
        )
