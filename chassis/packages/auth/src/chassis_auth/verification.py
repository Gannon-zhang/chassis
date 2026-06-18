from __future__ import annotations

import secrets
import time
from collections.abc import Callable, Coroutine
from typing import Any

from chassis_auth.models import UserInfo


class BaseCodeProvider:
    """Base class for verification code providers.

    Handles code generation, TTL, rate limiting, and verification.
    Subclasses override ``_send(target, code)`` to integrate with
    specific SMS/email services.

    Implements the ``VerificationCodeProvider`` Protocol.
    """

    def __init__(
        self,
        *,
        code_ttl: int = 300,
        code_length: int = 6,
        rate_limit_seconds: int = 60,
    ) -> None:
        self._code_ttl: int = code_ttl
        self._code_length: int = code_length
        self._rate_limit_seconds: int = rate_limit_seconds
        self._codes: dict[str, str] = {}
        self._targets: dict[str, str] = {}
        self._expiry: dict[str, float] = {}
        self._rate_limit: dict[str, float] = {}

    async def _send(self, target: str, code: str) -> None:
        """Send a verification code. Override in subclass."""
        raise NotImplementedError

    async def send_code(self, target: str) -> str:
        """Generate and send a verification code. Returns a send_id."""
        now: float = time.monotonic()
        last_sent: float | None = self._rate_limit.get(target)
        if last_sent is not None and now - last_sent < self._rate_limit_seconds:
            for sid, t in self._targets.items():
                if t == target and self._expiry.get(sid, 0) > now:
                    return sid

        code: str = "".join(str(secrets.randbelow(10)) for _ in range(self._code_length))
        send_id: str = secrets.token_urlsafe(16)

        self._codes[send_id] = code
        self._targets[send_id] = target
        self._expiry[send_id] = now + self._code_ttl
        self._rate_limit[target] = now

        await self._send(target, code)
        return send_id

    async def verify_code(self, send_id: str, code: str) -> bool:
        """Verify a code. Returns True if valid and not expired."""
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
        """Get the target (phone/email) associated with a send_id."""
        return self._targets.get(send_id, "")


class PhoneCodeProvider(BaseCodeProvider):
    """Phone verification with a custom SMS sender callback.

    Args:
        send_sms: Async callback(phone: str, code: str) -> None.
        code_ttl: Code validity in seconds (default 300).
    """

    def __init__(
        self,
        *,
        send_sms: Callable[[str, str], Coroutine[Any, Any, None]],
        code_ttl: int = 300,
    ) -> None:
        super().__init__(code_ttl=code_ttl)
        self._send_sms: Callable[[str, str], Coroutine[Any, Any, None]] = send_sms

    async def _send(self, target: str, code: str) -> None:
        await self._send_sms(target, code)

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(provider_id=f"phone:{target}", name=target)


class EmailCodeProvider(BaseCodeProvider):
    """Email verification with a custom email sender callback.

    Args:
        send_email: Async callback(email: str, code: str) -> None.
        code_ttl: Code validity in seconds (default 600).
    """

    def __init__(
        self,
        *,
        send_email: Callable[[str, str], Coroutine[Any, Any, None]],
        code_ttl: int = 600,
    ) -> None:
        super().__init__(code_ttl=code_ttl)
        self._send_email: Callable[[str, str], Coroutine[Any, Any, None]] = send_email

    async def _send(self, target: str, code: str) -> None:
        await self._send_email(target, code)

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(
            provider_id=f"email:{target}",
            email=target,
            name=target.split("@")[0],
        )


class MockPhoneCodeProvider(BaseCodeProvider):
    """Mock phone verification provider for debugging.

    Uses a fixed verification code (default ``"1234"``) and does not
    send real SMS messages. Rate limiting and TTL still apply.

    Args:
        mock_code: Fixed verification code (default ``"1234"``).
        code_ttl: Code validity in seconds (default 300).
        rate_limit_seconds: Minimum seconds between sends (default 60).
    """

    def __init__(
        self,
        *,
        mock_code: str = "1234",
        code_ttl: int = 300,
        rate_limit_seconds: int = 60,
    ) -> None:
        super().__init__(
            code_ttl=code_ttl,
            code_length=len(mock_code),
            rate_limit_seconds=rate_limit_seconds,
        )
        self._mock_code: str = mock_code

    async def _send(self, target: str, code: str) -> None:
        pass  # No-op: no real SMS sent in mock mode

    async def send_code(self, target: str) -> str:
        now: float = time.monotonic()
        last_sent: float | None = self._rate_limit.get(target)
        if last_sent is not None and now - last_sent < self._rate_limit_seconds:
            for sid, t in self._targets.items():
                if t == target and self._expiry.get(sid, 0) > now:
                    return sid

        code: str = self._mock_code
        send_id: str = secrets.token_urlsafe(16)

        self._codes[send_id] = code
        self._targets[send_id] = target
        self._expiry[send_id] = now + self._code_ttl
        self._rate_limit[target] = now

        return send_id

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(provider_id=f"phone:{target}", name=target)


class MockEmailCodeProvider(BaseCodeProvider):
    """Mock email verification provider for debugging.

    Uses a fixed verification code (default ``"1234"``) and does not
    send real emails. Rate limiting and TTL still apply.

    Args:
        mock_code: Fixed verification code (default ``"1234"``).
        code_ttl: Code validity in seconds (default 600).
        rate_limit_seconds: Minimum seconds between sends (default 60).
    """

    def __init__(
        self,
        *,
        mock_code: str = "1234",
        code_ttl: int = 600,
        rate_limit_seconds: int = 60,
    ) -> None:
        super().__init__(
            code_ttl=code_ttl,
            code_length=len(mock_code),
            rate_limit_seconds=rate_limit_seconds,
        )
        self._mock_code: str = mock_code

    async def _send(self, target: str, code: str) -> None:
        pass  # No-op: no real email sent in mock mode

    async def send_code(self, target: str) -> str:
        now: float = time.monotonic()
        last_sent: float | None = self._rate_limit.get(target)
        if last_sent is not None and now - last_sent < self._rate_limit_seconds:
            for sid, t in self._targets.items():
                if t == target and self._expiry.get(sid, 0) > now:
                    return sid

        code: str = self._mock_code
        send_id: str = secrets.token_urlsafe(16)

        self._codes[send_id] = code
        self._targets[send_id] = target
        self._expiry[send_id] = now + self._code_ttl
        self._rate_limit[target] = now

        return send_id

    async def get_or_create_user(self, target: str) -> UserInfo:
        return UserInfo(
            provider_id=f"email:{target}",
            email=target,
            name=target.split("@")[0],
        )
