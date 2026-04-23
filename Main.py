"""
main.py
───────
IE2064 — Parallel Computing Demonstration Application
Menu-driven entry point that imports and runs each module.

Project structure expected in the same directory:
    utils.py
    module1_parallelism.py
    module2_scheduling.py
    module3_bus_communication.py
    module4_cache_coherence.py
    module5_performance_evaluation.py
"""

import multiprocessing

# =============================================================
#  IMPORT EACH MODULE
# =============================================================

from module1_parallelism          import run_module1
from module2_scheduling           import run_module2
from module3_bus_communication    import run_module3
from module4_cache_coherence      import run_module4
from module5_performance_evaluation import run_module5


# =============================================================
#  RUN ALL MODULES
# =============================================================

def run_all_modules():
    print("\n" + "#" * 60)
    print("  RUNNING ALL 5 MODULES")
    print("#" * 60)
    run_module1()
    run_module2()
    run_module3()
    run_module4()
    run_module5()
    print("\n" + "#" * 60)
    print("  ALL MODULES COMPLETE")
    print("  CSV and SVG files saved in current directory.")
    print("  Open .svg files in any browser to view graphs.")
    print("#" * 60)


# =============================================================
#  MENU
# =============================================================

def print_menu():
    print("\n" + "=" * 60)
    print("  IE2064 — PARALLEL COMPUTING DEMONSTRATION APP")
    print("=" * 60)
    print("  1. Module 1 — Parallelism (Sequential/Thread/Process)")
    print("  2. Module 2 — Processor Scheduling (Static/Dynamic)")
    print("  3. Module 3 — Bus & Communication (Contention/Control)")
    print("  4. Module 4 — Cache Coherence (False/True/Aligned)")
    print("  5. Module 5 — Performance Evaluation (All Metrics)")
    print("  6. Run ALL modules")
    print("  0. Exit")
    print("=" * 60)


def main():
    while True:
        print_menu()
        choice = input("  Enter choice (0-6): ").strip()
        if   choice == "1": run_module1()
        elif choice == "2": run_module2()
        elif choice == "3": run_module3()
        elif choice == "4": run_module4()
        elif choice == "5": run_module5()
        elif choice == "6": run_all_modules()
        elif choice == "0":
            print("\n  Exiting. Goodbye!\n")
            break
        else:
            print("  Invalid choice. Please enter 0-6.")


# =============================================================
#  ENTRY POINT
# =============================================================

if __name__ == "__main__":
    # Required for multiprocessing on Windows
    multiprocessing.freeze_support()
    main()
