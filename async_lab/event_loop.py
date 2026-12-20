import asyncio
import time


async def task_a():
    print("A1")
    await asyncio.sleep(1)
    print("A2")


async def task_b():
    print("B1")
    await asyncio.sleep(1)
    print("B2")


async def main():
    await asyncio.gather(task_a(), task_b())


if __name__ == "__main__":
    start = time.perf_counter()
    asyncio.run(main())
    end = time.perf_counter()
    print(f"Elapsed: {end - start:.3f}s")
