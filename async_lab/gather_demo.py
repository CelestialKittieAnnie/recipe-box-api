import asyncio
import time


async def spell(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{name} ({delay}s)"


async def main():
    durations = [("A", 2.0), ("B", 0.5), ("C", 1.0)]

    # Sequential: expected ~= 2.0 + 0.5 + 1.0 = 3.5s
    seq_start = time.perf_counter()
    seq_results = []
    for name, delay in durations:
        seq_results.append(await spell(name, delay))
    seq_elapsed = time.perf_counter() - seq_start
    print(f"Sequential -> predicted: 3.500s | measured: {seq_elapsed:.3f}s")
    print("Sequential results:", seq_results)

    # Concurrent: expected ~= max(2.0, 0.5, 1.0) = 2.0s
    conc_start = time.perf_counter()
    tasks = [asyncio.create_task(spell(name, delay)) for name, delay in durations]
    conc_results = await asyncio.gather(*tasks)
    conc_elapsed = time.perf_counter() - conc_start
    print(f"Concurrent -> predicted: 2.000s | measured: {conc_elapsed:.3f}s")
    print("Concurrent results (positional order):", conc_results)


if __name__ == "__main__":
    asyncio.run(main())
