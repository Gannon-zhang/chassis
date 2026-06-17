from __future__ import annotations

from uuid import uuid4


class S3Backend:
    """S3-compatible storage backend.

    Args:
        bucket: S3 bucket name.
        region: AWS region (default: us-east-1).
        prefix: Key prefix for all stored objects (e.g., "uploads/").
        endpoint_url: Optional custom S3 endpoint (for MinIO, etc.).
    """

    def __init__(
        self,
        *,
        bucket: str,
        region: str = "us-east-1",
        prefix: str = "",
        endpoint_url: str | None = None,
    ) -> None:
        self._bucket: str = bucket
        self._region: str = region
        self._prefix: str = prefix
        self._endpoint_url: str | None = endpoint_url

    def _make_key(self) -> str:
        return f"{self._prefix}{uuid4()}"
