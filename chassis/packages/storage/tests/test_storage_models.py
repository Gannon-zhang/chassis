from __future__ import annotations

from chassis_storage.models import StoredFile


class TestStoredFile:
    def test_full_stored_file(self) -> None:
        f: StoredFile = StoredFile(
            id="abc123",
            filename="photo.jpg",
            size=1024,
            content_type="image/jpeg",
            path="/store/abc123.jpg",
        )
        assert f.id == "abc123"
        assert f.filename == "photo.jpg"
        assert f.size == 1024
        assert f.content_type == "image/jpeg"
        assert f.path == "/store/abc123.jpg"

    def test_url_is_optional(self) -> None:
        f: StoredFile = StoredFile(
            id="abc",
            filename="f.txt",
            size=0,
            content_type="text/plain",
            path="f.txt",
        )
        assert f.url is None
