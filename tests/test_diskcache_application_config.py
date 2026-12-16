"""Tests for using diskcache-configurable with only a config file."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from diskcache_configurable import cache_from_cli, fanout_cache_from_cli, print_config_from_cli

CONFIG = """
[diskcache_config]
directory = '{directory}'
"""

ALL_KINDS = """
[diskcache_config]
directory = "my_cache"
shards = 4
timeout = 2
disk = "json"
size_limit = 1000

[diskcache_config.sqlite]
journal_mode = "wal"
"""


def write_config(folder: Path, content: str) -> str:
    """Write a config file and return its path"""
    path = folder / "config.toml"
    path.write_text(content, encoding="utf-8")
    return str(path)


def run_module(folder: Path, *args: str, home: Path | None = None) -> subprocess.CompletedProcess[str]:
    """Run 'python -m diskcache_configurable' with these arguments in this folder"""
    env = dict(os.environ)
    if home is not None:
        env |= {"HOME": str(home), "USERPROFILE": str(home)}
    command = [sys.executable, "-m", "diskcache_configurable", *args]
    return subprocess.run(command, capture_output=True, text=True, check=False, timeout=60, env=env, cwd=folder)


def test_cache_from_config_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """The cache follows the file, also when called a second time with another file; keyword arguments are passed on."""
    for name in ("first", "second"):
        config = write_config(tmp_path, CONFIG.format(directory=tmp_path / name))
        monkeypatch.setattr(sys, "argv", ["x", "-c", config])
        with cache_from_cli(statistics=True) as cache:
            assert cache.directory == str(tmp_path / name)
            assert cache.statistics


def test_help_is_left_to_the_application(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """cache_from_cli reads only '-c': '--help' is for the program that uses it, and must not stop it here."""
    config = write_config(tmp_path, CONFIG.format(directory=tmp_path / "cache"))
    monkeypatch.setattr(sys, "argv", ["x", "--help", "-c", config])
    cache_from_cli().close()


def test_fanout_cache_from_config_file(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """With the shards of the file and keyword arguments; '--help' is left to the application here too."""
    config = write_config(tmp_path, CONFIG.format(directory=tmp_path / "cache") + "shards = 2\n")
    monkeypatch.setattr(sys, "argv", ["x", "--help", "-c", config])
    with fanout_cache_from_cli(statistics=True) as cache:
        cache["key"] = "value"
        assert cache.stats() == (0, 0)
        assert cache["key"] == "value"
        assert cache.stats() == (1, 0)
    assert sorted(path.name for path in (tmp_path / "cache").iterdir()) == ["000", "001"]


def test_whole_reference_in_directory(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A reference that is the whole value is filled in."""
    monkeypatch.setenv("CACHE_DIR", str(tmp_path / "from_env"))
    monkeypatch.setattr(sys, "argv", ["x", "-c", write_config(tmp_path, CONFIG.format(directory="${env:CACHE_DIR}"))])
    with cache_from_cli() as cache:
        assert cache.directory == str(tmp_path / "from_env")


def test_print_config(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """What is set is printed with the names of the config file, and the cache is not created."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["x", "-c", write_config(tmp_path, ALL_KINDS)])
    print_config_from_cli()
    assert capsys.readouterr().out.splitlines() == [
        "directory = my_cache",
        f"full directory = {tmp_path / 'my_cache'}",
        "shards = 4",
        "timeout = 2.0",
        "disk = 'json'",
        "size_limit = 1000",
        "sqlite_journal_mode = 'wal'",
    ]
    assert not (tmp_path / "my_cache").exists()


def test_print_full_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A variable is filled in, one that is not set stays visible, and a full path is not printed twice."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("CACHE_ROOT", str(tmp_path / "root"))
    monkeypatch.delenv("NOT_SET", raising=False)
    for directory, expected in (
        ("$CACHE_ROOT/x", [f"full directory = {tmp_path / 'root' / 'x'}"]),
        ("$NOT_SET/x", [f"full directory = {tmp_path / '$NOT_SET' / 'x'}"]),
        (str(tmp_path / "x"), []),
    ):
        monkeypatch.setattr(sys, "argv", ["x", "-c", write_config(tmp_path, CONFIG.format(directory=directory))])
        print_config_from_cli()
        assert capsys.readouterr().out.splitlines() == [f"directory = {directory}", *expected]


def test_print_without_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """The temporary folder is announced, not made."""
    temp = tmp_path / "temp"
    temp.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(temp))
    monkeypatch.setattr(sys, "argv", ["x", "-c", write_config(tmp_path, "[diskcache_config]\n")])
    print_config_from_cli()
    assert "using a new temporary folder" in caplog.text
    assert not list(temp.iterdir())


def test_config_file_that_is_asked_for_must_exist(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A mistyped path would otherwise give a confusing message about a missing directory."""
    monkeypatch.setattr(sys, "argv", ["x", "-c", str(tmp_path / "typo.toml")])
    with pytest.raises(FileNotFoundError, match="typo.toml"):
        cache_from_cli()
    with pytest.raises(SystemExit, match="config file not found"):
        print_config_from_cli()


def test_python_m_help(tmp_path: Path) -> None:
    """The command itself does have help."""
    result = run_module(tmp_path, "--help")
    assert result.returncode == 0, result.stderr
    assert "--config_filepath" in result.stdout


def test_python_m(tmp_path: Path) -> None:
    """'python -m diskcache_configurable -c <file>' prints the config."""
    result = run_module(tmp_path, "-c", write_config(tmp_path, CONFIG.format(directory="cache")))
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["directory = cache", f"full directory = {tmp_path / 'cache'}"]


def test_python_m_without_config_file(tmp_path: Path) -> None:
    """Zero config works. An empty home, so that a default config file of whoever runs this is not found."""
    result = run_module(tmp_path, home=tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["directory = (a new temporary folder)"]
    assert "WARNING: no cache directory is configured" in result.stderr


def test_python_m_shows_warnings(tmp_path: Path) -> None:
    """The command is for checking a config file, so what application_settings warns about must be shown."""
    config = write_config(tmp_path, CONFIG.format(directory="${env:HOME}/cache"))
    result = run_module(tmp_path, "-c", config)
    assert result.returncode == 1
    assert "WARNING: " in result.stderr
    assert "invalid configuration" in result.stderr


@pytest.mark.parametrize(
    "content",
    [
        '[diskcache_config]\ndirectory = "cache"\nsize_limit = -1\n',
        "[diskcache_config]\ndirectory = cache\n",  # not quoted, so not TOML
    ],
)
def test_python_m_with_invalid_config(content: str, tmp_path: Path) -> None:
    """The exit code says that it failed, with a message and without a traceback."""
    result = run_module(tmp_path, "-c", write_config(tmp_path, content))
    assert result.returncode == 1
    assert "invalid configuration" in result.stderr
    assert "Traceback" not in result.stderr
