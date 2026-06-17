## ADDED Requirements

### Requirement: setup_auth registers login and callback routes

The system SHALL provide `setup_auth(app, providers, on_auth_success)` that
registers `/auth/{provider}/login` and `/auth/{provider}/callback` routes.

#### Scenario: Login route redirects to provider

- **WHEN** a user visits `/auth/google/login?redirect_uri=https://app.com/callback`
- **THEN** the response is a 302 redirect to Google's OAuth authorization URL

#### Scenario: Login route for unknown provider returns 404

- **WHEN** a user visits `/auth/unknown/login`
- **THEN** the response is 404 with code `"PROVIDER_NOT_FOUND"`

### Requirement: Callback route exchanges code and calls on_auth_success

The system SHALL handle the OAuth callback by validating state, exchanging
the code for tokens, retrieving user info, and calling the business-provided
`on_auth_success` callback.

#### Scenario: Successful callback

- **WHEN** a valid OAuth callback is received with matching state and valid code
- **THEN** `on_auth_success(user_info, token_pair)` is called
- **AND** the response is 200 with `{"status": "authenticated"}`

#### Scenario: Callback with invalid state returns 400

- **WHEN** a callback is received with tampered or missing state parameter
- **THEN** the response is 400 with code `"INVALID_STATE"`

#### Scenario: Callback with invalid code returns 400

- **WHEN** a callback is received with valid state but invalid/expired code
- **THEN** the response is 400 with code `"AUTH_CODE_EXCHANGE_FAILED"`

### Requirement: on_auth_success is user-defined

The system SHALL require a callback function `on_auth_success(user_info: UserInfo, token_pair: TokenPair) -> Response`
that the business project provides to handle successful authentication.

#### Scenario: Business project handles auth success

- **WHEN** authentication succeeds
- **THEN** the business-provided `on_auth_success` callback is invoked with
  `UserInfo` and `TokenPair`, and the business decides the response (redirect, JSON, etc.)
