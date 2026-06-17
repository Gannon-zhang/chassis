## Context

`chassis-storage` is the file storage module. It depends on `chassis-core`.
Uses Protocol-based backends for pluggability.

## Goals / Non-Goals

**Goals:**
- `StorageBackend` Protocol: async store/get/delete/exists/url
- `StoredFile` model: filename, size, content_type, path, url
- `LocalBackend`: real filesystem, configurable base dir
- `S3Backend`: async S3 via aioboto3
- `setup_storage()`: selects backend from config

**Non-Goals:**
- Multipart uploads (v2)
- Presigned URL generation (v2)
- Image resizing/processing
- CDN integration

## Decisions

### Decision 1: Binary data via `bytes`

All `store` methods accept `bytes`. For large files, streaming could be added
in v2. For v1, the simplicity of bytes is sufficient.

### Decision 2: Random file names in LocalBackend

`LocalBackend.store()` generates a UUID-based file name. The original filename
is stored in `StoredFile.filename` metadata. This prevents path traversal and
collisions.

### Decision 3: `StoredFile` as return value

`store()` returns a `StoredFile` Pydantic model with metadata:
- `id: str` — unique identifier
- `filename: str` — original filename
- `size: int` — file size in bytes
- `content_type: str` — MIME type
- `path: str` — backend-specific path/key

## Risks

- [Risk] S3 backend untestable without AWS credentials
  → Mitigation: Tests verify correct construction and config. Integration
  tests require AWS/MinIO setup documented in README.
