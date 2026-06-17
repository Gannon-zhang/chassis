## ADDED Requirements

### Requirement: LocalBackend stores files on filesystem

The system SHALL provide `LocalBackend` with a configurable base directory
that stores files as UUID-named files.

#### Scenario: Store and retrieve a file

- **WHEN** a file is stored via `LocalBackend` and then retrieved
- **THEN** the original bytes are returned

#### Scenario: Generated filename prevents collisions

- **WHEN** two files are stored with the same original filename
- **THEN** they get different `id` values (UUID-based names)

### Requirement: LocalBackend creates base directory if not exists

The system SHALL create the base directory if it does not exist when the
backend is initialized.

#### Scenario: Auto-create directory

- **WHEN** `LocalBackend(base_dir="/tmp/nonexistent/")` is created
- **THEN** the directory is created and files can be stored successfully
