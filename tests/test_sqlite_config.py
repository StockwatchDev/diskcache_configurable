"""Tests for the DiskCacheSQLiteConfigSection: the SQLite pragmas of a cache."""

from typing import Any

import pytest
from application_settings import ValidationError
from diskcache.core import DEFAULT_SETTINGS

from diskcache_configurable import DiskCacheSQLiteConfigSection


def test_nothing_is_set_by_default() -> None:
    """The stored settings and the defaults of diskcache apply."""
    assert all(value is None for value in vars(DiskCacheSQLiteConfigSection()).values())


def test_options_are_those_of_diskcache() -> None:
    """Without the prefix 'sqlite_'."""
    expected = {name.removeprefix("sqlite_") for name in DEFAULT_SETTINGS if name.startswith("sqlite_")}
    assert set(vars(DiskCacheSQLiteConfigSection())) == expected


def test_defaults_of_diskcache_are_valid() -> None:
    """So that they can be written in a config file."""
    defaults = {
        name.removeprefix("sqlite_"): value for name, value in DEFAULT_SETTINGS.items() if name.startswith("sqlite_")
    }
    assert vars(DiskCacheSQLiteConfigSection(**defaults)) == defaults


@pytest.mark.parametrize(
    "options",
    [
        {"auto_vacuum": 3},
        {"cache_size": "1; DROP TABLE Cache"},
        {"journal_mode": "wal; DROP TABLE Cache"},
        {"mmap_size": -1},
        {"synchronous": 4},
    ],
)
def test_invalid_values_are_refused(options: dict[str, Any]) -> None:
    """diskcache pastes the values into SQL statements."""
    with pytest.raises(ValidationError):
        DiskCacheSQLiteConfigSection(**options)
