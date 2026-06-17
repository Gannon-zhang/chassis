## ADDED Requirements

### Requirement: ChassisConfig reads from environment

The system SHALL provide a `ChassisConfig` class based on Pydantic `BaseSettings`
that reads configuration from environment variables prefixed with `CHASSIS_`.

#### Scenario: Config reads database URL from environment

- **WHEN** the environment variable `CHASSIS_DATABASE_URL` is set to `"postgresql://localhost/db"`
- **THEN** `ChassisConfig().database_url` returns `"postgresql://localhost/db"`

#### Scenario: Config uses default value when env is unset

- **WHEN** the environment variable `CHASSIS_DATABASE_URL` is not set
- **THEN** `ChassisConfig().database_url` returns the default `"sqlite+aiosqlite:///./chassis.db"`

### Requirement: ChassisConfig validates field types

The system SHALL validate all config fields at construction time and raise
a `ValidationError` for invalid values.

#### Scenario: Invalid integer field raises error

- **WHEN** `ChassisConfig` is constructed with `port="not-a-number"`
- **THEN** a Pydantic `ValidationError` is raised

### Requirement: ChassisConfig is extensible by business projects

The system SHALL allow business projects to subclass `ChassisConfig` and add
their own settings fields. The base model MUST use `extra = "allow"`.

#### Scenario: Business project adds custom field

- **WHEN** a business project defines `class MyConfig(ChassisConfig): stripe_api_key: str`
- **THEN** `MyConfig(stripe_api_key="sk_...").stripe_api_key` returns `"sk_..."`

### Requirement: ChassisConfig provides common settings fields

The system SHALL provide the following fields on `ChassisConfig`:
`database_url: str`, `redis_url: str | None`, `debug: bool`, `environment: Literal["development", "production", "test"]`.

#### Scenario: Default environment is development

- **WHEN** `ChassisConfig()` is constructed with no arguments
- **THEN** `config.environment` returns `"development"`

#### Scenario: Production config sets environment to production

- **WHEN** `CHASSIS_ENVIRONMENT=production` is set
- **THEN** `ChassisConfig().environment` returns `"production"`
