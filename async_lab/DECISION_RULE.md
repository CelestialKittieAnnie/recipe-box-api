# Execution Model Decision Rule (Working Rule)

## 1. Synchronous (one call at a time)
If the workload is simple, sequential, or only makes a single I/O call (or has strict step-by-step dependencies) → I choose **synchronous**, and I reject **threads** and **async** because concurrency adds unnecessary complexity when there is nothing to overlap.

## 2. Threaded (`ThreadPoolExecutor`)
If the workload is **I/O-bound** with a moderate number of independent blocking calls using standard synchronous libraries → I choose **threads** (3 calls: `1.049s` threaded vs `3.041s` sync), and I reject **synchronous** because waiting sequentially wastes wall-clock time. For CPU-bound parallelism in pure Python, threads don't help due to the GIL (`0.819s` threaded vs `0.788s` sequential), so I would use **processes** instead.

## 3. Asynchronous (`httpx.AsyncClient` + `asyncio.gather`)
If the workload is **I/O-bound outbound HTTP** where we can fire several independent calls (or high-concurrency I/O) → I choose **async + `asyncio.gather`** (3 calls: `1.011s` concurrent vs `3.048s` async sequential and `3.041s` sync baseline), because overlapping waits cuts total time to ~the single slowest call without OS thread overhead. I reject **synchronous** and **async-sequential** because they serialize waits unnecessarily.

## 4. `GET /recipes/async-nutrition` Endpoint Justification
- **Workload:** 3 independent outbound I/O-bound HTTP calls to the slow nutrition service.
- **Why synchronous was rejected:** It would wait for each call one by one (`~3.041s`, sum of all call latencies).
- **Why threads were rejected:** Threads add pool/synchronization overhead, there is no CPU-bound work here, and we already have async Flask + `httpx.AsyncClient` wired up.
- **Why async was chosen:** `asyncio.gather` + `httpx.AsyncClient` overlaps the 3 outbound waits so they finish in `1.057s`, and `asyncio.wait_for(..., timeout=1.5)` bounds latency with a clear fallback if the service hangs or is unavailable.
