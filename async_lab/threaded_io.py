from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

import httpx

BASE_URL = "http://127.0.0.1:5001"


def one_call(ingredient: str):
    with httpx.Client() as client:
        resp = client.get(f"{BASE_URL}/nutrition/{ingredient}")
        resp.raise_for_status()
        return resp.json()


def time_threaded_calls(ingredients: list[str], label: str) -> float:
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=len(ingredients)) as ex:
        futures = [ex.submit(one_call, item) for item in ingredients]
        results = [f.result() for f in futures]
    elapsed = perf_counter() - start
    print(f"{label}: {elapsed:.3f} seconds (got {len(results)})")
    return elapsed


if __name__ == "__main__":
    time_threaded_calls(["eggs"], "one call threaded")
    time_threaded_calls(["rice", "milk", "apple"], "three calls threaded")
    time_threaded_calls(
        ["bread", "cheese", "chicken", "banana", "yogurt"], "five calls threaded"
    )
