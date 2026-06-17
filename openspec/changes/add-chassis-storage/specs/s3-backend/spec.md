## ADDED Requirements

### Requirement: S3Backend stores objects in S3

The system SHALL provide `S3Backend` with configurable bucket, region, and
prefix that stores objects in S3-compatible storage.

#### Scenario: S3Backend is constructable with config

- **WHEN** `S3Backend(bucket="my-bucket", region="us-east-1")` is created
- **THEN** the backend is initialized without errors

### Requirement: S3Backend generates object keys with prefix

The system SHALL prefix all object keys with the configured prefix and a
UUID to ensure uniqueness.

#### Scenario: Key generation with prefix

- **WHEN** a file is stored with prefix "uploads/"
- **THEN** the S3 key starts with "uploads/" followed by a UUID

### Requirement: setup_storage selects backend from config

The system SHALL provide `setup_storage(config) -> StorageBackend` that
returns `LocalBackend` by default or `S3Backend` when S3 config is present.

#### Scenario: Default to local

- **WHEN** no storage-specific config is provided
- **THEN** `setup_storage()` returns a `LocalBackend`

#### Scenario: S3 when configured

- **WHEN** `ChassisConfig` has S3 bucket configured
- **THEN** `setup_storage()` returns an `S3Backend`
