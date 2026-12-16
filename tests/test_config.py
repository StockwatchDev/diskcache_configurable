"""Tests for the DiskCacheConfigSection: which values are accepted."""

import math
from dataclasses import fields
from pathlib import Path
from typing import Any

import pytest
from application_settings import ConfigBase, ValidationError, dataclass
from diskcache.core import DEFAULT_SETTINGS, EVICTION_POLICY

from diskcache_configurable import DiskCacheConfigSection


def test_nothing_is_set_by_default() -> None:
    """The stored settings and the defaults of diskcache apply; there is no default folder."""
    section = DiskCacheConfigSection()
    assert section.directory == ""
    assert all(getattr(section, field.name) is None for field in fields(section) if field.type.endswith("| None"))


def test_every_setting_of_diskcache_is_an_option() -> None:
    """A new setting of diskcache must not be forgotten; the sqlite_ ones are in their own section."""
    settings = {name for name in DEFAULT_SETTINGS if not name.startswith("sqlite_")}
    assert settings <= {field.name for field in fields(DiskCacheConfigSection)}


@pytest.mark.parametrize("policy", EVICTION_POLICY)
def test_every_eviction_policy_of_diskcache_is_accepted(policy: str) -> None:
    """The possibilities are written out in the section."""
    assert DiskCacheConfigSection(eviction_policy=policy).eviction_policy == policy  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "options",
    [
        {"timeout": -1},
        {"directory": "${env:HOME}/cache"},
        {"directory": "cache/${secret:name}"},
        {"timeout": math.inf},
        {"timeout": 2_000_001},
        {"shards": 0},
        {"disk": "yaml"},
        {"disk": "json", "disk_compress_level": 10},
        {"disk_compress_level": 1},
        {"disk": "pickle", "disk_compress_level": 1},
        {"disk_min_file_size": -1},
        {"disk_pickle_protocol": 99},
        {"eviction_policy": "least-recently-added"},
        {"size_limit": -1},
        {"cull_limit": -1},
    ],
)
def test_invalid_values_are_refused(options: dict[str, Any]) -> None:
    """diskcache accepts most of these and fails later, or not at all."""
    with pytest.raises(ValidationError):
        DiskCacheConfigSection(**options)


def test_load_from_file(tmp_path: Path) -> None:
    """With the sqlite section; a number given as text, as a reference to an environment variable does, is converted."""
    config_file = tmp_path / "config.toml"
    config_file.write_text(
        """
[cache]
directory = "my_cache"
timeout = 2
disk = "json"
disk_compress_level = 6
size_limit = "1000"

[cache.sqlite]
journal_mode = "wal"
""",
        encoding="utf-8",
    )

    @dataclass(frozen=True)
    class ExampleConfig(ConfigBase):
        """Config for this test"""

        cache: DiskCacheConfigSection = DiskCacheConfigSection()

    ExampleConfig.set_filepath(config_file, load=True)
    section = ExampleConfig.get().cache
    assert section.directory == "my_cache"
    assert section.timeout == 2.0
    assert section.disk == "json"
    assert section.disk_compress_level == 6
    assert section.size_limit == 1000
    assert section.sqlite.journal_mode == "wal"
