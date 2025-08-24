
# Multithreading vs Multiprocessing in Python — Hands-on Demo

This package demonstrates how Python's **multithreading** and **multiprocessing** behave on **CPU-bound** vs **I/O-bound** workloads, and visualizes the execution timelines as Gantt charts. You can now set the number of threads, processes, and tasks via command-line arguments, and charts are displayed interactively.

## TL;DR Results from this run

- CPU totals match across methods: **True**
- Threads (CPU-bound) elapsed: **1.24s**
- Processes (CPU-bound) elapsed: **6.55s**
- Threads (I/O-bound) elapsed: **0.65s**
- Processes (I/O-bound) elapsed: **5.05s**

On typical machines:
- **CPU-bound** → Multiprocessing usually wins (bypasses the GIL).
- **I/O-bound** → Multithreading often wins or ties (cheap thread context switches while waiting).

## What's included

- `demo.py` — A single-file script you can run to reproduce the measurements and display interactive charts.
- `requirements.txt` — Minimal dependencies (matplotlib).
- `README.md` — These instructions and a summary.

Charts are now displayed interactively in windows (not saved as PNG files).

## Quick Start

```bash
# 1) Create & activate a virtual environment (optional but recommended)
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt


# 3) Run the demo
python demo.py

# You can set the number of threads, processes, and tasks:
python demo.py --threads 4 --processes 6 --tasks 20

This will print timings and display the four Gantt charts interactively.

## What the demo does

1. **CPU-bound workload**: counts primes up to N for multiple tasks.
2. **I/O-bound workload**: sleeps for short, randomized durations.
3. Runs each workload twice:
  - Using **threads** (via `threading`)
  - Using **processes** (via `multiprocessing.Pool`)
4. Records start/end times per task and worker, then displays Gantt charts interactively to show how tasks were distributed across threads/processes.

## Notes

- The CPU workload size is set to finish quickly but still show differences. Increase `CPU_NS` in `demo.py` to exaggerate the effect.
- The number of threads, processes, and tasks can be set via command-line arguments. Defaults are based on your CPU cores and 12 tasks.
- For CPU-bound work in CPython, the **Global Interpreter Lock (GIL)** often prevents true parallelism in threads. Multiprocessing sidesteps the GIL by using separate processes.
- For I/O-bound work, threads can overlap while waiting and are generally more lightweight than processes.

Enjoy experimenting! 🚀
