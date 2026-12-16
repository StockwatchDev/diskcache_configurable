# Changelog #

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0.dev0] - Unreleased ##

### Added 0.1.0 ###

- Project scaffolding: packaging with Poetry, tox environments and GitHub workflows.
- A `DiskCacheConfigSection` for the folder and the settings of a cache, with a `DiskCacheSQLiteConfigSection` for
  its SQLite pragmas. The values are checked when loading, which `diskcache` does not do, and a `directory` with a
  reference in only a part of it is refused.
- `create_cache()` and `create_fanout_cache()` on the section, which pass on only what is set. Without a
  `directory`, `diskcache` uses a new temporary folder, and a warning is logged.
- Show what a config file gives, with the full path of the folder, with
  `python -m diskcache_configurable -c config.toml`, or create the cache with `cache_from_cli()` or
  `fanout_cache_from_cli()`. All use the new `DiskCacheStandaloneConfig`.
- Examples, also with two caches and with FastAPI, and a README with usage.
- Documentation with a generated overview of all options, and workflows that publish it and the releases to PyPI.
