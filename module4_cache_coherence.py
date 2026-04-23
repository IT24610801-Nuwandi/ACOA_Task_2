"""
module4_cache_coherence.py
──────────────────────────
MODULE 4 — CACHE COHERENCE MODULE
Demonstrates false sharing, true sharing, and cache-aligned
(baseline) scenarios and measures the execution time penalty.

FIX: Function was named run() — renamed to run_module4() so
     main.py can import and call it consistently.
"""

import time
import threading

from utils import make_svg, save_csv


# =============================================================
#  CONSTANTS
# =============================================================

M4_ITERATIONS  = 200_000
M4_NUM_THREADS = 4


# =============================================================
#  INTERNAL HELPERS
# =============================================================

def _false_share_worker(arr, idx, n):
    """Adjacent elements in same list → simulates false sharing."""
    for _ in range(n):
        arr[idx] += 1


def _true_share_worker(arr, lock, n):
    """All threads update index 0 — true sharing with lock overhead."""
    for _ in range(n):
        with lock:
            arr[0] += 1


def _aligned_worker(counters, idx, n):
    """Each thread has its own counter — no sharing, baseline."""
    local = 0
    for _ in range(n):
        local += 1
    counters[idx] = local


# =============================================================
#  PUBLIC ENTRY POINT
# =============================================================

def run_module4():
    print("\n" + "=" * 60)
    print("  MODULE 4 — CACHE COHERENCE MODULE")
    print("  False Sharing vs True Sharing vs Cache-Aligned")
    print("  Threads: {}  |  Iterations: {:,}".format(M4_NUM_THREADS, M4_ITERATIONS))
    print("  NOTE: Python simulates coherence overhead via GIL/lock")
    print("=" * 60)

    results = {}

    # --- False Sharing ---
    arr = [0] * M4_NUM_THREADS
    threads = [
        threading.Thread(target=_false_share_worker, args=(arr, i, M4_ITERATIONS))
        for i in range(M4_NUM_THREADS)
    ]
    start = time.perf_counter()
    for t in threads: t.start()
    for t in threads: t.join()
    results["False Sharing"] = time.perf_counter() - start
    print("\n  False Sharing  : {:.4f}s".format(results["False Sharing"]))

    # --- True Sharing ---
    arr2 = [0]
    lock = threading.Lock()
    threads2 = [
        threading.Thread(target=_true_share_worker, args=(arr2, lock, M4_ITERATIONS))
        for _ in range(M4_NUM_THREADS)
    ]
    start = time.perf_counter()
    for t in threads2: t.start()
    for t in threads2: t.join()
    results["True Sharing"] = time.perf_counter() - start
    print("  True Sharing   : {:.4f}s".format(results["True Sharing"]))

    # --- Cache-Aligned (baseline) ---
    counters = [0] * M4_NUM_THREADS
    threads3 = [
        threading.Thread(target=_aligned_worker, args=(counters, i, M4_ITERATIONS))
        for i in range(M4_NUM_THREADS)
    ]
    start = time.perf_counter()
    for t in threads3: t.start()
    for t in threads3: t.join()
    results["Cache-Aligned"] = time.perf_counter() - start
    print("  Cache-Aligned  : {:.4f}s".format(results["Cache-Aligned"]))

    # --- Penalty calculation ---
    baseline = results["Cache-Aligned"]
    print("\n  Performance Penalty vs Cache-Aligned Baseline:")
    for k, v in results.items():
        penalty = ((v - baseline) / baseline * 100) if baseline > 0 else 0.0
        print("    {:15s}: {:+.1f}%".format(k, penalty))

    # --- CSV export ---
    labels = list(results.keys())
    values = list(results.values())
    save_csv("m4_results.csv",
             ["Scenario", "Time_s", "Penalty_%"],
             [[labels[i], "{:.4f}".format(values[i]),
               "{:.1f}".format((values[i] - baseline) / baseline * 100
                               if baseline > 0 else 0)]
              for i in range(len(labels))])

    # --- Graph ---
    x_pos = list(range(1, len(labels) + 1))
    make_svg("m4_fig1_cache.svg",
             "Figure 7: Cache Coherence : Execution Time by Scenario",
             "Scenario (1=False Sharing, 2=True Sharing, 3=Aligned)",
             "Execution Time (s)",
             [{"label": "Cache Scenarios", "values": values, "color": "#6A1B9A"}],
             x_pos)

    print("\n  Module 4 complete. Files: m4_results.csv, m4_fig1.svg")
    return results, baseline


if __name__ == "__main__":
    run_module4()
