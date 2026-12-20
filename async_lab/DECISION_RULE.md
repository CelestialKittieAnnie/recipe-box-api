# Execution Model Decision Rule (DRAFT)

## 1. Synchronous (one call at a time)
If the workload is simple, sequential, or only makes a single I/O call (or has strict step-by-step dependencies) → I choose **synchronous**, and I reject **threads** because thread-pool setup/synchronization adds unnecessary complexity, and I reject **async** because an event loop is overkill when there is nothing to overlap.

## 2. Threaded (`ThreadPoolExecutor`)
If the workload is **I/O-bound** with a moderate number of independent blocking calls (e.g., 3–20 HTTP requests or disk reads using standard blocking libraries) → I choose **threads**, and I reject **synchronous** because waiting sequentially wastes wall-clock time, and I reject **async** because threads let us overlap I/O without rewriting blocking code into async/await. (Note: threads help when waiting on I/O, not when burning CPU in pure Python due to the GIL; for CPU-bound parallelism, I would use **processes** instead.)

## 3. Asynchronous
If the workload is **highly concurrent I/O** (many simultaneous network connections or high-throughput waiting) → I choose **async**, and I reject **synchronous** because it cannot overlap waiting, and I reject **threads** because spawning hundreds or thousands of OS threads has high memory and context-switching overhead. Async comes with extra complexity and isn't automatically better for simple scripts or CPU-bound work.
