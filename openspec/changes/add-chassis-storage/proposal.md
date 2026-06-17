## Why

Business projects need file storage — uploads, downloads, and management.
Without a unified storage abstraction, each project integrates S3, local FS,
or other backends independently. `chassis-storage` provides a pluggable
`StorageBackend` Protocol with built-in local and S3 implementations.

## What Changes

- **New package**: `chassis-storage` — depends on `chassis-core`
- **New capability**: `StorageBackend` Protocol — async store, get, delete, exists
- **New capability**: `LocalBackend` — filesystem-based storage
- **New capability**: `S3Backend` — S3-compatible object storage
- **New capability**: `setup_storage()` — configures backend from `ChassisConfig`

## Capabilities

### New Capabilities

- `storage-protocol`: `StorageBackend` Protocol with `store`, `get`, `delete`,
  `exists`, `url` methods. Returns `StoredFile` metadata on store.
- `local-backend`: `LocalBackend` storing files on the local filesystem.
  Configurable base directory. Generates random file names to prevent collisions.
- `s3-backend`: `S3Backend` using `aioboto3` for async S3 operations.
  Configurable bucket, region, prefix.

### Modified Capabilities

None.

## Impact

- Creates `chassis/packages/storage/src/chassis_storage/` with `protocols.py`,
  `models.py`, `backends/local.py`, `backends/s3.py`, `setup.py`
- Depends on: `chassis-core`
- Optional: `aioboto3` for S3 backend
- Tests use real filesystem (temp dir) for local, per-test cleanup
