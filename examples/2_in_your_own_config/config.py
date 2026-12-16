"""File containing the config of the example."""

from application_settings import ConfigBase, config_filepath_from_cli, dataclass

from diskcache_configurable import DiskCacheConfigSection


@dataclass(frozen=True)
class ExampleConfig(ConfigBase):
    """Config for second example: each cache has its own section, with its own folder."""

    thumbnails: DiskCacheConfigSection = DiskCacheConfigSection()
    sessions: DiskCacheConfigSection = DiskCacheConfigSection()
    # other sections and parameters of your application go here


# Load config.
config_filepath_from_cli(ExampleConfig, load=True)
