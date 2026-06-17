## ADDED Requirements

### Requirement: AuthProvider Protocol defines OAuth contract

The system SHALL provide an `AuthProvider` Protocol with four methods:
`get_authorization_url`, `exchange_code`, `refresh_token`, and `get_user_info`.

#### Scenario: Business implements AuthProvider structurally

- **WHEN** a business project defines a class with all four AuthProvider methods
  but does NOT inherit from AuthProvider
- **THEN** the class still satisfies the Protocol and can be registered with AuthManager

### Requirement: get_authorization_url returns provider's OAuth URL

The system SHALL require `get_authorization_url(redirect_uri: str, state: str) -> str`
that returns the provider's authorization endpoint URL with query parameters.

#### Scenario: Provider generates authorization URL

- **WHEN** `provider.get_authorization_url("https://app.com/callback", "state123")` is called
- **THEN** the returned URL includes the redirect_uri, state, and provider-specific client_id

### Requirement: exchange_code exchanges OAuth code for tokens

The system SHALL require `exchange_code(code: str, redirect_uri: str) -> TokenPair`
that exchanges an OAuth authorization code for access and refresh tokens.

#### Scenario: Successful code exchange

- **WHEN** a valid OAuth code is provided
- **THEN** the method returns a `TokenPair` with `access_token`, optional `refresh_token`, and `expires_in`

#### Scenario: Invalid code raises error

- **WHEN** an invalid or expired code is provided
- **THEN** a `ChassisException` with code `"AUTH_CODE_EXCHANGE_FAILED"` is raised

### Requirement: refresh_token refreshes an expired access token

The system SHALL require `refresh_token(refresh_token: str) -> TokenPair | None`
that returns a new token pair or None if refresh is not supported.

#### Scenario: Successful token refresh

- **WHEN** a valid refresh token is provided
- **THEN** a new `TokenPair` with fresh `access_token` is returned

#### Scenario: Provider does not support refresh

- **WHEN** the provider does not support token refresh
- **THEN** `None` is returned

### Requirement: get_user_info retrieves user profile

The system SHALL require `get_user_info(access_token: str) -> UserInfo`
that returns a provider-agnostic user profile.

#### Scenario: User info retrieved with valid token

- **WHEN** a valid access token is provided
- **THEN** `UserInfo` is returned with at least `provider_id`, `email`, and `name`
