from __future__ import annotations

import os
from uuid import uuid4

from chassis_storage.models import StoredFile


class LocalBackend:
    """Filesystem-based storage backend.

    Stores files as UUID-named files in a configurable base directory.
    """

    def __init__(self, *, base_dir: str) -> None:
        self._base_dir: str = base_dir
        os.makedirs(base_dir, exist_ok=True)

    def _file_path(self, file_id: str) -> str:
        return os.path.join(self._base_dir, file_id)

    async def store(self, filename: str, content: bytes, content_type: str) -> StoredFile:
        """Store a file with a UUID-based name to prevent collisions."""
        file_id: str = str(uuid4())
        path: str = self._file_path(file_id)
        with open(path, "wb") as f:
            f.write(content)
        return StoredFile(
            id=file_id,
            filename=filename,
            size=len(content),
            content_type=content_type,
            path=path,
        )

    async def get(self, file_id: str) -> bytes | None:
        """Retrieve file content."""
        path: str = self._file_path(file_id)
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return f.read()

    async def delete(self, file_id: str) -> bool:
        """Delete a file."""
        path: str = self._file_path(file_id)
        if not os.path.exists(path):
            return False
        os.remove(path)
        return True

    async def exists(self, file_id: str) -> bool:
        """Check if a file exists."""
        return os.path.exists(self._file_path(file_id))

    async def url(self, file_id: str) -> str | None:
        """Return a file:// URL for the stored file."""
        if await self.exists(file_id):
            return f"file://{self._file_path(file_id)}"
        return None
