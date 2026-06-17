from __future__ import annotations

from chassis_core.config import ChassisConfig

from chassis_storage.backends.local import LocalBackend
from chassis_storage.protocols import StorageBackend


def setup_storage(config: ChassisConfig | None = None) -> StorageBackend:
    """Create a StorageBackend from configuration.

    Returns LocalBackend by default. Future: returns S3Backend
    when S3 configuration is present in ChassisConfig.

    Args:
        config: ChassisConfig. If None, reads from environment.

    Returns:
        A StorageBackend instance.
    """
    if config is None:
        config = ChassisConfig()

    # Default to local filesystem storage
    return LocalBackend(base_dir="./chassis_storage")
