import asyncio
from time import perf_counter

import httpx

from app.config import Config

BASE_URL = Config.SLOW_SERVICE_URL
TIMEOUT_SECONDS = 0.8
INGREDIENTS = ["rice", "milk", "apple"]


async def fetch_one(client: httpx.AsyncClient, ingredient: str) -> dict:
    url = f"{BASE_URL}/nutrition/{ingredient}"
    try:
        resp = await asyncio.wait_for(client.get(url), timeout=TIMEOUT_SECONDS)
        resp.raise_for_status()
        return {"ingredient": ingredient, "data": resp.json(), "status": "ok"}
    except asyncio.TimeoutError:
        return {"ingredient": ingredient, "data": None, "error": "timed out"}
    except httpx.HTTPError as exc:
        return {"ingredient": ingredient, "data": None, "error": str(exc)}


async def main():
    start = perf_counter()
    async with httpx.AsyncClient() as client:
        tasks = [fetch_one(client, item) for item in INGREDIENTS]
        results = await asyncio.gather(*tasks)
    elapsed = perf_counter() - start
    print(f"Elapsed: {elapsed:.3f}s")
    for item in results:
        print(item)


if __name__ == "__main__":
    asyncio.run(main())
