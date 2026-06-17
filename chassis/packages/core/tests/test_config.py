from __future__ import annotations

import os
from collections.abc import Generator
from typing import Any

import pytest
from chassis_core.config import ChassisConfig
from pydantic import ValidationError


@pytest.fixture
def clean_env() -> Generator[None, None, None]:
    """Remove chassis env vars before each test, restore after."""
    saved: dict[str, str] = {}
    chassis_keys: list[str] = [k for k in os.environ if k.startswith("CHASSIS_")]
    for key in chassis_keys:
        saved[key] = os.environ.pop(key)
    yield
    os.environ.update(saved)
    for key in chassis_keys:
        if key not in saved:
            os.environ.pop(key, None)


class TestChassisConfigEnvReading:
    def test_reads_database_url_from_environment(self, clean_env: None) -> None:
        os.environ["CHASSIS_DATABASE_URL"] = "postgresql://localhost/db"
        config: ChassisConfig = ChassisConfig()
        assert config.database_url == "postgresql://localhost/db"

    def test_uses_default_when_env_is_unset(self, clean_env: None) -> None:
        config: ChassisConfig = ChassisConfig()
        assert config.database_url == "sqlite+aiosqlite:///./chassis.db"

    def test_reads_redis_url_from_environment(self, clean_env: None) -> None:
        os.environ["CHASSIS_REDIS_URL"] = "redis://localhost:6379/0"
        config: ChassisConfig = ChassisConfig()
        assert config.redis_url == "redis://localhost:6379/0"

    def test_redis_url_default_is_none(self, clean_env: None) -> None:
        config: ChassisConfig = ChassisConfig()
        assert config.redis_url is None

    def test_reads_debug_from_environment(self, clean_env: None) -> None:
        os.environ["CHASSIS_DEBUG"] = "true"
        config: ChassisConfig = ChassisConfig()
        assert config.debug is True

    def test_debug_default_is_false(self, clean_env: None) -> None:
        config: ChassisConfig = ChassisConfig()
        assert config.debug is False

    def test_reads_environment_from_env(self, clean_env: None) -> None:
        os.environ["CHASSIS_ENVIRONMENT"] = "production"
        config: ChassisConfig = ChassisConfig()
        assert config.environment == "production"

    def test_environment_default_is_development(self, clean_env: None) -> None:
        config: ChassisConfig = ChassisConfig()
        assert config.environment == "development"


class TestChassisConfigValidation:
    def test_invalid_environment_value_raises_error(self, clean_env: None) -> None:
        os.environ["CHASSIS_ENVIRONMENT"] = "invalid"
        with pytest.raises(ValidationError):
            ChassisConfig()

    def test_invalid_debug_type_raises_error(self, clean_env: None) -> None:
        os.environ["CHASSIS_DEBUG"] = "not-a-bool"
        with pytest.raises(ValidationError):
            ChassisConfig()

    def test_direct_construction_with_values(self) -> None:
        config: ChassisConfig = ChassisConfig(
            database_url="postgresql://custom/db",
            debug=True,
            environment="production",
        )
        assert config.database_url == "postgresql://custom/db"
        assert config.debug is True
        assert config.environment == "production"


class TestChassisConfigExtensibility:
    def test_business_project_can_subclass_and_add_fields(self, clean_env: None) -> None:
        class MyConfig(ChassisConfig):
            stripe_api_key: str

        config: MyConfig = MyConfig(stripe_api_key="sk_test_123")
        assert config.stripe_api_key == "sk_test_123"
        assert config.database_url == "sqlite+aiosqlite:///./chassis.db"

    def test_subclass_inherits_environment_defaults(self, clean_env: None) -> None:
        class MyConfig(ChassisConfig):
            custom_field: str = "default_value"

        config: MyConfig = MyConfig(custom_field="custom")
        assert config.environment == "development"

    def test_extra_fields_are_allowed(self, clean_env: None) -> None:
        config: ChassisConfig = ChassisConfig(extra_field="surprise")  # type: ignore[call-arg]
        # extra="allow" means no ValidationError
        assert config.database_url == "sqlite+aiosqlite:///./chassis.db"


class TestChassisConfigEdgeCases:
    def test_explicit_none_redis_url(self, clean_env: None) -> None:
        config: ChassisConfig = ChassisConfig(redis_url=None)
        assert config.redis_url is None

    def test_empty_string_database_url_does_not_use_default(self, clean_env: None) -> None:
        os.environ["CHASSIS_DATABASE_URL"] = ""
        config: ChassisConfig = ChassisConfig()
        assert config.database_url == ""

    def test_all_env_vars_set_simultaneously(self, clean_env: None) -> None:
        os.environ["CHASSIS_DATABASE_URL"] = "postgresql://prod/db"
        os.environ["CHASSIS_REDIS_URL"] = "redis://cache:6379"
        os.environ["CHASSIS_DEBUG"] = "true"
        os.environ["CHASSIS_ENVIRONMENT"] = "production"
        config: ChassisConfig = ChassisConfig()
        assert config.database_url == "postgresql://prod/db"
        assert config.redis_url == "redis://cache:6379"
        assert config.debug is True
        assert config.environment == "production"

    def test_environment_values_are_case_sensitive(self, clean_env: None) -> None:
        os.environ["CHASSIS_ENVIRONMENT"] = "PRODUCTION"
        with pytest.raises(ValidationError):
            ChassisConfig()

    def test_model_dump_includes_all_fields(self) -> None:
        config: ChassisConfig = ChassisConfig()
        dumped: dict[str, Any] = config.model_dump()
        assert "database_url" in dumped
        assert "redis_url" in dumped
        assert "debug" in dumped
        assert "environment" in dumped

    def test_partial_override_keeps_other_defaults(self, clean_env: None) -> None:
        config: ChassisConfig = ChassisConfig(debug=True)
        assert config.debug is True
        assert config.environment == "development"
        assert config.redis_url is None
