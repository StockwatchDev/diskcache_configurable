"""Module that defines a Config for an application that uses diskcache-configurable and no other application settings"""

import logging
from argparse import ArgumentParser
from os.path import expandvars  # pathlib has no counterpart
from pathlib import Path
from typing import Any

from application_settings import ConfigBase, attributes_doc, config_filepath_from_cli, dataclass
from diskcache import Cache, FanoutCache

from diskcache_configurable.config import NO_DIRECTORY_WARNING, DiskCacheConfigSection


@attributes_doc
@dataclass(frozen=True)
class DiskCacheStandaloneConfig(ConfigBase):
    """Utility config class for applications that only use diskcache-configurable and no other application-settings"""

    diskcache_config: DiskCacheConfigSection = DiskCacheConfigSection()
    """The diskcache configuration section."""


def _section_from_cli(add_help: bool) -> DiskCacheConfigSection:
    """Load the config file that is passed on the command line with '-c' and return its section. add_help says whether
    '--help' shows the help of this package and exits, which is only right for its own command."""
    # a parser of our own: the default one of application_settings is shared, so '-c' can be added to it only once
    config_filepath_from_cli(
        DiskCacheStandaloneConfig,
        parser=ArgumentParser(description="Show the cache config of a config file", add_help=add_help),
        load=True,
    )
    filepath = DiskCacheStandaloneConfig.filepath()
    # a file that is not found is fine if it is the default location, but not if it was asked for
    if filepath is not None and filepath != DiskCacheStandaloneConfig.default_filepath() and not filepath.is_file():
        raise FileNotFoundError(f"config file not found: {filepath}")
    return DiskCacheStandaloneConfig.get().diskcache_config


def cache_from_cli(**kwargs: Any) -> Cache:
    """Create the Cache for the config file that is passed on the command line with '-c'. Keyword arguments are passed
    on to Cache, as by DiskCacheConfigSection.create_cache."""
    return _section_from_cli(add_help=False).create_cache(**kwargs)


def fanout_cache_from_cli(**kwargs: Any) -> FanoutCache:
    """Create the FanoutCache for the config file that is passed on the command line with '-c'. Keyword arguments are
    passed on to FanoutCache, as by DiskCacheConfigSection.create_fanout_cache."""
    return _section_from_cli(add_help=False).create_fanout_cache(**kwargs)


def _print_directory(directory: str) -> None:
    if not directory:
        logging.getLogger(__name__).warning(NO_DIRECTORY_WARNING)
        print("directory = (a new temporary folder)")
        return
    print(f"directory = {directory}")
    # as diskcache reads it; shows a variable that is not set, and where a relative path ends up
    used = Path(expandvars(Path(directory).expanduser())).absolute()
    if str(used) != directory:
        print(f"full directory = {used}")


def print_config_from_cli() -> None:
    """Print the directory and the settings of the config file that is passed on the command line with '-c'. The cache
    is neither opened nor created."""
    # show what application_settings warns about, such as a file format or a reference that it cannot use
    logging.basicConfig(format="%(levelname)s: %(message)s")
    try:
        section = _section_from_cli(add_help=True)
    # a message is more useful here than a traceback; ValueError includes pydantic's ValidationError
    except (ValueError, OSError) as error:
        raise SystemExit(f"invalid configuration: {error}") from error
    _print_directory(section.directory)
    if section.shards is not None:
        print(f"shards = {section.shards}")
    for name, value in section.as_cache_kwargs().items():
        # the name from the config file instead of the class
        print(f"{name} = {section.disk if name == 'disk' else value!r}")
