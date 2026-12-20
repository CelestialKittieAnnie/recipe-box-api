"""
JS vs Python async intuition note:
In JS, calling an async function starts execution immediately and returns a running Promise.
In Python, calling an async def just creates a coroutine object; it doesn't start running.
The event loop only starts running it when I await it from another coroutine or pass it to
asyncio.run() as the single entry point.
"""

import asyncio


async def inner_spell() -> str:
    print("inner: start")
    await asyncio.sleep(0.1)
    print("inner: end")
    return "inner-result"


async def middle_spell() -> str:
    print("middle: start")
    inner_val = await inner_spell()
    await asyncio.sleep(0.1)
    print("middle: end")
    return f"middle({inner_val})"


async def main_spell() -> str:
    print("main: start")
    middle_val = await middle_spell()
    await asyncio.sleep(0.1)
    print("main: end")
    return f"final({middle_val})"


if __name__ == "__main__":
    # Bare call: creates a coroutine object without running its body
    coro_obj = main_spell()
    print("bare call gave:", coro_obj)

    # Single explicit entry point that starts the event loop
    result = asyncio.run(main_spell())
    print("final result:", result)
