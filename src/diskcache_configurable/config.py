"""ConfigSections for diskcache"""

from __future__ import annotations

import logging

# only used for HIGHEST_PROTOCOL, nothing is unpickled here
import pickle  # nosec B403
from dataclasses import asdict, fields
from typing import Annotated, Any, Literal, TypeVar

from application_settings import ConfigSectionBase, attributes_doc, dataclass
from diskcache import Cache, Disk, FanoutCache, JSONDisk
from pydantic import Field

_EvictionPolicy = Literal["none", "least-recently-stored", "least-recently-used", "least-frequently-used"]
_JournalMode = Literal["delete", "truncate", "persist", "memory", "wal", "off"]
_DISKS = {"pickle": Disk, "json": JSONDisk}
_CacheT = TypeVar("_CacheT")
NO_DIRECTORY_WARNING = (
    "no cache directory is configured: using a new temporary folder, so the cache is not kept after a restart and not "
    "shared with other processes; these folders are not removed"
)
logger = logging.getLogger(__name__)


@attributes_doc
@dataclass(frozen=True)
class DiskCacheSQLiteConfigSection(ConfigSectionBase):
    """ConfigSection for the SQLite pragmas of a cache: the settings of diskcache that start with 'sqlite_'. What is not
    set, keeps the value that is stored in the folder of the cache, or gets the default of diskcache for a new one."""

    # diskcache pastes these values into SQL statements, so their types must not allow arbitrary text
    auto_vacuum: Annotated[int, Field(ge=0, le=2)] | None = None
    """Whether SQLite shrinks the file: 0 not, 1 fully, 2 incrementally. For a cache that already exists, it
    cannot be changed from or to 0. Default: None, i.e. not set."""

    cache_size: int | None = None
    """Size of the page cache of SQLite, in pages, or in KiB if negative. Default: None, i.e. not set."""

    journal_mode: _JournalMode | None = None
    """How SQLite keeps its journal. Default: None, i.e. not set."""

    mmap_size: Annotated[int, Field(ge=0)] | None = None
    """Number of bytes of the database that is mapped in memory; 0 means none. Default: None, i.e. not set."""

    synchronous: Annotated[int, Field(ge=0, le=3)] | None = None
    """How often SQLite waits until data is on disk: 0 off, 1 normal, 2 full, 3 extra. Default: None, i.e. not set."""


@attributes_doc
@dataclass(frozen=True)
class DiskCacheConfigSection(ConfigSectionBase):  # pylint: disable=too-many-instance-attributes
    """ConfigSection for diskcache: the folder of a cache and its settings. diskcache stores most settings in that
    folder, so a setting that is not set keeps the stored value, or gets the default of diskcache for a new cache."""

    directory: str = ""
    """Folder of the cache. A relative path starts at the folder that the program is started from, not that of the config
    file. Only use a folder that nobody but your application can write to, because diskcache reads cached values with
    pickle. '~' at the start stands for your home folder, and '$NAME' for the environment variable NAME, anywhere in the
    path; if that variable is not set, the text stays as it is and becomes part of the folder name. A reference such as
    '${env:NAME}' only works as the whole value. Without it, diskcache makes a new temporary folder each time a cache is
    created, and a warning is logged. Default: ''."""

    # SQLite counts the milliseconds in 32 bits; with a larger number, or infinity, it does not wait at all
    timeout: Annotated[float, Field(ge=0, le=2_000_000)] | None = None
    """Seconds to wait for a locked database, at most 2000000. Default: None, i.e. not set."""

    shards: Annotated[int, Field(ge=1)] | None = None
    """Number of parts that a FanoutCache is divided in; not used for a Cache. Items of an existing cache are not found
    anymore after changing it. Default: None, i.e. not set."""

    disk: Literal["pickle", "json"] | None = None
    """How keys and values are stored: 'pickle' for the Disk of diskcache, 'json' for its JSONDisk. 'json' does not
    protect against a tampered cache folder, because JSONDisk also reads pickles. This is not stored in the folder of
    the cache: after changing or removing it, items of an existing cache are not found. Default: None, i.e. not set."""

    disk_compress_level: Annotated[int, Field(ge=0, le=9)] | None = None
    """zlib compression level of JSONDisk; only with disk = 'json'. Default: None, i.e. not set."""

    disk_min_file_size: Annotated[int, Field(ge=0)] | None = None
    """Values of at least this many bytes are stored in their own file. Default: None, i.e. not set."""

    disk_pickle_protocol: Annotated[int, Field(ge=0, le=pickle.HIGHEST_PROTOCOL)] | None = None
    """Protocol of pickle that is used to store objects. Default: None, i.e. not set."""

    statistics: bool | None = None
    """Whether or not to count cache hits and misses. Default: None, i.e. not set."""

    tag_index: bool | None = None
    """Whether or not to keep an index on the tags of items. Default: None, i.e. not set."""

    eviction_policy: _EvictionPolicy | None = None
    """Which items are removed first when the cache is full. Default: None, i.e. not set."""

    size_limit: Annotated[int, Field(ge=0)] | None = None
    """Size in bytes above which items are removed; for a FanoutCache it is divided over the shards. A FanoutCache does
    not keep the stored value: without this option it gets the default of diskcache. Default: None, i.e. not set."""

    cull_limit: Annotated[int, Field(ge=0)] | None = None
    """Maximum number of items that are removed when an item is added; 0 means that none are removed. Default: None,
    i.e. not set."""

    sqlite: DiskCacheSQLiteConfigSection = DiskCacheSQLiteConfigSection()
    """The SQLite pragmas of the cache."""

    def __post_init__(self) -> None:
        # application_settings only warns about a reference in a part of a value; diskcache would make a folder of it
        if "${env:" in self.directory or "${secret:" in self.directory:
            raise ValueError("directory has a reference that is not filled in: a reference must be the whole value")
        if self.disk_compress_level is not None and self.disk != "json":
            raise ValueError("disk_compress_level can only be used with disk = 'json'")

    def as_cache_kwargs(self) -> dict[str, Any]:
        """Create the keyword arguments for a Cache or FanoutCache, without the directory, the shards and the options
        that are not set."""
        values = {
            section_field.name: getattr(self, section_field.name)
            for section_field in fields(self)
            if section_field.name not in ("directory", "shards", "sqlite")
        }
        values |= {f"sqlite_{name}": value for name, value in asdict(self.sqlite).items()}
        if self.disk is not None:
            values["disk"] = _DISKS[self.disk]
        return {name: value for name, value in values.items() if value is not None}

    def create_cache(self, **kwargs: Any) -> Cache:
        """Create the Cache. Keyword arguments are passed on to Cache of diskcache and win over the config. Each call
        opens the cache again, so create it once, keep it and close it when you are done."""
        return self._open(Cache, self.as_cache_kwargs() | kwargs)

    def create_fanout_cache(self, **kwargs: Any) -> FanoutCache:
        """Create the FanoutCache, which is divided in shards to let more writers work at the same time. Keyword
        arguments are handled as by create_cache."""
        shards = {} if self.shards is None else {"shards": self.shards}
        return self._open(FanoutCache, shards | self.as_cache_kwargs() | kwargs)

    def _open(self, cache_class: type[_CacheT], kwargs: dict[str, Any]) -> _CacheT:
        kwargs = {"directory": self.directory} | kwargs
        if not kwargs["directory"]:
            logger.warning(NO_DIRECTORY_WARNING)
            kwargs["directory"] = None  # diskcache takes "" as a folder name, not as 'not given'
        try:
            return cache_class(**kwargs)
        except TypeError as error:
            # diskcache passes disk_compress_level on to every disk, also to one that does not have it
            if "compress_level" not in str(error):
                raise
            raise ValueError(
                "the disk does not accept disk_compress_level, which is set in the config or stored in "
                f"'{kwargs['directory'] or 'the temporary folder'}': use disk = 'json', or remove the setting or use another directory"
            ) from error
