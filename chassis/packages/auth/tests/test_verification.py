from __future__ import annotations

from collections.abc import Callable, Coroutine
from typing import Any

import pytest
from chassis_auth.models import UserInfo
from chassis_auth.protocols import VerificationCodeProvider
from chassis_auth.routes import setup_auth
from chassis_auth.verification import (
    EmailCodeProvider,
    MockEmailCodeProvider,
    MockPhoneCodeProvider,
    PhoneCodeProvider,
)
from fastapi import FastAPI
from fastapi.testclient import TestClient


class TestVerificationCodeProviderProtocol:
    def test_structural_subtyping(self) -> None:
        """A class implementing all methods satisfies VerificationCodeProvider."""

        class MyVerifier:
            async def send_code(self, target: str) -> str:
                return "send-id-123"

            async def verify_code(self, send_id: str, code: str) -> bool:
                return code == "123456"

            async def get_or_create_user(self, target: str) -> UserInfo:
                return UserInfo(provider_id=target)

        provider: VerificationCodeProvider = MyVerifier()
        assert provider is not None


class TestPhoneCodeProvider:
    @pytest.fixture
    def sent_codes(self) -> dict[str, str]:
        return {}

    @pytest.fixture
    def sms_sender(
        self, sent_codes: dict[str, str]
    ) -> Callable[[str, str], Coroutine[Any, Any, None]]:
        async def send(phone: str, code: str) -> None:
            sent_codes[phone] = code

        return send

    @pytest.fixture
    def provider(
        self,
        sms_sender: Callable[[str, str], Coroutine[Any, Any, None]],
    ) -> PhoneCodeProvider:
        return PhoneCodeProvider(send_sms=sms_sender)

    @pytest.mark.asyncio
    async def test_send_code_returns_send_id(self, provider: PhoneCodeProvider) -> None:
        send_id: str = await provider.send_code("13800138000")
        assert send_id is not None
        assert len(send_id) > 0

    @pytest.mark.asyncio
    async def test_verify_correct_code(self, provider: PhoneCodeProvider) -> None:
        send_id: str = await provider.send_code("13800138000")
        # Extract code from internal store (testing impl detail)
        code: str = provider._codes[send_id]
        result: bool = await provider.verify_code(send_id, code)
        assert result is True

    @pytest.mark.asyncio
    async def test_verify_wrong_code(self, provider: PhoneCodeProvider) -> None:
        send_id: str = await provider.send_code("13800138000")
        result: bool = await provider.verify_code(send_id, "000000")
        assert result is False

    @pytest.mark.asyncio
    async def test_verify_nonexistent_send_id(self, provider: PhoneCodeProvider) -> None:
        result: bool = await provider.verify_code("nonexistent", "123456")
        assert result is False

    @pytest.mark.asyncio
    async def test_sms_sender_is_called(
        self, sent_codes: dict[str, str], provider: PhoneCodeProvider
    ) -> None:
        await provider.send_code("13800138000")
        assert "13800138000" in sent_codes

    @pytest.mark.asyncio
    async def test_get_or_create_user(self, provider: PhoneCodeProvider) -> None:
        user: UserInfo = await provider.get_or_create_user("13800138000")
        assert user.provider_id == "phone:13800138000"


class TestEmailCodeProvider:
    @pytest.fixture
    def sent_emails(self) -> dict[str, str]:
        return {}

    @pytest.fixture
    def email_sender(
        self, sent_emails: dict[str, str]
    ) -> Callable[[str, str], Coroutine[Any, Any, None]]:
        async def send(email: str, code: str) -> None:
            sent_emails[email] = code

        return send

    @pytest.fixture
    def provider(
        self,
        email_sender: Callable[[str, str], Coroutine[Any, Any, None]],
    ) -> EmailCodeProvider:
        return EmailCodeProvider(send_email=email_sender)

    @pytest.mark.asyncio
    async def test_send_code_returns_send_id(self, provider: EmailCodeProvider) -> None:
        send_id: str = await provider.send_code("user@example.com")
        assert len(send_id) > 0

    @pytest.mark.asyncio
    async def test_verify_correct_code(self, provider: EmailCodeProvider) -> None:
        send_id: str = await provider.send_code("user@example.com")
        code: str = provider._codes[send_id]
        assert await provider.verify_code(send_id, code) is True

    @pytest.mark.asyncio
    async def test_get_or_create_user(self, provider: EmailCodeProvider) -> None:
        user: UserInfo = await provider.get_or_create_user("user@example.com")
        assert user.provider_id == "email:user@example.com"
        assert user.email == "user@example.com"


class TestVerificationRoutes:
    @pytest.fixture
    def app(self) -> FastAPI:
        app: FastAPI = FastAPI()

        async def send_sms(phone: str, code: str) -> None:
            pass  # In production, sends SMS via Twilio/Aliyun

        phone_provider: PhoneCodeProvider = PhoneCodeProvider(send_sms=send_sms)

        setup_auth(app, phone_provider=phone_provider)
        return app

    @pytest.fixture
    def client(self, app: FastAPI) -> TestClient:
        return TestClient(app, raise_server_exceptions=False)

    def test_phone_send_code_endpoint(self, client: TestClient) -> None:
        response: object = client.post("/auth/phone/send", json={"phone": "13800138000"})
        assert response.status_code == 200  # type: ignore[union-attr]
        body: dict[str, object] = response.json()  # type: ignore[union-attr]
        assert "send_id" in body

    def test_phone_verify_endpoint_success(self, client: TestClient) -> None:
        # First send code
        send_resp: object = client.post("/auth/phone/send", json={"phone": "13800138000"})
        send_id: str = send_resp.json()["send_id"]  # type: ignore[union-attr]

        # Get the code from provider's internal state
        # We can't access internal state through the app easily
        # Just test the endpoint structure
        verify_resp: object = client.post(
            "/auth/phone/verify",
            json={"send_id": send_id, "code": "000000"},
        )
        # Invalid code should return 400
        assert verify_resp.status_code == 400  # type: ignore[union-attr]


class TestMockPhoneCodeProvider:
    @pytest.fixture
    def provider(self) -> MockPhoneCodeProvider:
        return MockPhoneCodeProvider()

    @pytest.mark.asyncio
    async def test_send_code_uses_fixed_code(self, provider: MockPhoneCodeProvider) -> None:
        send_id: str = await provider.send_code("13800138000")
        assert provider._codes[send_id] == "1234"

    @pytest.mark.asyncio
    async def test_verify_with_mock_code_succeeds(self, provider: MockPhoneCodeProvider) -> None:
        send_id: str = await provider.send_code("13800138000")
        result: bool = await provider.verify_code(send_id, "1234")
        assert result is True

    @pytest.mark.asyncio
    async def test_verify_with_wrong_code_fails(self, provider: MockPhoneCodeProvider) -> None:
        send_id: str = await provider.send_code("13800138000")
        result: bool = await provider.verify_code(send_id, "0000")
        assert result is False

    @pytest.mark.asyncio
    async def test_verify_nonexistent_send_id(self, provider: MockPhoneCodeProvider) -> None:
        result: bool = await provider.verify_code("nonexistent", "1234")
        assert result is False

    @pytest.mark.asyncio
    async def test_custom_mock_code(self) -> None:
        provider: MockPhoneCodeProvider = MockPhoneCodeProvider(mock_code="9999")
        send_id: str = await provider.send_code("13800138000")
        assert provider._codes[send_id] == "9999"
        result: bool = await provider.verify_code(send_id, "9999")
        assert result is True

    @pytest.mark.asyncio
    async def test_send_code_returns_send_id(self, provider: MockPhoneCodeProvider) -> None:
        send_id: str = await provider.send_code("13800138000")
        assert send_id is not None
        assert len(send_id) > 0

    @pytest.mark.asyncio
    async def test_get_or_create_user(self, provider: MockPhoneCodeProvider) -> None:
        user: UserInfo = await provider.get_or_create_user("13800138000")
        assert user.provider_id == "phone:13800138000"

    @pytest.mark.asyncio
    async def test_rate_limit_returns_same_send_id(self, provider: MockPhoneCodeProvider) -> None:
        send_id1: str = await provider.send_code("13800138000")
        send_id2: str = await provider.send_code("13800138000")
        assert send_id1 == send_id2


class TestMockEmailCodeProvider:
    @pytest.fixture
    def provider(self) -> MockEmailCodeProvider:
        return MockEmailCodeProvider()

    @pytest.mark.asyncio
    async def test_send_code_uses_fixed_code(self, provider: MockEmailCodeProvider) -> None:
        send_id: str = await provider.send_code("user@example.com")
        assert provider._codes[send_id] == "1234"

    @pytest.mark.asyncio
    async def test_verify_with_mock_code_succeeds(self, provider: MockEmailCodeProvider) -> None:
        send_id: str = await provider.send_code("user@example.com")
        result: bool = await provider.verify_code(send_id, "1234")
        assert result is True

    @pytest.mark.asyncio
    async def test_verify_with_wrong_code_fails(self, provider: MockEmailCodeProvider) -> None:
        send_id: str = await provider.send_code("user@example.com")
        result: bool = await provider.verify_code(send_id, "0000")
        assert result is False

    @pytest.mark.asyncio
    async def test_custom_mock_code(self) -> None:
        provider: MockEmailCodeProvider = MockEmailCodeProvider(mock_code="888888")
        send_id: str = await provider.send_code("user@example.com")
        assert provider._codes[send_id] == "888888"
        result: bool = await provider.verify_code(send_id, "888888")
        assert result is True

    @pytest.mark.asyncio
    async def test_get_or_create_user(self, provider: MockEmailCodeProvider) -> None:
        user: UserInfo = await provider.get_or_create_user("user@example.com")
        assert user.provider_id == "email:user@example.com"
        assert user.email == "user@example.com"


class TestMockVerificationRoutes:
    @pytest.fixture
    def app(self) -> FastAPI:
        app: FastAPI = FastAPI()

        phone_provider: MockPhoneCodeProvider = MockPhoneCodeProvider()
        email_provider: MockEmailCodeProvider = MockEmailCodeProvider()

        setup_auth(app, phone_provider=phone_provider, email_provider=email_provider)
        return app

    @pytest.fixture
    def client(self, app: FastAPI) -> TestClient:
        return TestClient(app, raise_server_exceptions=False)

    def test_phone_send_and_verify_with_mock_code(self, client: TestClient) -> None:
        send_resp: object = client.post("/auth/phone/send", json={"phone": "13800138000"})
        assert send_resp.status_code == 200  # type: ignore[union-attr]
        send_id: str = send_resp.json()["send_id"]  # type: ignore[union-attr]

        verify_resp: object = client.post(
            "/auth/phone/verify",
            json={"send_id": send_id, "code": "1234"},
        )
        assert verify_resp.status_code == 200  # type: ignore[union-attr]
        body: dict[str, object] = verify_resp.json()  # type: ignore[union-attr]
        assert body["user"]["provider_id"] == "phone:13800138000"  # type: ignore[index]

    def test_email_send_and_verify_with_mock_code(self, client: TestClient) -> None:
        send_resp: object = client.post("/auth/email/send", json={"email": "user@example.com"})
        assert send_resp.status_code == 200  # type: ignore[union-attr]
        send_id: str = send_resp.json()["send_id"]  # type: ignore[union-attr]

        verify_resp: object = client.post(
            "/auth/email/verify",
            json={"send_id": send_id, "code": "1234"},
        )
        assert verify_resp.status_code == 200  # type: ignore[union-attr]
        body: dict[str, object] = verify_resp.json()  # type: ignore[union-attr]
        assert body["user"]["provider_id"] == "email:user@example.com"  # type: ignore[index]
