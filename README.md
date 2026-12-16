# diskcache_configurable - version develop (to become 0.1.0) #

[![pypi](https://img.shields.io/pypi/v/diskcache_configurable.svg)](https://pypi.python.org/pypi/diskcache_configurable)
[![versions](https://img.shields.io/pypi/pyversions/diskcache_configurable.svg)](https://github.com/StockwatchDev/diskcache_configurable)
[![Checked with mypy](http://www.mypy-lang.org/static/mypy_badge.svg)](http://mypy-lang.org/)
[![linting: pylint](https://img.shields.io/badge/linting-pylint-yellowgreen)](https://github.com/PyCQA/pylint)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Imports: isort](https://img.shields.io/badge/%20imports-isort-%231674b1?style=flat&labelColor=ef8336)](https://pycqa.github.io/isort/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Facilitates file-based configuration of [`diskcache`](https://pypi.org/project/diskcache/) disk caches,
through the use of an [`application_settings`](https://github.com/StockwatchDev/application_settings) ConfigSection.

## Installation ##

```console
python -m pip install diskcache_configurable
```

This installs `diskcache` along with it.

## Usage ##

The options of the section are those of `diskcache`, under the same names; the settings that start with `sqlite_` are
in the table `sqlite`, without that prefix. What you do not set, is not passed on.

```toml
[diskcache_config]
directory = "cache"
timeout = 5
size_limit = 500_000_000  # in bytes
eviction_policy = "least-recently-used"

[diskcache_config.sqlite]
journal_mode = "wal"
```

A relative `directory` starts at the folder that the program is started from. `~` stands for your home folder, and
`$NAME` for the environment variable NAME. A reference of `application_settings` must be the whole value:

```toml
[diskcache_config]
directory = "${env:CACHE_DIR,cache}"  # the variable CACHE_DIR, or 'cache' if it is not set
```

### Good to know ###

- **Without a `directory`** everything works, but `diskcache` makes a new temporary folder on each start: the cache is
  not kept and not shared between processes, and these folders are not removed. A warning is logged.
- **`diskcache` stores most settings in the folder of the cache.** Such a setting keeps its value for a cache that
  already exists when you remove it from the file, except `size_limit` of a `FanoutCache`, which goes back to the
  default.
- **`timeout`, `shards` and `disk` are not stored.** If you change or remove `shards` or `disk`, items of an existing
  cache are not found anymore.

### Without writing code ###

To check what a config file gives, run:

```console
python -m diskcache_configurable -c config.toml
```

This prints the folder and the options that are set. It does not open or create the cache.

The same config file can be used from your code with `cache_from_cli()`, which reads the `-c` option and returns a
`Cache`, or with `fanout_cache_from_cli()` for a `FanoutCache`:

```python
from diskcache_configurable import cache_from_cli

with cache_from_cli() as cache:
    cache.set("hello", "world")
    print(cache.get("hello"))
```

Run your application with `-c config.toml`.

### With your own config class ###

If your application has more settings, add a `DiskCacheConfigSection` to your config, or one for each cache:

```python
from application_settings import ConfigBase, config_filepath_from_cli, dataclass

from diskcache_configurable import DiskCacheConfigSection


@dataclass(frozen=True)
class ExampleConfig(ConfigBase):
    """Config for the application."""

    diskcache_config: DiskCacheConfigSection = DiskCacheConfigSection()


config_filepath_from_cli(ExampleConfig, load=True)

with ExampleConfig.get().diskcache_config.create_cache() as cache:
    cache.set("hello", "world")
    print(cache.get("hello"))
```

Keyword arguments of `create_cache()` and `create_fanout_cache()` are passed on to `diskcache` and win over the config
file, so that you can give objects such as your own `Disk` class. Create a cache once and keep it.

The `-c` option is read from the command line of your own program, so start your application with it, such as
`python main.py -c config.toml`; a web application can call `uvicorn.run(app)` from there. The command
`uvicorn main:app` does not accept `-c`: the file is then looked for in the default location in your home folder, and
without one each process uses its own temporary folder. To use a file with that command, give the path in your code: replace
`config_filepath_from_cli(ExampleConfig, load=True)` by `ExampleConfig.set_filepath("config.toml", load=True)`, or,
without a config class of your own, call `DiskCacheStandaloneConfig.set_filepath("config.toml", load=True)` and use
`DiskCacheStandaloneConfig.get().diskcache_config.create_cache()` instead of `cache_from_cli()`.

The [examples](https://github.com/StockwatchDev/diskcache_configurable/tree/develop/examples) show this, also with
FastAPI. See the [documentation](https://stockwatchdev.github.io/diskcache_configurable/develop/) for all options.

## Security ##

`diskcache` reads cached values with `pickle`, so whoever can write in the folder of a cache can run code in your
application ([CVE-2025-69872](https://nvd.nist.gov/vuln/detail/CVE-2025-69872), not fixed in `diskcache`). Only use a
folder that nobody but your application can write to.

To report a vulnerability, please read the
[security policy](https://github.com/StockwatchDev/diskcache_configurable/blob/develop/SECURITY.md).

## License ##

This project is licensed under the terms of the MIT license.
