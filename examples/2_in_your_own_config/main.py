"""Main function"""

from pathlib import Path

from config import ExampleConfig


def main() -> int:
    """Create both caches, with an argument from code next to those of the config file."""
    config = ExampleConfig.get()
    with config.thumbnails.create_cache(statistics=True) as thumbnails:
        thumbnails.set("cat.png", b"a small picture")
        thumbnails.get("cat.png")
        hits, misses = thumbnails.stats()
        print(f"thumbnails = {thumbnails.directory}, hits = {hits}, misses = {misses}")
    with config.sessions.create_fanout_cache() as sessions:
        sessions.set("abc", {"user": "alice"}, expire=3600)
        print(f"sessions = {sessions.directory}, user = {sessions['abc']['user']}")
        print(f"shards = {len(list(Path(sessions.directory).iterdir()))}")
    return 0
