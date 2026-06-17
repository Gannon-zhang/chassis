from __future__ import annotations

import pytest
from chassis_auth.providers.sms.aliyun import AliyunSmsProvider
from chassis_auth.providers.sms.tencent import TencentSmsProvider
from chassis_auth.providers.sms.twilio import TwilioSmsProvider
from chassis_auth.verification import BaseCodeProvider
from chassis_core.exceptions import ChassisException


class TestAliyunSmsProvider:
    @pytest.fixture
    def provider(self) -> AliyunSmsProvider:
        return AliyunSmsProvider(
            access_key_id="test-key",
            access_key_secret="test-secret",
            sign_name="TestApp",
            template_code="SMS_123456",
        )

    def test_extends_base_code_provider(self, provider: AliyunSmsProvider) -> None:
        assert isinstance(provider, BaseCodeProvider)

    def test_get_or_create_user(self, provider: AliyunSmsProvider) -> None:
        import asyncio

        async def call() -> None:
            user = await provider.get_or_create_user("13800138000")
            assert user.provider_id == "phone:13800138000"

        asyncio.run(call())

    @pytest.mark.asyncio
    async def test_send_with_invalid_credentials_raises(self, provider: AliyunSmsProvider) -> None:
        with pytest.raises(ChassisException) as exc:
            await provider._send("13800138000", "123456")
        assert exc.value.code == "SMS_SEND_FAILED"


class TestTencentSmsProvider:
    @pytest.fixture
    def provider(self) -> TencentSmsProvider:
        return TencentSmsProvider(
            secret_id="test-id",
            secret_key="test-key",
            app_id="1400000000",
            sign_name="TestApp",
            template_id="123456",
        )

    def test_extends_base_code_provider(self, provider: TencentSmsProvider) -> None:
        assert isinstance(provider, BaseCodeProvider)

    def test_get_or_create_user(self, provider: TencentSmsProvider) -> None:
        import asyncio

        async def call() -> None:
            user = await provider.get_or_create_user("13800138000")
            assert user.provider_id == "phone:13800138000"

        asyncio.run(call())

    @pytest.mark.asyncio
    async def test_send_with_invalid_credentials_raises(self, provider: TencentSmsProvider) -> None:
        with pytest.raises(ChassisException) as exc:
            await provider._send("13800138000", "123456")
        assert exc.value.code == "SMS_SEND_FAILED"


class TestTwilioSmsProvider:
    @pytest.fixture
    def provider(self) -> TwilioSmsProvider:
        return TwilioSmsProvider(
            account_sid="AC123456",
            auth_token="test-token",
            from_number="+1234567890",
        )

    def test_extends_base_code_provider(self, provider: TwilioSmsProvider) -> None:
        assert isinstance(provider, BaseCodeProvider)

    def test_get_or_create_user(self, provider: TwilioSmsProvider) -> None:
        import asyncio

        async def call() -> None:
            user = await provider.get_or_create_user("+8613800138000")
            assert user.provider_id == "phone:+8613800138000"

        asyncio.run(call())

    @pytest.mark.asyncio
    async def test_send_with_invalid_credentials_raises(self, provider: TwilioSmsProvider) -> None:
        with pytest.raises(ChassisException) as exc:
            await provider._send("+8613800138000", "123456")
        assert exc.value.code == "SMS_SEND_FAILED"
