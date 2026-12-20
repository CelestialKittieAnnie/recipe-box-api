from concurrent.futures import ThreadPoolExecutor
from time import perf_counter


def cpu_work():
    total = 0
    for i in range(10_000_000):
        total += i
    return total


def run_sequential(count: int) -> float:
    start = perf_counter()
    for _ in range(count):
        cpu_work()
    elapsed = perf_counter() - start
    print(f"sequential cpu: {elapsed:.3f} seconds")
    return elapsed


def run_threaded(count: int) -> float:
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(cpu_work) for _ in range(count)]
        results = [f.result() for f in futures]
    elapsed = perf_counter() - start
    print(f"threaded cpu: {elapsed:.3f} seconds (tasks={len(results)})")
    return elapsed


if __name__ == "__main__":
    run_sequential(4)
    run_threaded(4)
