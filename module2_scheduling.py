"""
module2_scheduling.py
─────────────────────
MODULE 2 — PROCESSOR SCHEDULING MODULE
Simulates static vs dynamic load balancing across
multiple processors and measures completion time.
"""

import time
import threading
import random
import queue

from utils import make_svg, save_csv


# =============================================================
#  CONSTANTS
# =============================================================

M2_NUM_TASKS        = 16
M2_PROCESSOR_COUNTS = [1, 2, 4, 8]


# =============================================================
#  INTERNAL HELPERS
# =============================================================

def _simulate_task(duration):
    """Simulate a variable-length task using sleep (not busy-wait)."""
    time.sleep(duration * 0.005)


# -- Static load balancing --
def _static_worker(tasks, res, idx):
    t = time.perf_counter()
    for task in tasks:
        _simulate_task(task)
    res[idx] = time.perf_counter() - t


def static_balance(num_procs, task_loads):
    n     = len(task_loads)
    chunk = max(1, n // num_procs)
    res   = [0.0] * num_procs
    threads = []
    start = time.perf_counter()
    for i in range(num_procs):
        s = i * chunk
        e = (i + 1) * chunk if i < num_procs - 1 else n
        t = threading.Thread(target=_static_worker, args=(task_loads[s:e], res, i))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    return time.perf_counter() - start


# -- Dynamic load balancing --
def _dynamic_worker(task_queue, res, idx, lock):
    total = 0.0
    while True:
        try:
            task = task_queue.get_nowait()
            _simulate_task(task)
            total += task
        except queue.Empty:
            break
    with lock:
        res[idx] = total


def dynamic_balance(num_procs, task_loads):
    tq   = queue.Queue()
    for task in task_loads:
        tq.put(task)
    res     = [0.0] * num_procs
    lock    = threading.Lock()
    threads = []
    start   = time.perf_counter()
    for i in range(num_procs):
        t = threading.Thread(target=_dynamic_worker, args=(tq, res, i, lock))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    return time.perf_counter() - start


# =============================================================
#  PUBLIC ENTRY POINT
# =============================================================

def run_module2():
    print("\n" + "=" * 60)
    print("  MODULE 2 — PROCESSOR SCHEDULING MODULE")
    print("  Static vs Dynamic Load Balancing")
    print("  Tasks: {}  |  Load range: 1-20 (imbalanced)".format(M2_NUM_TASKS))
    print("=" * 60)

    static_times  = []
    dynamic_times = []

    print("\n  {:>10} | {:>12} | {:>13} | {}".format(
        "Processors", "Static (s)", "Dynamic (s)", "Task Loads"))
    print("  " + "-" * 72)

    for np_ in M2_PROCESSOR_COUNTS:
        task_loads = [random.randint(1, 20) for _ in range(M2_NUM_TASKS)]

        st = static_balance(np_, task_loads)
        dt = dynamic_balance(np_, task_loads)
        static_times.append(st)
        dynamic_times.append(dt)

        print("  {:>10} | {:>12.4f} | {:>13.4f} | {}".format(
            np_, st, dt, task_loads))

    save_csv("m2_results.csv",
             ["Processors", "Static_s", "Dynamic_s"],
             [[M2_PROCESSOR_COUNTS[i],
               "{:.4f}".format(static_times[i]),
               "{:.4f}".format(dynamic_times[i])]
              for i in range(len(M2_PROCESSOR_COUNTS))])

    make_svg("m2_fig1_scheduling.svg",
             "Figure 5: Scheduling : Completion Time vs Processor Count",
             "Number of Processors", "Completion Time (s)",
             [{"label": "Static Balancing",  "values": static_times,  "color": "#6A1B9A"},
              {"label": "Dynamic Balancing", "values": dynamic_times, "color": "#E65100"}],
             M2_PROCESSOR_COUNTS)

    print("\n  Module 2 complete. Files: m2_results.csv, m2_fig1.svg")


if __name__ == "__main__":
    run_module2()
