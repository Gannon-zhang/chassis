from __future__ import annotations

from typing import Protocol

from chassis_storage.models import StoredFile


class StorageBackend(Protocol):
    """Protocol for pluggable file storage backends.

    Implementations: LocalBackend, S3Backend, or custom.
    """

    async def store(self, filename: str, content: bytes, content_type: str) -> StoredFile:
        """Store a file and return its metadata."""
        ...

    async def get(self, file_id: str) -> bytes | None:
        """Retrieve file content by ID. Returns None if not found."""
        ...

    async def delete(self, file_id: str) -> bool:
        """Delete a file by ID. Returns True if deleted."""
        ...

    async def exists(self, file_id: str) -> bool:
        """Check if a file exists."""
        ...

    async def url(self, file_id: str) -> str | None:
        """Get a URL for the file, if the backend supports it."""
        ...
