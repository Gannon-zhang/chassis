from __future__ import annotations

from chassis_storage.backends.s3 import S3Backend


class TestS3Backend:
    def test_constructs_with_minimal_config(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket")
        assert backend is not None
        assert backend._bucket == "my-bucket"
        assert backend._prefix == ""

    def test_constructs_with_prefix(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket", prefix="uploads/")
        assert backend._prefix == "uploads/"

    def test_constructs_with_region(self) -> None:
        backend: S3Backend = S3Backend(bucket="my-bucket", region="us-east-1")
        assert backend._region == "us-east-1"
