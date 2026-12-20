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
