# Changelog #

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0.dev0] - Unreleased ##

### Added 0.1.0 ###

- Project scaffolding: packaging with Poetry, tox environments and GitHub workflows.
- A `DiskCacheConfigSection` for the folder and the settings of a cache, with a `DiskCacheSQLiteConfigSection` for
  its SQLite pragmas. The values are checked when loading, which `diskcache` does not do.
- `create_cache()` and `create_fanout_cache()` on the section, which pass on only what is set. A cache without a
  `directory` is refused instead of getting a temporary folder.
