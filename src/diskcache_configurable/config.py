"""ConfigSections for diskcache"""

from __future__ import annotations

# only used for HIGHEST_PROTOCOL, nothing is unpickled here
import pickle  # nosec B403
from typing import Annotated, Literal

from application_settings import ConfigSectionBase, attributes_doc, dataclass
from pydantic import Field

_EvictionPolicy = Literal["none", "least-recently-stored", "least-recently-used", "least-frequently-used"]
_JournalMode = Literal["delete", "truncate", "persist", "memory", "wal", "off"]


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
    """Folder of the cache; diskcache expands '~' and environment variables in it. A relative path starts at the folder
    that the program is started from, not that of the config file. Only use a folder that nobody but your application can
    write to, because diskcache reads cached values with pickle. There is no default folder. Default: ''."""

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
        if self.disk_compress_level is not None and self.disk != "json":
            raise ValueError("disk_compress_level can only be used with disk = 'json'")
