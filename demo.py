#!/usr/bin/env python3
import os, time, math, random, queue, threading, multiprocessing as mp
from dataclasses import dataclass
from typing import List, Tuple
import matplotlib.pyplot as plt

t0 = time.perf_counter()
def now(): return time.perf_counter() - t0

@dataclass
class TaskRecord:
    task_id: int
    worker_id: str
    start: float
    end: float
    kind: str      # 'thread' or 'process'
    workload: str  # 'cpu' or 'io'

# ---------- CPU-bound ----------
def is_prime(n: int) -> bool:
    if n < 2: return False
    if n % 2 == 0: return n == 2
    r = int(n**0.5)
    f = 3
    while f <= r:
        if n % f == 0: return False
        f += 2
    return True

def cpu_task(n: int) -> int:
    c = 0
    for i in range(n):
        if is_prime(i): c += 1
    return c

# ---------- IO-bound -----------
def io_task(d: float) -> float:
    time.sleep(d)
    return d

# ---------- Threading (CPU) ----------
def run_threaded_cpu(tasks: List[int], max_workers: int) -> Tuple[List[TaskRecord], float, int]:
    import queue
    qin = queue.Queue()
    for i,n in enumerate(tasks): qin.put((i,n))
    recs: List[TaskRecord] = []
    lock = threading.Lock()
    total = 0
    start_all = now()

    def worker():
        nonlocal total
        wid = threading.current_thread().name
        while True:
            try: task_id, n = qin.get_nowait()
            except queue.Empty: break
            st = now()
            res = cpu_task(n)
            en = now()
            with lock:
                total += res
                recs.append(TaskRecord(task_id, wid, st, en, "thread", "cpu"))
            qin.task_done()

    threads = [threading.Thread(target=worker, name=f"T-{i+1}") for i in range(max_workers)]
    for t in threads: t.start()
    for t in threads: t.join()
    elapsed = now() - start_all
    return recs, elapsed, total

# ---------- Threading (IO) ----------
def run_threaded_io(tasks: List[float], max_workers: int) -> Tuple[List[TaskRecord], float]:
    qin = queue.Queue()
    for i,d in enumerate(tasks): qin.put((i,d))
    recs: List[TaskRecord] = []
    start_all = now()

    def worker():
        wid = threading.current_thread().name
        while True:
            try: task_id, d = qin.get_nowait()
            except queue.Empty: break
            st = now()
            io_task(d)
            en = now()
            recs.append(TaskRecord(task_id, wid, st, en, "thread", "io"))
            qin.task_done()

    threads = [threading.Thread(target=worker, name=f"T-{i+1}") for i in range(max_workers)]
    for t in threads: t.start()
    for t in threads: t.join()
    elapsed = now() - start_all
    return recs, elapsed

# ---------- Multiprocessing helpers ----------
def mp_cpu_worker(n: int):
    pid = os.getpid()
    st = time.perf_counter()
    res = cpu_task(n)
    en = time.perf_counter()
    return (res, str(pid), st, en)

def mp_io_worker(d: float):
    pid = os.getpid()
    st = time.perf_counter()
    io_task(d)
    en = time.perf_counter()
    return (d, str(pid), st, en)

def run_multiprocessing_cpu(tasks: List[int], max_workers: int, t0_ref: float) -> Tuple[List[TaskRecord], float, int]:
    start_all = now()
    with mp.Pool(processes=max_workers) as pool:
        outputs = pool.map(mp_cpu_worker, tasks)
    recs: List[TaskRecord] = []
    total = 0
    for idx,(res,pid,st,en) in enumerate(outputs):
        total += res
        recs.append(TaskRecord(idx, f"P-{pid}", st - t0_ref, en - t0_ref, "process", "cpu"))
    elapsed = now() - start_all
    return recs, elapsed, total

def run_multiprocessing_io(tasks: List[float], max_workers: int, t0_ref: float) -> Tuple[List[TaskRecord], float]:
    start_all = now()
    with mp.Pool(processes=max_workers) as pool:
        outputs = pool.map(mp_io_worker, tasks)
    recs: List[TaskRecord] = []
    for idx,(d,pid,st,en) in enumerate(outputs):
        recs.append(TaskRecord(idx, f"P-{pid}", st - t0_ref, en - t0_ref, "process", "io"))
    elapsed = now() - start_all
    return recs, elapsed

# ---------- Visualization ----------
def plot_gantt(records: List[TaskRecord], title: str, path: str):
    import matplotlib.pyplot as plt
    if not records:
        return
    records = sorted(records, key=lambda r: (r.worker_id, r.start))
    workers = list(dict.fromkeys([r.worker_id for r in records]))
    y_positions = {w: i for i, w in enumerate(workers)}
    fig, ax = plt.subplots(figsize=(10, 0.6 * max(3, len(workers))))
    for r in records:
        y = y_positions[r.worker_id]
        ax.barh(y, r.end - r.start, left=r.start, height=0.6)
        ax.text(r.start, y, f"#{r.task_id}", va='center', ha='right', fontsize=8)
    ax.set_yticks(list(y_positions.values()))
    ax.set_yticklabels(workers)
    ax.set_xlabel("Seconds since start")
    ax.set_title(title)
    fig.tight_layout()
    plt.show()

def main():
    import argparse
    mp.set_start_method("spawn", force=True)  # good cross-platform default
    parser = argparse.ArgumentParser(description="Multithreading vs Multiprocessing Demo")
    parser.add_argument("--threads", type=int, default=max(2, mp.cpu_count() // 2), help="Number of threads")
    parser.add_argument("--processes", type=int, default=max(2, mp.cpu_count() // 2), help="Number of processes")
    parser.add_argument("--tasks", type=int, default=12, help="Number of tasks")
    args = parser.parse_args()

    NUM_TASKS = args.tasks
    NUM_THREADS = args.threads
    NUM_PROCESSES = args.processes

    CPU_NS = [80_000 + (i % 3) * 10_000 for i in range(NUM_TASKS)]
    random.seed(42)
    IO_DS = [0.15 + random.random() * 0.45 for _ in range(NUM_TASKS)]

    # Threaded CPU
    thr_cpu_recs, thr_cpu_elapsed, thr_cpu_total = run_threaded_cpu(CPU_NS, NUM_THREADS)

    # Multiprocessing CPU
    t0_ref = time.perf_counter()
    proc_cpu_recs, proc_cpu_elapsed, proc_cpu_total = run_multiprocessing_cpu(CPU_NS, NUM_PROCESSES, t0_ref)

    # Threaded IO
    thr_io_recs, thr_io_elapsed = run_threaded_io(IO_DS, NUM_THREADS)

    # Multiprocessing IO
    t0_ref = time.perf_counter()
    proc_io_recs, proc_io_elapsed = run_multiprocessing_io(IO_DS, NUM_PROCESSES, t0_ref)

    # Verify CPU totals match
    print(f"CPU totals match: {thr_cpu_total == proc_cpu_total}")
    print(f"Threads (CPU) elapsed: {thr_cpu_elapsed:.2f}s (threads={NUM_THREADS})")
    print(f"Procs   (CPU) elapsed: {proc_cpu_elapsed:.2f}s (processes={NUM_PROCESSES})")
    print(f"Threads (IO)  elapsed: {thr_io_elapsed:.2f}s (threads={NUM_THREADS})")
    print(f"Procs   (IO)  elapsed: {proc_io_elapsed:.2f}s (processes={NUM_PROCESSES})")

    # Charts (display interactively)
    plot_gantt(thr_cpu_recs, f"THREADING on CPU-bound tasks ({NUM_THREADS} threads) – elapsed {thr_cpu_elapsed:.2f}s", None)
    plot_gantt(proc_cpu_recs, f"MULTIPROCESSING on CPU-bound tasks ({NUM_PROCESSES} processes) – elapsed {proc_cpu_elapsed:.2f}s", None)
    plot_gantt(thr_io_recs,  f"THREADING on I/O-bound tasks ({NUM_THREADS} threads) – elapsed {thr_io_elapsed:.2f}s", None)
    plot_gantt(proc_io_recs, f"MULTIPROCESSING on I/O-bound tasks ({NUM_PROCESSES} processes) – elapsed {proc_io_elapsed:.2f}s", None)
    print("Charts displayed interactively.")

if __name__ == "__main__":
    main()
