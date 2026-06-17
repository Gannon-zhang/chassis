from __future__ import annotations

from chassis_storage.models import StoredFile
from chassis_storage.protocols import StorageBackend


class TestStorageBackendProtocol:
    def test_structural_subtyping(self) -> None:
        """A class with all StorageBackend methods satisfies the protocol."""

        class MyBackend:
            async def store(self, filename: str, content: bytes, content_type: str) -> StoredFile:
                return StoredFile(
                    id="1",
                    filename=filename,
                    size=len(content),
                    content_type=content_type,
                    path="/1",
                )

            async def get(self, file_id: str) -> bytes | None:
                return b"data"

            async def delete(self, file_id: str) -> bool:
                return True

            async def exists(self, file_id: str) -> bool:
                return True

            async def url(self, file_id: str) -> str | None:
                return f"/files/{file_id}"

        backend: StorageBackend = MyBackend()
        assert backend is not None
