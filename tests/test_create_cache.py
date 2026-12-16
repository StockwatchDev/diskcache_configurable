"""Tests for the creation of caches: how the configured values arrive in a Cache and a FanoutCache."""

# diskcache adds the settings of a cache as attributes at runtime
# pylint: disable=no-member

import tempfile
from pathlib import Path
from typing import Any

import pytest
from diskcache import Cache, Disk, FanoutCache, JSONDisk

from diskcache_configurable import DiskCacheConfigSection, DiskCacheSQLiteConfigSection

# the values differ from the defaults of diskcache, so that they cannot pass by accident
SETTINGS: dict[str, Any] = {
    "disk_min_file_size": 1000,
    "disk_pickle_protocol": 4,
    "statistics": True,
    "tag_index": True,
    "eviction_policy": "least-recently-used",
    "size_limit": 8000,
    "cull_limit": 5,
}
PRAGMAS: dict[str, Any] = {
    "auto_vacuum": 2,
    "cache_size": 100,
    "journal_mode": "delete",
    "mmap_size": 4096,
    "synchronous": 2,
}


def test_nothing_set_passes_nothing_on() -> None:
    """The defaults of diskcache and the stored settings apply."""
    assert not DiskCacheConfigSection().as_cache_kwargs()


def test_only_set_options_are_passed_on() -> None:
    """False and 0 are values that are set; the directory and the shards are not settings."""
    section = DiskCacheConfigSection(directory="x", shards=2, statistics=False, cull_limit=0, timeout=0)
    assert section.as_cache_kwargs() == {"statistics": False, "cull_limit": 0, "timeout": 0}


def test_all_options_arrive_in_the_cache(tmp_path: Path) -> None:
    """diskcache accepts any name, so a wrong one would only show in the settings of the cache."""
    section = DiskCacheConfigSection(
        directory=str(tmp_path),
        timeout=2,
        disk="json",
        disk_compress_level=6,
        sqlite=DiskCacheSQLiteConfigSection(**PRAGMAS),
        **SETTINGS,
    )
    with section.create_cache() as cache:
        assert cache.timeout == 2
        assert isinstance(cache.disk, JSONDisk)
        assert cache.disk.compress_level == 6
        assert cache.disk.min_file_size == 1000
        assert cache.disk.pickle_protocol == 4
        for name in ("statistics", "tag_index", "eviction_policy", "size_limit", "cull_limit"):
            assert getattr(cache, name) == SETTINGS[name]
        for name, value in PRAGMAS.items():
            assert getattr(cache, f"sqlite_{name}") == value


@pytest.mark.parametrize("method", ["create_cache", "create_fanout_cache"])
def test_without_directory_a_temporary_folder_is_used(
    method: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A new one each time, with a warning; diskcache must not get '', which it takes as a folder name."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    directories = []
    for _ in range(2):
        with getattr(DiskCacheConfigSection(), method)() as cache:
            cache["key"] = "value"
            directories.append(Path(cache.directory))
    assert directories[0] != directories[1]
    assert all(directory.parent == tmp_path for directory in directories)
    assert caplog.text.count("using a new temporary folder") == 2


def test_no_warning_with_a_directory(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """The warning is for the temporary folder only."""
    DiskCacheConfigSection(directory=str(tmp_path)).create_cache().close()
    assert not caplog.records


def test_arguments_from_code_win(tmp_path: Path) -> None:
    """Also for the directory and the disk."""
    section = DiskCacheConfigSection(directory=str(tmp_path / "configured"), size_limit=1000, disk="pickle")
    with section.create_cache(directory=tmp_path / "code", size_limit=2000, disk=JSONDisk) as cache:
        assert cache.directory == str(tmp_path / "code")
        assert cache.size_limit == 2000
        assert isinstance(cache.disk, JSONDisk)
    assert not (tmp_path / "configured").exists()


def test_cache_has_no_shards(tmp_path: Path) -> None:
    """shards is for a FanoutCache only."""
    with DiskCacheConfigSection(directory=str(tmp_path), shards=2).create_cache() as cache:
        assert isinstance(cache, Cache)
    assert not (tmp_path / "000").exists()


def test_fanout_cache(tmp_path: Path) -> None:
    """The size limit is divided over the shards."""
    with DiskCacheConfigSection(
        directory=str(tmp_path), shards=2, size_limit=8_000_000
    ).create_fanout_cache() as cache:
        assert isinstance(cache, FanoutCache)
        cache["key"] = "value"
        assert cache["key"] == "value"
    assert sorted(path.name for path in tmp_path.iterdir()) == ["000", "001"]
    with Cache(tmp_path / "000") as shard:
        assert shard.size_limit == 4_000_000


def test_stored_settings(tmp_path: Path) -> None:
    """A Cache keeps a setting that is no longer in the config, a FanoutCache does not keep the size limit."""
    configured = DiskCacheConfigSection(directory=str(tmp_path / "cache"), shards=1, size_limit=8000)
    removed = DiskCacheConfigSection(directory=str(tmp_path / "cache"), shards=1)
    configured.create_cache().close()
    with removed.create_cache() as cache:
        assert cache.size_limit == 8000

    fanout = DiskCacheConfigSection(directory=str(tmp_path / "fanout"), shards=1, size_limit=8000)
    fanout.create_fanout_cache().close()
    DiskCacheConfigSection(directory=fanout.directory, shards=1).create_fanout_cache().close()
    with Cache(tmp_path / "fanout" / "000") as shard:
        assert shard.size_limit == 2**30


def test_disk_is_not_stored(tmp_path: Path) -> None:
    """As the description of 'disk' says: an item of a 'json' cache is not found without that option."""
    with DiskCacheConfigSection(directory=str(tmp_path), disk="json").create_cache() as cache:
        cache["key"] = "value"
    with DiskCacheConfigSection(directory=str(tmp_path)).create_cache() as cache:
        assert isinstance(cache.disk, Disk)
        assert "key" not in cache
        assert len(cache) == 1


@pytest.mark.parametrize("method", ["create_cache", "create_fanout_cache"])
def test_stored_compress_level_needs_json(method: str, tmp_path: Path) -> None:
    """diskcache fails on this with a TypeError that does not say what to do."""
    directory = str(tmp_path)
    getattr(DiskCacheConfigSection(directory=directory, disk="json", disk_compress_level=6), method)().close()
    with pytest.raises(ValueError, match="use disk = 'json'"):
        getattr(DiskCacheConfigSection(directory=directory), method)()


def test_other_type_errors_are_not_changed(tmp_path: Path) -> None:
    """Only the error of the stored compress level gets another message."""
    with pytest.raises(TypeError):
        DiskCacheConfigSection(directory=str(tmp_path)).create_cache(disk_unknown=1)
