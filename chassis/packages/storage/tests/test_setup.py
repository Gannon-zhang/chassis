from __future__ import annotations

from chassis_core.config import ChassisConfig

from chassis_storage.backends.local import LocalBackend
from chassis_storage.protocols import StorageBackend
from chassis_storage.setup import setup_storage


class TestSetupStorage:
    def test_defaults_to_local(self) -> None:
        config: ChassisConfig = ChassisConfig()
        backend: StorageBackend = setup_storage(config)
        assert isinstance(backend, LocalBackend)
