from __future__ import annotations

import pytest

from chassis_storage.backends.s3 import S3Backend
from chassis_storage.protocols import StorageBackend


class TestS3BackendConstruction:
    def test_constructs_with_minimal_config(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket")
        assert backend._bucket == "my-bucket"
        assert backend._prefix == ""

    def test_constructs_with_prefix(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket", prefix="uploads/")
        assert backend._prefix == "uploads/"

    def test_constructs_with_region(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket", region="us-east-1")
        assert backend._region == "us-east-1"

    def test_constructs_with_endpoint(self) -> None:
        backend: S3Backend = S3Backend(
            bucket="my-bucket",
            endpoint_url="http://localhost:9000",
        )
        assert backend._endpoint_url == "http://localhost:9000"

    def test_constructs_with_credentials(self) -> None:
        backend: S3Backend = S3Backend(
            bucket="my-bucket",
            access_key_id="AKIA123",
            secret_access_key="secret",
        )
        assert backend._access_key_id == "AKIA123"
        assert backend._secret_access_key == "secret"

    def test_satisfies_storage_backend_protocol(self) -> None:
        backend: StorageBackend = S3Backend(bucket="my-bucket")
        assert backend is not None


class TestS3BackendKeyGeneration:
    def test_make_key_without_prefix(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket")
        key: str = backend._make_key()
        assert key != ""
        assert "/" not in key  # UUID only, no prefix

    def test_make_key_with_prefix(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket", prefix="uploads/")
        key: str = backend._make_key()
        assert key.startswith("uploads/")

    def test_keys_are_unique(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket")
        keys: set[str] = {backend._make_key() for _ in range(100)}
        assert len(keys) == 100


class TestS3BackendOperations:
    @pytest.fixture
    def backend(self) -> S3Backend:
        return S3Backend(bucket="test-bucket", region="us-east-1")

    @pytest.mark.asyncio
    async def test_get_nonexistent_returns_none(self, backend: S3Backend) -> None:
        result: bytes | None = await backend.get("nonexistent-key")
        assert result is None

    @pytest.mark.asyncio
    async def test_exists_nonexistent_returns_false(self, backend: S3Backend) -> None:
        result: bool = await backend.exists("nonexistent-key")
        assert result is False

    @pytest.mark.asyncio
    async def test_url_with_default_region(self, backend: S3Backend) -> None:
        url: str | None = await backend.url("my-file-key")
        assert url == "https://test-bucket.s3.us-east-1.amazonaws.com/my-file-key"

    @pytest.mark.asyncio
    async def test_url_with_custom_endpoint(self) -> None:
        backend: S3Backend = S3Backend(
            bucket="my-bucket",
            endpoint_url="https://minio.example.com",
        )
        url: str | None = await backend.url("my-key")
        assert url == "https://minio.example.com/my-bucket/my-key"
