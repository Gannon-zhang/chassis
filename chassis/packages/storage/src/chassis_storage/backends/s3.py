from __future__ import annotations

from uuid import uuid4

import aioboto3

from chassis_storage.models import StoredFile


class S3Backend:
    """S3-compatible storage backend using aioboto3.

    Supports AWS S3, MinIO, and other S3-compatible services.

    Args:
        bucket: S3 bucket name.
        region: AWS region (default: us-east-1).
        prefix: Key prefix for all stored objects (e.g., "uploads/").
        endpoint_url: Custom S3 endpoint (for MinIO, DigitalOcean Spaces, etc.).
        access_key_id: AWS access key ID. Reads from env if not provided.
        secret_access_key: AWS secret access key. Reads from env if not provided.
    """

    def __init__(
        self,
        *,
        bucket: str,
        region: str = "us-east-1",
        prefix: str = "",
        endpoint_url: str | None = None,
        access_key_id: str | None = None,
        secret_access_key: str | None = None,
    ) -> None:
        self._bucket: str = bucket
        self._region: str = region
        self._prefix: str = prefix
        self._endpoint_url: str | None = endpoint_url
        self._access_key_id: str | None = access_key_id
        self._secret_access_key: str | None = secret_access_key

    def _make_key(self) -> str:
        return f"{self._prefix}{uuid4()}"

    def _get_client(self) -> object:
        """Create an aioboto3 S3 client."""
        session_kwargs: dict[str, str] = {}
        if self._access_key_id:
            session_kwargs["aws_access_key_id"] = self._access_key_id
        if self._secret_access_key:
            session_kwargs["aws_secret_access_key"] = self._secret_access_key

        session: aioboto3.Session = aioboto3.Session(**session_kwargs)  # type: ignore[arg-type]
        client_kwargs: dict[str, str] = {"service_name": "s3", "region_name": self._region}
        if self._endpoint_url:
            client_kwargs["endpoint_url"] = self._endpoint_url
        return session.client(**client_kwargs)  # type: ignore[arg-type]

    async def store(self, filename: str, content: bytes, content_type: str) -> StoredFile:
        """Store a file in S3. Returns metadata."""
        key: str = self._make_key()
        async with self._get_client() as client:
            await client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=content,
                ContentType=content_type,
            )
        return StoredFile(
            id=key,
            filename=filename,
            size=len(content),
            content_type=content_type,
            path=key,
        )

    async def get(self, file_id: str) -> bytes | None:
        """Retrieve file content from S3. Returns None if not found."""
        # file_id is the S3 key
        try:
            async with self._get_client() as client:
                response: dict[str, object] = await client.get_object(
                    Bucket=self._bucket,
                    Key=file_id,
                )
                body: bytes = await response["Body"].read()  # type: ignore[union-attr]
                return body
        except Exception:
            return None

    async def delete(self, file_id: str) -> bool:
        """Delete a file from S3. Returns True if deleted."""
        try:
            async with self._get_client() as client:
                await client.delete_object(
                    Bucket=self._bucket,
                    Key=file_id,
                )
            return True
        except Exception:
            return False

    async def exists(self, file_id: str) -> bool:
        """Check if a file exists in S3."""
        try:
            async with self._get_client() as client:
                await client.head_object(
                    Bucket=self._bucket,
                    Key=file_id,
                )
            return True
        except Exception:
            return False

    async def url(self, file_id: str) -> str | None:
        """Return the S3 URL for a file."""
        if self._endpoint_url:
            base: str = self._endpoint_url.rstrip("/")
            return f"{base}/{self._bucket}/{file_id}"
        return f"https://{self._bucket}.s3.{self._region}.amazonaws.com/{file_id}"
