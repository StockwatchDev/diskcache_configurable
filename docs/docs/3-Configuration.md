# Configuration Options #

This document provides a tabular overview of the configuration options available in the `diskcache_configurable`
module. The tables are generated from the code. For what the settings of `diskcache` mean, see the
[documentation of diskcache](https://grantjenks.com/docs/diskcache/tutorial.html#settings).

The examples assume that your config class has a field `diskcache_config: DiskCacheConfigSection`. Its subsection
`sqlite` is a TOML table within `diskcache_config`; if you name the field differently, the table names change
accordingly.

TOML has no value for "nothing": an option that is shown as "not set" is left out of the file, and then the value that
is stored in the folder of the cache applies, or the default of `diskcache`. Values outside the listed options are
rejected when the configuration is loaded, see [Basic usage](2-Basic_usage.md#what-is-checked-when-loading).

<!-- BEGIN GENERATED OPTIONS (helperscripts/generate_configuration_page.py) -->

## The cache ##

TOML table: `[diskcache_config]`

ConfigSection for diskcache: the folder of a cache and its settings. diskcache stores most settings in that folder, so
a setting that is not set keeps the stored value, or gets the default of diskcache for a new cache.

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| directory | str | `""` | Folder of the cache. A relative path starts at the folder that the program is started from, not that of the config file. Only use a folder that nobody but your application can write to, because diskcache reads cached values with pickle. '~' at the start stands for your home folder, and '$NAME' for the environment variable NAME, anywhere in the path; if that variable is not set, the text stays as it is and becomes part of the folder name. A reference such as '${env:NAME}' only works as the whole value. Without it, diskcache makes a new temporary folder each time a cache is created, and a warning is logged. |
| timeout | float | not set | Seconds to wait for a locked database, at most 2000000. |
| shards | int | not set | Number of parts that a FanoutCache is divided in; not used for a Cache. Items of an existing cache are not found anymore after changing it. |
| disk | "pickle" \| "json" | not set | How keys and values are stored: 'pickle' for the Disk of diskcache, 'json' for its JSONDisk. 'json' does not protect against a tampered cache folder, because JSONDisk also reads pickles. This is not stored in the folder of the cache: after changing or removing it, items of an existing cache are not found. |
| disk_compress_level | int | not set | zlib compression level of JSONDisk; only with disk = 'json'. |
| disk_min_file_size | int | not set | Values of at least this many bytes are stored in their own file. |
| disk_pickle_protocol | int | not set | Protocol of pickle that is used to store objects. |
| statistics | bool | not set | Whether or not to count cache hits and misses. |
| tag_index | bool | not set | Whether or not to keep an index on the tags of items. |
| eviction_policy | "none" \| "least-recently-stored" \| "least-recently-used" \| "least-frequently-used" | not set | Which items are removed first when the cache is full. |
| size_limit | int | not set | Size in bytes above which items are removed; for a FanoutCache it is divided over the shards. A FanoutCache does not keep the stored value: without this option it gets the default of diskcache. |
| cull_limit | int | not set | Maximum number of items that are removed when an item is added; 0 means that none are removed. |

## The sqlite section ##

TOML table: `[diskcache_config.sqlite]`

ConfigSection for the SQLite pragmas of a cache: the settings of diskcache that start with 'sqlite_'. What is not set,
keeps the value that is stored in the folder of the cache, or gets the default of diskcache for a new one.

| **Option** | **Type** | **Default** | **Description** |
| --- | --- | --- | --- |
| auto_vacuum | int | not set | Whether SQLite shrinks the file: 0 not, 1 fully, 2 incrementally. For a cache that already exists, it cannot be changed from or to 0. |
| cache_size | int | not set | Size of the page cache of SQLite, in pages, or in KiB if negative. |
| journal_mode | "delete" \| "truncate" \| "persist" \| "memory" \| "wal" \| "off" | not set | How SQLite keeps its journal. |
| mmap_size | int | not set | Number of bytes of the database that is mapped in memory; 0 means none. |
| synchronous | int | not set | How often SQLite waits until data is on disk: 0 off, 1 normal, 2 full, 3 extra. |

<!-- END GENERATED OPTIONS -->
