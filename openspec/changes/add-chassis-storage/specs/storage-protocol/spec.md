## ADDED Requirements

### Requirement: StorageBackend Protocol defines async file operations

The system SHALL provide a `StorageBackend` Protocol with async methods:
`store`, `get`, `delete`, `exists`, and `url`.

#### Scenario: Backend implements all methods

- **WHEN** a class implements all five StorageBackend methods
- **THEN** it satisfies the Protocol without explicit inheritance

### Requirement: store saves a file and returns metadata

The system SHALL provide `store(filename, content, content_type) -> StoredFile`
that saves binary data and returns metadata.

#### Scenario: Store a file

- **WHEN** `store("photo.jpg", b"image-data", "image/jpeg")` is called
- **THEN** a `StoredFile` is returned with `filename="photo.jpg"`, `size=10`,
  `content_type="image/jpeg"`, and a unique `id`

### Requirement: get retrieves file content

The system SHALL provide `get(file_id) -> bytes | None` that returns file
content or None if not found.

#### Scenario: Get existing file

- **WHEN** a file was previously stored with id "abc"
- **THEN** `get("abc")` returns the original bytes

### Requirement: delete removes a file

The system SHALL provide `delete(file_id) -> bool` that removes a file.
Returns True if deleted, False if not found.

#### Scenario: Delete existing file

- **WHEN** a file is deleted
- **THEN** `exists(file_id)` returns `False` afterwards
