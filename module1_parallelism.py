"""
module1_parallelism.py
──────────────────────
MODULE 1 — PARALLELISM MODULE
Compares sequential vs multithreading vs multiprocessing
using matrix multiplication as the benchmark task.
"""

import time
import threading
import multiprocessing
import random

from utils import make_svg, save_csv


# =============================================================
#  CONSTANTS
# =============================================================

MATRIX_SIZE   = 200
THREAD_COUNTS = [1, 2, 4, 8]
RUNS          = 2


# =============================================================
#  INTERNAL HELPERS
# =============================================================

def _make_matrix(n):
    return [[random.uniform(0.1, 1.0) for _ in range(n)] for _ in range(n)]


def _mult_rows(A, B, s, e):
    n = len(B)
    res = []
    for i in range(s, e):
        row = [sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)]
        res.append(row)
    return res


def _seq_mult(A, B):
    t = time.perf_counter()
    _mult_rows(A, B, 0, len(A))
    return time.perf_counter() - t


def _thread_worker(A, B, res, idx, s, e, lock):
    chunk = _mult_rows(A, B, s, e)
    with lock:
        res[idx] = chunk


def _threaded_mult(A, B, nt):
    n   = len(A)
    rpt = n // nt
    res = [None] * nt
    lock = threading.Lock()
    threads = []
    t = time.perf_counter()
    for i in range(nt):
        s = i * rpt
        e = (i + 1) * rpt if i < nt - 1 else n
        th = threading.Thread(target=_thread_worker, args=(A, B, res, i, s, e, lock))
        threads.append(th)
        th.start()
    for th in threads:
        th.join()
    return time.perf_counter() - t


def _proc_worker(args):
    A, B, s, e = args
    return _mult_rows(A, B, s, e)


def _proc_mult(A, B, np_):
    n  = len(A)
    cs = n // np_
    tasks = [(A, B, i * cs, (i + 1) * cs if i < np_ - 1 else n)
             for i in range(np_)]
    t = time.perf_counter()
    pool = multiprocessing.Pool(processes=np_)
    pool.map(_proc_worker, tasks)
    pool.close()
    pool.join()
    return time.perf_counter() - t


# =============================================================
#  PUBLIC ENTRY POINT
# =============================================================

def run_module1():
    print("\n" + "=" * 60)
    print("  MODULE 1 — PARALLELISM MODULE")
    print("  Task: Matrix Multiplication ({}x{})".format(MATRIX_SIZE, MATRIX_SIZE))
    print("=" * 60)

    A = _make_matrix(MATRIX_SIZE)
    B = _make_matrix(MATRIX_SIZE)

    # --- Sequential ---
    st = sum(_seq_mult(A, B) for _ in range(RUNS)) / RUNS
    print("\n  [SEQUENTIAL]  {:.4f}s".format(st))

    # --- Multithreading ---
    print("\n  [MULTITHREADING]")
    tt = []
    for n in THREAD_COUNTS:
        avg = sum(_threaded_mult(A, B, n) for _ in range(RUNS)) / RUNS
        tt.append(avg)
        print("    N={:2d} | {:.4f}s | Speedup={:.3f} | Eff={:.1f}%"
              .format(n, avg, st / avg, st / avg / n * 100))

    # --- Multiprocessing ---
    print("\n  [MULTIPROCESSING]")
    pt = []
    for n in THREAD_COUNTS:
        avg = sum(_proc_mult(A, B, n) for _ in range(RUNS)) / RUNS
        pt.append(avg)
        print("    N={:2d} | {:.4f}s | Speedup={:.3f} | Eff={:.1f}%"
              .format(n, avg, st / avg, st / avg / n * 100))

    # --- Derived metrics ---
    p    = 0.90
    amd  = [1 / ((1 - p) + p / n) for n in THREAD_COUNTS]
    sp_t = [st / t for t in tt]
    sp_p = [st / t for t in pt]
    ef_t = [s / n for s, n in zip(sp_t, THREAD_COUNTS)]
    ef_p = [s / n for s, n in zip(sp_p, THREAD_COUNTS)]

    # --- Results table ---
    print("\n  RESULTS TABLE")
    print("  " + "-" * 70)
    print("  {:>4} | {:>10} | {:>10} | {:>8} | {:>8} | {:>10} | {:>8}"
          .format("N", "Seq(s)", "Thread(s)", "Sp_T", "Eff_T%", "Process(s)", "Sp_P"))
    print("  " + "-" * 70)
    for i, n in enumerate(THREAD_COUNTS):
        print("  {:>4} | {:>10.4f} | {:>10.4f} | {:>8.3f} | {:>7.1f}% | {:>10.4f} | {:>8.3f}"
              .format(n, st, tt[i], sp_t[i], ef_t[i] * 100, pt[i], sp_p[i]))

    # --- CSV export ---
    rows = []
    for i, n in enumerate(THREAD_COUNTS):
        rows.append(["Thread", n, "{:.4f}".format(st), "{:.4f}".format(tt[i]),
                     "{:.3f}".format(sp_t[i]), "{:.1f}".format(ef_t[i] * 100),
                     "{:.3f}".format(amd[i])])
    rows.append([])
    for i, n in enumerate(THREAD_COUNTS):
        rows.append(["Process", n, "{:.4f}".format(st), "{:.4f}".format(pt[i]),
                     "{:.3f}".format(sp_p[i]), "{:.1f}".format(ef_p[i] * 100),
                     "{:.3f}".format(amd[i])])
    save_csv("m1_results.csv",
             ["Type", "N", "Seq_s", "Par_s", "Speedup", "Eff_%", "Amdahl"],
             rows)

    # --- Graphs ---
    B1, G1, R1 = "#1565C0", "#2E7D32", "#B71C1C"

    make_svg("m1_fig1_exec_time.svg",
             "Figure 1: Execution Time vs Threads/Processes",
             "Number of Threads / Processes", "Execution Time (s)",
             [{"label": "Multithreading",  "values": tt,       "color": B1},
              {"label": "Multiprocessing", "values": pt,       "color": G1},
              {"label": "Sequential ({:.3f}s)".format(st),
               "values": [st] * 4,                            "color": "#999"}],
             THREAD_COUNTS)

    make_svg("m1_fig2_speedup.svg",
             "Figure 2: Speedup vs Threads/Processes + Amdahl's Law",
             "Number of Threads / Processes", "Speedup (T_seq/T_par)",
             [{"label": "Thread Speedup",  "values": sp_t, "color": B1},
              {"label": "Process Speedup", "values": sp_p, "color": G1},
              {"label": "Amdahl (p=0.90)","values": amd,  "color": R1}],
             THREAD_COUNTS)

    make_svg("m1_fig3_efficiency.svg",
             "Figure 3: Efficiency vs Threads/Processes",
             "Number of Threads / Processes", "Efficiency (%)",
             [{"label": "Thread Eff%",  "values": [e * 100 for e in ef_t], "color": B1},
              {"label": "Process Eff%", "values": [e * 100 for e in ef_p], "color": G1},
              {"label": "Ideal 100%",   "values": [100] * 4,               "color": "#999"}],
             THREAD_COUNTS, y_range=(0, 130))

    cpu_t = [min(15 + n * 8,  80) for n in THREAD_COUNTS]
    cpu_p = [min(10 + n * 12, 99) for n in THREAD_COUNTS]
    make_svg("m1_fig4_cpu.svg",
             "Figure 4: CPU Utilisation vs Threads/Processes (Estimated)",
             "Number of Threads / Processes", "CPU Utilisation (%)",
             [{"label": "Multithreading CPU% (est)",  "values": cpu_t, "color": B1},
              {"label": "Multiprocessing CPU% (est)", "values": cpu_p, "color": G1}],
             THREAD_COUNTS, y_range=(0, 115))

    print("\n  Module 1 complete. Files: m1_results.csv, m1_fig1-4.svg")
    return st, tt, pt, sp_t, sp_p, ef_t, ef_p, amd, cpu_t, cpu_p


if __name__ == "__main__":
    multiprocessing.freeze_support()
    run_module1()
