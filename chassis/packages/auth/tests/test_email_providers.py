from __future__ import annotations

import pytest
from chassis_auth.providers.email.sendgrid import SendGridEmailProvider
from chassis_auth.providers.email.smtp import SmtpEmailProvider
from chassis_auth.verification import BaseCodeProvider
from chassis_core.exceptions import ChassisException


class TestSmtpEmailProvider:
    @pytest.fixture
    def provider(self) -> SmtpEmailProvider:
        return SmtpEmailProvider(
            hostname="smtp.example.com",
            username="user@example.com",
            password="test-pass",
            from_email="noreply@example.com",
        )

    def test_extends_base_code_provider(self, provider: SmtpEmailProvider) -> None:
        assert isinstance(provider, BaseCodeProvider)

    def test_get_or_create_user(self, provider: SmtpEmailProvider) -> None:
        import asyncio

        async def call() -> None:
            user = await provider.get_or_create_user("user@example.com")
            assert user.provider_id == "email:user@example.com"
            assert user.email == "user@example.com"

        asyncio.run(call())


class TestSendGridEmailProvider:
    @pytest.fixture
    def provider(self) -> SendGridEmailProvider:
        return SendGridEmailProvider(
            api_key="SG.test-key",
            from_email="noreply@example.com",
        )

    def test_extends_base_code_provider(self, provider: SendGridEmailProvider) -> None:
        assert isinstance(provider, BaseCodeProvider)

    def test_get_or_create_user(self, provider: SendGridEmailProvider) -> None:
        import asyncio

        async def call() -> None:
            user = await provider.get_or_create_user("user@example.com")
            assert user.provider_id == "email:user@example.com"

        asyncio.run(call())

    @pytest.mark.asyncio
    async def test_send_with_invalid_credentials_raises(
        self, provider: SendGridEmailProvider
    ) -> None:
        with pytest.raises(ChassisException) as exc:
            await provider._send("user@example.com", "123456")
        assert exc.value.code == "EMAIL_SEND_FAILED"
