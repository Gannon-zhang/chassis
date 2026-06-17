## 1. Storage models + Protocol

- [ ] 1.1 Write tests for StoredFile model — fields, defaults (RED)
- [ ] 1.2 Write tests for StorageBackend Protocol — structural subtyping (RED)
- [ ] 1.3 Implement StoredFile in `models.py` and StorageBackend in `protocols.py` (GREEN)

## 2. LocalBackend

- [ ] 2.1 Write tests for LocalBackend — store, get, delete, exists (RED)
- [ ] 2.2 Write tests for LocalBackend — auto-create dir, collision prevention, edge cases (RED)
- [ ] 2.3 Implement LocalBackend in `backends/local.py` (GREEN)

## 3. S3Backend + setup_storage

- [ ] 3.1 Write tests for S3Backend — construction, key generation (RED)
- [ ] 3.2 Implement S3Backend in `backends/s3.py` (GREEN)
- [ ] 3.3 Write tests for setup_storage — default local, S3 when configured (RED)
- [ ] 3.4 Implement setup_storage in `setup.py` (GREEN)

## 4. Integration verification

- [ ] 4.1 Run full test suite — all pass
- [ ] 4.2 Run ruff check and ruff format — all pass
- [ ] 4.3 Run pyright strict mode — no errors
