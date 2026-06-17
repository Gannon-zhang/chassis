from __future__ import annotations

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class ChassisConfig(BaseSettings):
    """Typed configuration for all chassis packages.

    Reads from environment variables prefixed with CHASSIS_.
    Business projects subclass this to add their own settings.
    """

    model_config: SettingsConfigDict = SettingsConfigDict(
        env_prefix="CHASSIS_",
        extra="allow",
    )

    database_url: str = "sqlite+aiosqlite:///./chassis.db"
    redis_url: str | None = None
    debug: bool = False
    environment: Literal["development", "production", "test"] = "development"
