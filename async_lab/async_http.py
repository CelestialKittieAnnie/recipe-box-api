import asyncio
from time import perf_counter

import httpx

BASE_URL = "http://127.0.0.1:5001"
INGREDIENTS = ["rice", "milk", "apple"]


async def run_sequential(client: httpx.AsyncClient):
    start = perf_counter()
    resps = []
    for item in INGREDIENTS:
        resp = await client.get(f"{BASE_URL}/nutrition/{item}")
        resp.raise_for_status()
        resps.append(resp.json())
    elapsed = perf_counter() - start
    print(f"async sequential (3 calls): {elapsed:.3f}s -> {[r['ingredient'] for r in resps]}")
    return elapsed


async def run_concurrent(client: httpx.AsyncClient):
    start = perf_counter()
    tasks = [client.get(f"{BASE_URL}/nutrition/{item}") for item in INGREDIENTS]
    resps = await asyncio.gather(*tasks)
    for r in resps:
        r.raise_for_status()
    data = [r.json() for r in resps]
    elapsed = perf_counter() - start
    print(f"async concurrent (3 calls): {elapsed:.3f}s -> {[r['ingredient'] for r in data]}")
    return elapsed


async def main():
    async with httpx.AsyncClient() as client:
        await run_sequential(client)
        await run_concurrent(client)


if __name__ == "__main__":
    asyncio.run(main())
