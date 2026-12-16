"""Tests that run the code in the README and load its config files, so that they keep working."""

import os
import re
import subprocess
import sys
import tomllib
from inspect import signature
from pathlib import Path

import pytest

from diskcache_configurable import DiskCacheConfigSection, DiskCacheSQLiteConfigSection

README = Path(__file__).parent.parent / "README.md"


def code_blocks(page: Path, language: str) -> list[str]:
    """The fenced code blocks of a Markdown page in this language."""
    return re.findall(rf"```{language}\n(.*?)```", page.read_text(encoding="utf-8"), re.DOTALL)


CONFIGS = code_blocks(README, "toml")
SNIPPETS = code_blocks(README, "python")


def unknown_options(config: str) -> list[str]:
    """The options of a config file that the sections do not have, which loading it silently ignores."""
    # shortcut: needed while application_settings ignores unknown keys (0.6); re-check when 0.7 is the floor
    section = tomllib.loads(config).get("diskcache_config", {})
    unknown = [name for name in section if name not in signature(DiskCacheConfigSection).parameters]
    return unknown + [
        f"sqlite.{name}"
        for name in section.get("sqlite", {})
        if name not in signature(DiskCacheSQLiteConfigSection).parameters
    ]


def run(folder: Path, config: str, *args: str) -> str:
    """Run Python with this config file in an own folder, and return what it prints."""
    (folder / "config.toml").write_text(config, encoding="utf-8")
    env = {key: value for key, value in os.environ.items() if key != "CACHE_DIR"}
    command = [sys.executable, *args, "-c", "config.toml"]
    result = subprocess.run(command, capture_output=True, text=True, check=False, timeout=120, cwd=folder, env=env)
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_readme_has_the_snippets() -> None:
    """So that the tests below do not pass by finding nothing."""
    assert len(SNIPPETS) == 2
    assert len(CONFIGS) == 2
    assert "[diskcache_config.sqlite]" in CONFIGS[0]
    assert "${env:" in CONFIGS[1]


@pytest.mark.parametrize("config", CONFIGS)
def test_every_config_is_valid(config: str, tmp_path: Path) -> None:
    """Each config file of the README has existing options only and can be shown."""
    assert not unknown_options(config)
    assert run(tmp_path, config, "-m", "diskcache_configurable").startswith("directory = cache\n")


@pytest.mark.parametrize("config", CONFIGS, ids=["settings", "from_environment"])
@pytest.mark.parametrize("snippet", SNIPPETS, ids=["standalone", "own_config"])
def test_snippet_uses_the_cache(snippet: str, config: str, tmp_path: Path) -> None:
    """Each snippet is run as an application, with the config files of the README."""
    (tmp_path / "app.py").write_text(snippet, encoding="utf-8")
    assert run(tmp_path, config, "app.py").strip() == "world"
    assert (tmp_path / "cache" / "cache.db").is_file()
