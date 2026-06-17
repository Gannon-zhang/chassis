from __future__ import annotations

import os
import shutil
import tempfile

import pytest

from chassis_storage.backends.local import LocalBackend
from chassis_storage.models import StoredFile


@pytest.fixture
def tmp_dir() -> str:
    path: str = tempfile.mkdtemp()
    return path


@pytest.fixture(autouse=True)
def cleanup(tmp_dir: str) -> None:
    yield
    if os.path.exists(tmp_dir):
        shutil.rmtree(tmp_dir, ignore_errors=True)


class TestLocalBackend:
    @pytest.mark.asyncio
    async def test_store_and_get(self, tmp_dir: str) -> None:
        backend: LocalBackend = LocalBackend(base_dir=tmp_dir)
        stored: StoredFile = await backend.store("test.txt", b"hello world", "text/plain")
        assert stored.filename == "test.txt"
        assert stored.size == 11
        assert stored.content_type == "text/plain"
        assert stored.id != "test.txt"  # UUID-based name

        content: bytes | None = await backend.get(stored.id)
        assert content == b"hello world"

    @pytest.mark.asyncio
    async def test_get_non_existent(self, tmp_dir: str) -> None:
        backend: LocalBackend = LocalBackend(base_dir=tmp_dir)
        result: bytes | None = await backend.get("nonexistent")
        assert result is None

    @pytest.mark.asyncio
    async def test_delete_existing(self, tmp_dir: str) -> None:
        backend: LocalBackend = LocalBackend(base_dir=tmp_dir)
        stored: StoredFile = await backend.store("f.txt", b"data", "text/plain")
        deleted: bool = await backend.delete(stored.id)
        assert deleted is True
        assert await backend.exists(stored.id) is False

    @pytest.mark.asyncio
    async def test_delete_non_existent(self, tmp_dir: str) -> None:
        backend: LocalBackend = LocalBackend(base_dir=tmp_dir)
        deleted: bool = await backend.delete("nonexistent")
        assert deleted is False

    @pytest.mark.asyncio
    async def test_exists(self, tmp_dir: str) -> None:
        backend: LocalBackend = LocalBackend(base_dir=tmp_dir)
        stored: StoredFile = await backend.store("f.txt", b"data", "text/plain")
        assert await backend.exists(stored.id) is True
        assert await backend.exists("nonexistent") is False

    @pytest.mark.asyncio
    async def test_auto_create_directory(self) -> None:
        nested: str = os.path.join(tempfile.mkdtemp(), "nested", "path")
        backend: LocalBackend = LocalBackend(base_dir=nested)
        stored: StoredFile = await backend.store("f.txt", b"data", "text/plain")
        assert stored.id is not None
        shutil.rmtree(os.path.dirname(nested), ignore_errors=True)

    @pytest.mark.asyncio
    async def test_unique_ids_for_same_filename(self, tmp_dir: str) -> None:
        backend: LocalBackend = LocalBackend(base_dir=tmp_dir)
        f1: StoredFile = await backend.store("same.txt", b"a", "text/plain")
        f2: StoredFile = await backend.store("same.txt", b"b", "text/plain")
        assert f1.id != f2.id

    @pytest.mark.asyncio
    async def test_url_returns_file_path(self, tmp_dir: str) -> None:
        backend: LocalBackend = LocalBackend(base_dir=tmp_dir)
        stored: StoredFile = await backend.store("f.txt", b"data", "text/plain")
        url: str | None = await backend.url(stored.id)
        assert url is not None
        assert stored.id in url
