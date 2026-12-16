# Basic usage #

The `diskcache_configurable` package makes the disk cache of [`diskcache`](https://pypi.org/project/diskcache/)
configurable in a file. This guide explains how to use it in your Python application. The examples in the
[repo](https://github.com/StockwatchDev/diskcache_configurable/tree/develop/examples) are complete and are run by its
tests.

## Configuration file ##

A config file has a table for the folder and the settings of a cache, with a subsection for the SQLite pragmas:

```toml
[diskcache_config]
directory = "cache"
timeout = 5
size_limit = 500_000_000  # in bytes
eviction_policy = "least-recently-used"

[diskcache_config.sqlite]
journal_mode = "wal"
```

The names are those of `diskcache`; the settings that start with `sqlite_` are in the table `sqlite`, without that
prefix. All options are listed in [Configuration options](3-Configuration.md).

### The folder ###

A relative `directory` starts at the folder that the program is started from, not that of the config file. `~` at the
start stands for your home folder, and `$NAME` for the environment variable NAME, anywhere in the path. If that variable
is not set, the text stays as it is and becomes part of the folder name.

A reference of `application_settings`, such as `${env:CACHE_DIR}` or `${env:CACHE_DIR,cache}`, must be the whole value;
a `directory` with a reference in only a part of it is refused.

Only use a folder that nobody but your application can write to: `diskcache` reads cached values with `pickle`, so
whoever can write there can run code in your application
([CVE-2025-69872](https://nvd.nist.gov/vuln/detail/CVE-2025-69872)).

### Without a folder ###

Without a `directory` everything works, but `diskcache` makes a new temporary folder each time a cache is created. The
cache is then not kept after a restart and not shared between processes, and these folders are not removed. A warning is
logged.

## Using the configuration ##

### Without writing code ###

To check what a config file gives, run:

```console
python -m diskcache_configurable -c config.toml
```

This prints the folder and the options that are set, and the warnings and errors about the file. If the folder that is
used differs from the text in the file, because of a variable, `~` or a relative path, the full path is printed too. It
does not open or create the cache.

From your own code, `cache_from_cli()` reads the file given with `-c` and returns a `Cache`, and
`fanout_cache_from_cli()` returns a `FanoutCache`. They use the config class `DiskCacheStandaloneConfig`, in which the
options are in the table `[diskcache_config]`.

### With your own config class ###

If your application has more settings, define a module to load and manage its configuration, for example `config.py`:

```python
from application_settings import ConfigBase, config_filepath_from_cli, dataclass

from diskcache_configurable import DiskCacheConfigSection


@dataclass(frozen=True)
class ExampleConfig(ConfigBase):
    """Config for the application."""

    diskcache_config: DiskCacheConfigSection = DiskCacheConfigSection()


# Load config.
config_filepath_from_cli(ExampleConfig, load=True)
```

and create the cache where you need it:

```python
from config import ExampleConfig

cache = ExampleConfig.get().diskcache_config.create_cache()
```

Create a cache once, keep it and close it when you are done. An application with several caches has a section for each
of them, each with its own folder.

The `-c` option is read from the command line of your own program, so start your application with it, such as
`python main.py -c config.toml`. The command `uvicorn main:app` does not accept `-c`: the file is then looked for in the
default location in your home folder, and without one each process uses its own temporary folder. To use a file with
that command, give the path in your code: `ExampleConfig.set_filepath("config.toml", load=True)`.

### Arguments from code ###

Keyword arguments of `create_cache()` are passed on to `diskcache` and win over the config file, so that you can give an
object that a file cannot hold:

```python
cache = ExampleConfig.get().diskcache_config.create_cache(disk=MyDisk)
```

### FanoutCache ###

A `FanoutCache` is divided in shards, so that more writers can work at the same time. Use `create_fanout_cache()`, which
takes the same arguments as `create_cache()` and also uses `shards`:

```toml
[diskcache_config]
directory = "cache"
shards = 4
timeout = 1
disk = "json"
disk_compress_level = 6
```

A `FanoutCache` does not raise an error when the database stays locked longer than `timeout`, which is 0.01 seconds if
you do not set it: `set` then returns `False`.

## Good to know ##

### What is checked when loading ###

`diskcache` itself accepts almost anything. The following is refused when the config is loaded:

- A value outside the range or the possibilities of an option. This matters for the `sqlite` options, because
  `diskcache` puts their values into SQL statements.
- A `timeout` above 2000000 seconds; with a larger one, SQLite does not wait at all.
- `disk_compress_level` without `disk = "json"`.
- A `directory` with a reference in only a part of it.

### Misspelled parameters ###

If you misspell a parameter in the config file, for instance `size_limt` instead of `size_limit`, then it is not set.
With `application_settings` 0.7 or newer, such a parameter is logged as a warning, and refused in strict mode. Versions
before 0.7 ignore it without a message; check the output of `python -m diskcache_configurable` then.

### Settings that are stored ###

`diskcache` stores most settings in the folder of the cache. Such a setting keeps its value for a cache that already
exists when you remove it from the file, except `size_limit` of a `FanoutCache`, which goes back to the default.

`timeout`, `shards` and `disk` are not stored. If you change or remove `shards` or `disk`, items of an existing cache
are not found anymore. A cache that was made with a `disk_compress_level` can only be opened with `disk = "json"`.

### A small size_limit ###

The database of an empty cache takes some space itself. With a `size_limit` of only a few thousand bytes, items can be
removed right after they are stored.
