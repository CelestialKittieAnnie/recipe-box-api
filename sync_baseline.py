from time import perf_counter

import httpx

BASE_URL = "http://127.0.0.1:5001"


def time_calls(ingredients: list[str], label: str) -> float:
    start = perf_counter()
    with httpx.Client() as client:
        for item in ingredients:
            resp = client.get(f"{BASE_URL}/nutrition/{item}")
            resp.raise_for_status()
    elapsed = perf_counter() - start
    print(f"{label}: {elapsed:.3f} seconds")
    return elapsed


if __name__ == "__main__":
    time_calls(["eggs"], "one call total")
    time_calls(["rice", "milk", "apple"], "three calls total")
    time_calls(["bread", "cheese", "chicken", "banana", "yogurt"], "five calls total")
