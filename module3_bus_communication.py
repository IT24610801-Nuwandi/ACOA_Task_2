"""
module3_bus_communication.py
────────────────────────────
MODULE 3 — BUS & COMMUNICATION MODULE
Models a shared bus with contention (exponential backoff)
vs controlled arbitration (semaphore) across 1, 2, 4, 8
simulated processors.

FIX: The original code reused the contended lock inside the
controlled scenario. Each scenario now uses its own
independent lock/semaphore and append-lock.
"""

import time
import threading

from utils import make_svg, save_csv


# =============================================================
#  CONSTANTS
# =============================================================

M3_TRANSFERS_PER_PROC = 5
M3_TRANSFER_TIME      = 0.01    # seconds per transfer
M3_PROCESSOR_COUNTS   = [1, 2, 4, 8]


# =============================================================
#  INTERNAL HELPERS
# =============================================================

def _contended_proc(proc_id, num_transfers, times_list, bus_lock, append_lock):
    """
    Processor competes for bus without ordered arbitration.
    Uses exponential backoff on contention to simulate realistic
    bus contention overhead — shows degradation at higher counts.
    """
    total_wait = 0.0
    for _ in range(num_transfers):
        backoff = 0.001
        while True:
            wait_start = time.perf_counter()
            acquired   = bus_lock.acquire(blocking=False)
            if acquired:
                total_wait += time.perf_counter() - wait_start
                time.sleep(M3_TRANSFER_TIME)
                bus_lock.release()
                break
            else:
                time.sleep(backoff)
                backoff     = min(backoff * 2, 0.05)
                total_wait += backoff
    with append_lock:
        times_list.append(total_wait)


def _controlled_proc(proc_id, num_transfers, times_list, semaphore, append_lock):
    """Processor uses semaphore-based arbitration (ordered, fair access)."""
    total_wait = 0.0
    for _ in range(num_transfers):
        wait_start = time.perf_counter()
        semaphore.acquire()
        total_wait += time.perf_counter() - wait_start
        time.sleep(M3_TRANSFER_TIME * 0.8)
        semaphore.release()
    with append_lock:
        times_list.append(total_wait)


# =============================================================
#  PUBLIC ENTRY POINT
# =============================================================

def run_module3():
    print("\n" + "=" * 60)
    print("  MODULE 3 — BUS & COMMUNICATION MODULE")
    print("  Shared bus contention vs semaphore arbitration control")
    print("=" * 60)

    contended_times  = []
    controlled_times = []

    print("\n  {:>10} | {:>16} | {:>18}".format(
        "Processors", "Contended (s)", "Controlled (s)"))
    print("  " + "-" * 52)

    for np_ in M3_PROCESSOR_COUNTS:

        # --- Contended: exponential backoff, no ordering ---
        bus_lock    = threading.Lock()
        append_lock1 = threading.Lock()
        wt1 = []
        threads = [
            threading.Thread(
                target=_contended_proc,
                args=(i, M3_TRANSFERS_PER_PROC, wt1, bus_lock, append_lock1))
            for i in range(np_)
        ]
        start = time.perf_counter()
        for t in threads: t.start()
        for t in threads: t.join()
        ct = time.perf_counter() - start
        contended_times.append(ct)

        # --- Controlled: semaphore arbitration ---
        sem          = threading.Semaphore(1)
        append_lock2 = threading.Lock()
        wt2 = []
        threads2 = [
            threading.Thread(
                target=_controlled_proc,
                args=(i, M3_TRANSFERS_PER_PROC, wt2, sem, append_lock2))
            for i in range(np_)
        ]
        start2 = time.perf_counter()
        for t in threads2: t.start()
        for t in threads2: t.join()
        ctl = time.perf_counter() - start2
        controlled_times.append(ctl)

        print("  {:>10} | {:>16.4f} | {:>18.4f}".format(np_, ct, ctl))

    save_csv("m3_results.csv",
             ["Processors", "Contended_s", "Controlled_s"],
             [[M3_PROCESSOR_COUNTS[i],
               "{:.4f}".format(contended_times[i]),
               "{:.4f}".format(controlled_times[i])]
              for i in range(len(M3_PROCESSOR_COUNTS))])

    make_svg("m3_fig1_bus.svg",
             "Figure 6: Bus Transfer Time vs Processor Count",
             "Number of Processors", "Total Transfer Time (s)",
             [{"label": "Contended (backoff)",      "values": contended_times,  "color": "#C62828"},
              {"label": "Controlled (arbitration)",  "values": controlled_times, "color": "#1565C0"}],
             M3_PROCESSOR_COUNTS)

    print("\n  Module 3 complete. Files: m3_results.csv, m3_fig1.svg")


if __name__ == "__main__":
    run_module3()
