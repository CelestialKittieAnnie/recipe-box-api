# Async Lab Timings

## Synchronous Baseline

- **Script:** `sync_baseline.py`
- **Endpoint:** `http://127.0.0.1:5001/nutrition/<ingredient>`
- **Service:** `slow-service` local on port `5001`
- **Execution:** Sequential synchronous `httpx.Client` calls (no async, no threads)

### Measured Totals
- **1 call total:** `1.036 s`
- **3 calls total:** `3.041 s`
- **5 calls total:** `5.054 s`

### Interpretation
Total time grows roughly linearly with the number of sequential calls, because each call blocks on the ~1s `slow-service` delay before the next call starts.

## Threaded I/O (`async_lab/threaded_io.py`)

- **1 call threaded:** `1.043 s` (vs `1.036 s` sequential)
- **3 calls threaded:** `1.049 s` (vs `3.041 s` sequential)
- **5 calls threaded:** `1.135 s` (vs `5.054 s` sequential)

### Interpretation
Threads dramatically reduced total time for 3 and 5 calls because all HTTP requests waited on network I/O concurrently instead of sequentially.

## CPU-Bound Pure Python (`async_lab/cpu_threads.py`)

- **Sequential CPU (4 tasks):** `0.788 s`
- **Threaded CPU (4 tasks, `max_workers=4`):** `0.819 s`

### Interpretation
Threads did not speed up pure-Python CPU work (and were slightly slower due to thread overhead) because CPython's GIL allows only one thread to execute Python bytecode at a time.

## Event Loop Stall vs. Healthy (`async_lab/event_loop.py`)

- **Healthy (`await asyncio.sleep(1)`):** `1.002 s` — interleaved output (`A1, B1, A2, B2`)
- **Stalled (`time.sleep(1)` in `task_a`):** `2.007 s` — sequential output (`A1, A2, B1, B2`)

## Async HTTP with `httpx.AsyncClient` (`async_lab/async_http.py`)

- **2026-12-20 — `async_http.py` (sequential awaits), 3 calls:** `3.048 s`
- **2026-12-20 — `async_http.py` (`asyncio.gather` concurrent), 3 calls:** `1.011 s`

### Interpretation
Sync baseline (3 calls) = `3.041 s`, async sequential = `3.048 s`, async concurrent (`asyncio.gather`) = `1.011 s`; overlapping the 3 independent HTTP waits cuts total time by ~3x.

## Bounded Timeouts (`async_lab/timeouts.py`)

In `timeouts.py` I used a `0.8`-second timeout so the script always finishes in about `0.8` seconds even if the slow service hangs, trading away slow-but-successful responses that would have arrived after `0.8` seconds for predictable responsiveness.

## Challenge: `GET /recipes/async-nutrition` (3 outbound calls, `1.5s` timeout)

- **Sequential baseline (`sync_baseline.py`, 3 calls):** `3.041 s`
- **Concurrent (`GET /recipes/async-nutrition`, service up, 3 calls):** `1.057 s` (`fallback: false`, real data returned)
- **Concurrent (`GET /recipes/async-nutrition`, service down):** `0.011 s` — immediate connection failure caught by `httpx.HTTPError`, returned `{"fallback": true, "nutrition": [], "reason": "slow service unavailable"}` (well under the `1.5s` timeout).
