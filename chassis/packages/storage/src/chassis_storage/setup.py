from __future__ import annotations

import os

from chassis_core.config import ChassisConfig

from chassis_storage.backends.local import LocalBackend
from chassis_storage.protocols import StorageBackend


def setup_storage(_config: ChassisConfig | None = None) -> StorageBackend:
    """Create a StorageBackend from configuration.

    Returns S3Backend if CHASSIS_S3_BUCKET is configured, otherwise
    returns LocalBackend.

    S3 config is read from environment:
        CHASSIS_S3_BUCKET (required for S3)
        CHASSIS_S3_REGION (default: us-east-1)
        CHASSIS_S3_PREFIX (default: "")
        CHASSIS_S3_ENDPOINT_URL (optional, for MinIO etc.)
        AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY (standard AWS env vars)

    Returns:
        A StorageBackend instance.
    """
    s3_bucket: str | None = os.environ.get("CHASSIS_S3_BUCKET")
    if s3_bucket:
        from chassis_storage.backends.s3 import S3Backend

        return S3Backend(
            bucket=s3_bucket,
            region=os.environ.get("CHASSIS_S3_REGION", "us-east-1"),
            prefix=os.environ.get("CHASSIS_S3_PREFIX", ""),
            endpoint_url=os.environ.get("CHASSIS_S3_ENDPOINT_URL"),
        )

    return LocalBackend(base_dir="./chassis_storage")
