"""Main function"""

from diskcache_configurable import cache_from_cli


def main() -> int:
    """Create the cache that the config file describes and look up the answer in it."""
    with cache_from_cli() as cache:
        print(f"directory = {cache.directory}")
        print(f"eviction_policy = {cache.eviction_policy}")
        answer = cache.get("answer")
        if answer is None:
            # a slow calculation would go here
            answer = 6 * 7
            cache.set("answer", answer, expire=3600)
            print(f"answer = {answer}, calculated")
        else:
            print(f"answer = {answer}, from the cache")
    return 0
