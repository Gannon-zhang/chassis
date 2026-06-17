from __future__ import annotations

import os

from chassis_core.config import ChassisConfig

from chassis_storage.backends.local import LocalBackend
from chassis_storage.backends.s3 import S3Backend
from chassis_storage.protocols import StorageBackend
from chassis_storage.setup import setup_storage


class TestSetupStorage:
    def test_defaults_to_local(self) -> None:
        config: ChassisConfig = ChassisConfig()
        backend: StorageBackend = setup_storage(config)
        assert isinstance(backend, LocalBackend)

    def test_s3_when_bucket_configured(self) -> None:
        os.environ["CHASSIS_S3_BUCKET"] = "my-bucket"
        try:
            backend: StorageBackend = setup_storage()
            assert isinstance(backend, S3Backend)
        finally:
            del os.environ["CHASSIS_S3_BUCKET"]
