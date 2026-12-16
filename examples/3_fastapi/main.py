"""A FastAPI application with a cache that is configured in a file."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from config import ExampleConfig
from fastapi import FastAPI

# one cache for the whole application
cache = ExampleConfig.get().cache.create_cache()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Close the cache when the application stops."""
    yield
    cache.close()


app = FastAPI(lifespan=lifespan)


# not 'async def': diskcache blocks while it reads and writes, so FastAPI must run this in a thread
@app.get("/square/{number}")
def square(number: int) -> dict[str, int | bool]:
    """Show the square of a number, and whether it came from the cache."""
    result = cache.get(number)
    cached = result is not None
    if not cached:
        result = number * number
        cache.set(number, result, expire=60)
    return {"square": result, "cached": cached}


def main() -> int:
    """Serve the application."""
    uvicorn.run(app)
    return 0
