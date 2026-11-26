"""Run the Stage 7 performance scenarios safely.

Order (refuses to continue at the first failure):
  1. k6 is the pinned version (K6_VERSION).
  2. Stage 6 guard via pytest (perf/test_guard.py): base URL local, port owned by the disposable copy,
     copy matches the baseline, database fresh. k6 is NEVER started unless the guard passes.
  3. Seed 5 users x 200 tasks (seed_data.py).
  4. Each selected scenario: k6 run with JSON summary + CSV into perf/results/, while server CPU/RSS
     is sampled every 5 s into perf/results/<TC>_<date>_server.csv.

Usage (from the repo root, after starting a fresh copy as README.md documents):
  .venv/bin/python 05_Security_Performance/perf/run_perf.py [--stress] [TC-PERF-00N ...]
Not executed in Stage 7B (design only).
"""
import argparse
import os
import subprocess
import sys
import threading
import time
from datetime import date
from pathlib import Path

PERF = Path(__file__).resolve().parent
REPO = PERF.parents[1]
RESULTS = PERF / "results"
K6_VERSION = "v2.3.0"
SCENARIOS = {
    "TC-PERF-001": "perf_001_baseline.js",
    "TC-PERF-002": "perf_002_task_list.js",
    "TC-PERF-003": "perf_003_dashboard.js",
    "TC-PERF-004": "perf_004_api_tasks.js",
    "TC-PERF-005": "perf_005_login.js",
}
STRESS = {"TC-PERF-006": "perf_006_stress.js"}


def stop(msg):
    sys.exit(f"run_perf: {msg} - k6 not started.")


def check_k6():
    out = subprocess.run(["k6", "version"], capture_output=True, text=True).stdout
    if K6_VERSION not in out:
        stop(f"k6 version is not {K6_VERSION}: {out.strip()!r}")


def run_guard():
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", str(PERF / "test_guard.py"), "-q",
                        "-p", "no:cacheprovider", "--rootdir", str(PERF)], cwd=REPO)
    if r.returncode != 0:
        stop(f"Stage 6 guard did not pass (pytest exit {r.returncode})")


def server_pids():
    out = subprocess.run(["lsof", "-nP", "-iTCP:5000", "-sTCP:LISTEN", "-t"], capture_output=True, text=True).stdout
    return sorted(set(out.split()))


def sample(stem, done):
    path = RESULTS / f"{stem}_server.csv"
    with path.open("w") as f:
        f.write("epoch_s,pid,cpu_percent,rss_kb\n")
        while not done.is_set():
            for pid in server_pids():
                ps = subprocess.run(["ps", "-o", "%cpu=,rss=", "-p", pid], capture_output=True, text=True).stdout.split()
                if len(ps) == 2:
                    f.write(f"{time.time():.0f},{pid},{ps[0]},{ps[1]}\n")
            f.flush()
            done.wait(5)


def run_k6(tc, script, today):
    stem = f"{tc}_{today}"
    if any(RESULTS.glob(f"{stem}*")):
        stop(f"results for {stem} already exist (never overwritten)")
    done = threading.Event()
    sampler = threading.Thread(target=sample, args=(stem, done), daemon=True)
    sampler.start()
    env = dict(os.environ, RESULTS_DIR=str(RESULTS), RUN_DATE=today)
    r = subprocess.run(["k6", "run", "--quiet", "--out", f"csv={RESULTS / (stem + '.csv')}", str(PERF / script)],
                       env=env, cwd=PERF)
    done.set()
    sampler.join()
    print(f"run_perf: {tc} finished, k6 exit {r.returncode} (99 = a stop criterion aborted the run)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tcs", nargs="*", help="TC-PERF IDs (default: 001-005)")
    ap.add_argument("--stress", action="store_true", help="also run the optional TC-PERF-006")
    args = ap.parse_args()
    chosen = {**SCENARIOS, **(STRESS if args.stress else {})}
    if args.tcs:
        chosen = {k: v for k, v in {**SCENARIOS, **STRESS}.items() if k in args.tcs}
    check_k6()
    run_guard()
    subprocess.run([sys.executable, "-B", str(PERF / "seed_data.py")], check=True)
    RESULTS.mkdir(exist_ok=True)
    today = date.today().isoformat()
    for tc, script in chosen.items():
        run_k6(tc, script, today)


if __name__ == "__main__":
    main()
