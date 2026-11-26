"""One command for the Stage 8 automation runs.

  .venv/bin/python 06_Automation_Regression/run_regression.py --mode regression --run reg1
  .venv/bin/python 06_Automation_Regression/run_regression.py --mode full --run full

Before running: start a fresh hash-checked copy of the app in <workspace>/tools_out/stage8_app
exactly as README.md documents (python app.py in the copy folder). The Stage 6 guard refuses to
send any request otherwise.

--mode full        all AT tests in 06_Automation_Regression/tests
--mode regression  AT tests marked `regression` + the referenced Stage 4/6/7 tests listed in
                   regression_manifest.txt (marked `regression` by aut_plugin at collection)
Output: results/junit_<run>.xml, results/pytest_<run>.txt, a line in results/run_times.csv;
evidence logs in evidence/<run>/. SEC_PAYLOADS_APPROVED is removed from the environment, so no
payload-gated Stage 7 test can run.
"""
import argparse
import csv
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

AUT = Path(__file__).resolve().parent
REPO = AUT.parent
WORKSPACE = REPO.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("full", "regression"), required=True)
    ap.add_argument("--run", required=True, help="run label, e.g. full, reg1")
    ap.add_argument("--collect-only", action="store_true")
    args = ap.parse_args()

    env = dict(os.environ)
    env.pop("SEC_PAYLOADS_APPROVED", None)
    env["STAGE6_APP_DIR"] = str(WORKSPACE / "tools_out" / "stage8_app")
    env["AUT_RUN"] = args.run
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    paths = [REPO / "04_Web_API" / "tests", REPO / "05_Security_Performance" / "tests",
             REPO / "05_Security_Performance", AUT, AUT / "tests"]
    env["PYTHONPATH"] = os.pathsep.join(str(p) for p in paths)

    results = AUT / "results"
    results.mkdir(exist_ok=True)
    cmd = [sys.executable, "-B", "-m", "pytest", "-c", str(AUT / "pytest.ini"), "--rootdir", str(REPO),
           "-p", "aut_plugin", "-rA", "--durations=0", str(AUT / "tests")]
    if args.mode == "regression":
        manifest = [ln.strip() for ln in (AUT / "regression_manifest.txt").read_text().splitlines()
                    if ln.strip() and not ln.startswith("#")]
        cmd += [str(REPO / n) for n in manifest] + ["-m", "regression"]
    if args.collect_only:
        cmd += ["--collect-only", "-q"]
    else:
        cmd += [f"--junitxml={results / f'junit_{args.run}.xml'}"]

    start = time.monotonic()
    proc = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True)
    wall = time.monotonic() - start
    out = proc.stdout + proc.stderr
    print(out)
    if not args.collect_only:
        (results / f"pytest_{args.run}.txt").write_text(out)
        new = not (results / "run_times.csv").exists()
        with (results / "run_times.csv").open("a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["run", "mode", "started", "wall_seconds", "pytest_exit"])
            w.writerow([args.run, args.mode, datetime.now().isoformat(timespec="seconds"),
                        f"{wall:.1f}", proc.returncode])
    sys.exit(proc.returncode)


if __name__ == "__main__":
    main()
