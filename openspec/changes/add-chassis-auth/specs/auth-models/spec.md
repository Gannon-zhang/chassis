## ADDED Requirements

### Requirement: TokenPair represents OAuth token response

The system SHALL provide a `TokenPair` Pydantic model with `access_token: str`,
`refresh_token: str | None`, `token_type: str`, and `expires_in: int | None`.

#### Scenario: TokenPair with refresh token

- **WHEN** `TokenPair(access_token="abc", refresh_token="xyz", token_type="Bearer", expires_in=3600)` is created
- **THEN** all fields are accessible with correct types

#### Scenario: TokenPair without refresh token

- **WHEN** `TokenPair(access_token="abc", token_type="Bearer")` is created
- **THEN** `refresh_token` defaults to `None` and `expires_in` defaults to `None`

### Requirement: UserInfo represents provider-agnostic user profile

The system SHALL provide a `UserInfo` Pydantic model with `provider_id: str`,
`email: str | None`, `name: str | None`, and `raw: dict[str, object]`.

#### Scenario: UserInfo with complete data

- **WHEN** `UserInfo(provider_id="123", email="user@example.com", name="Alice")` is created
- **THEN** all fields are accessible and `raw` defaults to empty dict

#### Scenario: UserInfo raw contains provider-specific data

- **WHEN** `UserInfo(provider_id="123", raw={"sub": "123", "picture": "https://..."})` is created
- **THEN** `raw` contains the provider-specific fields for business use

### Requirement: AuthState represents OAuth state parameter

The system SHALL provide an `AuthState` Pydantic model with `provider: str`,
`created_at: float`, and `nonce: str` for OAuth state management.

#### Scenario: AuthState serializes to JSON for state token

- **WHEN** `AuthState(provider="google", created_at=1234567890.0, nonce="abc123")` is serialized
- **THEN** the JSON can be HMAC-signed and encoded as a state URL parameter
