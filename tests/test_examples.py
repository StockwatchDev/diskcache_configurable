"""Tests that run the examples, so that they keep working."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).parent.parent / "examples"


def run_example(name: str, folder: Path, **env: str) -> list[str]:
    """Run an example the way that its documentation says, in a new process because they all have a 'config' module.
    Returns the lines that it prints."""
    command = [sys.executable, str(EXAMPLES / name), "-c", str(EXAMPLES / name / "config.toml")]
    environment = {key: value for key, value in os.environ.items() if key != "THUMBNAIL_CACHE_DIR"} | env
    result = subprocess.run(
        command, capture_output=True, text=True, check=False, timeout=120, cwd=folder, env=environment
    )
    assert result.returncode == 0, result.stderr
    return result.stdout.splitlines()


def test_standalone(tmp_path: Path) -> None:
    """The first example keeps its answer between two runs."""
    expected = ["directory = cache", "eviction_policy = least-recently-used"]
    assert run_example("1_standalone", tmp_path) == [*expected, "answer = 42, calculated"]
    assert run_example("1_standalone", tmp_path) == [*expected, "answer = 42, from the cache"]


@pytest.mark.parametrize(
    "env, thumbnails",
    [({}, "cache/thumbnails"), ({"THUMBNAIL_CACHE_DIR": "from_env"}, "from_env")],
)
def test_in_your_own_config(env: dict[str, str], thumbnails: str, tmp_path: Path) -> None:
    """The second example has a Cache, whose folder can come from the environment, and a FanoutCache."""
    assert run_example("2_in_your_own_config", tmp_path, **env) == [
        f"thumbnails = {thumbnails}, hits = 1, misses = 0",
        "sessions = cache/sessions, user = alice",
        "shards = 4",
    ]


def test_fastapi(tmp_path: Path) -> None:
    """The third example calculates once and then answers from the cache; no server, the ASGI app is called."""
    pytest.importorskip("fastapi")
    script = f"""
import asyncio, json, sys
sys.path.insert(0, {str(EXAMPLES / "3_fastapi")!r})
sys.argv = ["x", "-c", {str(EXAMPLES / "3_fastapi" / "config.toml")!r}]
import config, main

async def call():
    sent = []
    async def receive():
        return {{"type": "http.request", "body": b"", "more_body": False}}
    async def send(message):
        sent.append(message)
    scope = {{"type": "http", "method": "GET", "path": "/square/7", "query_string": b"", "headers": [],
              "scheme": "http", "server": ("test", 80), "client": ("test", 1), "root_path": "", "http_version": "1.1"}}
    await main.app(scope, receive, send)
    return [sent[0]["status"], json.loads(sent[1]["body"])]

async def twice():
    return [await call(), await call()]

print(json.dumps(asyncio.run(twice())))
main.cache.close()
"""
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=False, timeout=120, cwd=tmp_path
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == [
        [200, {"square": 49, "cached": False}],
        [200, {"square": 49, "cached": True}],
    ]
