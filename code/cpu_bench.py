"""CPU benchmark of the detector pipeline: per-event cost and memory."""
import time, tracemalloc, math
import numpy as np

RS = [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]


def run(n=5000, reps=20):
    rng = np.random.default_rng(0)
    g = rng.exponential(1.0, n)
    ts = np.cumsum(g) * 60.0  # 60 s mean gap
    tracemalloc.start()
    t0 = time.perf_counter()
    for _ in range(reps):
        logs = np.array([np.log1p(r) - r * g for r in RS])
        bank = np.cumsum(np.logaddexp.reduce(logs, axis=0) - math.log(len(RS)))
        cus = np.cumsum(np.maximum(1.0 - g, 0.0))
        _ = bank[-1] + cus[-1]
    dt = (time.perf_counter() - t0) / reps
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return n, dt, cur, peak


for n in [1000, 5000, 20000]:
    n_, dt, cur, peak = run(n)
    print(f"n={n_:6d}  per_event={dt/n_*1e6:7.3f} us  events/s={n_/dt:10.0f}  "
          f"peak={peak/1024:.1f} KiB  retained={cur/1024:.1f} KiB", flush=True)
