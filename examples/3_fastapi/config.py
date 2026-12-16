"""File containing the config of the example."""

from application_settings import ConfigBase, config_filepath_from_cli, dataclass

from diskcache_configurable import DiskCacheConfigSection


@dataclass(frozen=True)
class ExampleConfig(ConfigBase):
    """Config for third example."""

    cache: DiskCacheConfigSection = DiskCacheConfigSection()


# Load config.
config_filepath_from_cli(ExampleConfig, load=True)
