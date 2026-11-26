# PyTodo Pro - Independent Software Quality Assurance Evaluation

**Course:** TEB3433/TFB3433 Software Testing and Quality Assurance, Universiti Teknologi PETRONAS (UTP), September 2026 semester. Lecturer: Dr Abdullateef.

## Team Members

| Name | Student ID | Role |
|---|---|---|
| Muhammad Hazeeq Bin Aidinorazri | 22012139 | QA/Test Lead + Automation/Tool Coordinator |
| Mohd Afiq Fahmi bin Mohd Sani | 22003060 | Test Design Coordinator + Defect & Metrics Coordinator |

## Application under test

| Item | Value |
|---|---|
| Name | PyTodo Pro (Flask 3.0.3 task-management web app with JSON REST API, SQLite) |
| Supplied by | Supplied by the lecturer via ULearn as folder `pytodo_pro_student` (11 files); fingerprint in [07_Test_Management/app_baseline/source_fingerprint.md](07_Test_Management/app_baseline/source_fingerprint.md). No licence file was provided. |
| Version identifier | Folder fingerprint SHA-256 `c90370946c94ce8a901913d1ad90c1315165b08dd2face4739e653075ba1a3ab` (11 files, 32,397 bytes) |
| Location | Copied to `../pytodo-pro` (sibling folder). **Not included in this repository.** |
| Licence | No licence file was provided. |

## Independence statement

We evaluate PyTodo Pro; we do not develop, fix or modify it. No file of the application is edited, and its source code is not copied into this repository.

Integrity is checked with a read-only script that compares SHA-256 hashes of every app file against the baseline taken before any setup. Run from the workspace root (the folder containing `pytodo-pro/` and `pytodo-pro-qa/`):

```bash
python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify
```
It must report `MODIFIED: 0` and `DELETED: 0`. Expected NEW files are runtime-generated only (`pytodo_pro.db`, `__pycache__/`). .DS_Store files are macOS Finder metadata and are excluded from the integrity check. Latest result: [integrity_after_setup.txt](07_Test_Management/app_baseline/integrity_after_setup.txt).

## Tools

Tools used so far: macOS 26.5, Git 2.39.5, GitHub CLI 2.102.0, Homebrew 7.0.10, Python 3.12.15 (venv), pip 26.2.2, Flask 3.0.3 (the app's own dependency), curl, `shasum`, Python standard library (`hashlib`, `ast`, `csv`), pytest 9.2.0, pytest-cov 7.1.0, openpyxl 3.1.5, requests 2.34.2 (Stage 6), k6 2.3.0 (Stage 7 performance, installed with Homebrew), selenium 4.52.0 with Chrome 157 and chromedriver 157 (Stage 8 browser tests), matplotlib 3.11.2 (Stage 10A charts), pandoc, python-docx 1.2.0 and pymupdf 2.1 (final report build). Browsers for compatibility testing: Chrome 156.0.8078.80, Safari 26.5, Firefox 159.0.1, Edge 156.0.4314.58 (installed 2026-11-04; see environment record).

## Environment

See [environment_record.md](07_Test_Management/environment/environment_record.md).

## Setup (from a fresh machine with the app package in hand)

Tested on **macOS 26.5 (Apple Silicon)** only. Windows and Linux: **untested**.

**Python 3.12 is required by our environment.** The interpreter used is `/opt/homebrew/bin/python3.12` (Python 3.12.15, Homebrew). Python 3.15.0 was also present on the machine (as the default `python3`) but was **not used**. The app itself does not state a Python version; Flask 3.0.3 requires Python >= 3.8.

```bash
# 1. Tools (only if missing). NOT RUN in Stage 1: git, gh and python3.12 were already installed.
brew install git gh python@3.12

# 2. GitHub login (browser flow) and git credential helper.
#    In Stage 1 `gh auth status` showed we were already logged in, so only `gh auth setup-git` was run.
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git

# 3. Workspace layout (from the workspace root, e.g. STQA_Project/)
#    inputs/pytodo_pro_student/   <- package as supplied by the lecturer
git clone https://github.com/Zeeqie/pytodo-pro-qa-submission.git pytodo-pro-qa   # the scripts expect the folder name pytodo-pro-qa next to pytodo-pro
mkdir pytodo-pro
rsync -a --exclude .DS_Store inputs/pytodo_pro_student/ pytodo-pro/

# 4. Check you have the same version (should print c9037094...a3ab)
(cd pytodo-pro && find . -type f ! -name .DS_Store ! -path './__pycache__/*' ! -name pytodo_pro.db | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256)

# 5. Virtual environment (inside the QA repo, not the app folder) and app dependencies
/opt/homebrew/bin/python3.12 -m venv pytodo-pro-qa/.venv
pytodo-pro-qa/.venv/bin/pip install -r pytodo-pro/requirements.txt
```

## Running the application

Start (as documented by the app's README: `python app.py`, from inside the app folder):
```bash
cd pytodo-pro
../pytodo-pro-qa/.venv/bin/python app.py
```
Open http://127.0.0.1:5000/. The first start creates `pytodo-pro/pytodo_pro.db`. There is no pre-seeded user; register one in the UI.

Stop:
- **Foreground** (started in a terminal as above): press **Ctrl+C** in that terminal.
- **Background** (started with `nohup ... &` or similar): debug mode (`app.run(debug=True)`) runs **2 processes** (reloader parent + child), both listening on port 5000.
  ```bash
  lsof -nP -iTCP:5000 -sTCP:LISTEN          # find the PIDs
  kill -TERM <pids>                          # e.g. kill -TERM 74969 74964
  lsof -nP -iTCP:5000 -sTCP:LISTEN || echo "port 5000 free"   # confirm nothing is listening
  ```
  `kill -INT` (Ctrl+C signal) is ignored by background-started processes; use `-TERM`.

## How to run the automated tests

White-box unit tests of `pytodo-pro/helpers.py` (Stage 4). The app does not need to be running.

```bash
# from the repo root pytodo-pro-qa/ (once): QA tools into the venv, pinned versions
.venv/bin/pip install -r requirements-qa.txt

# run (writes nothing into ../pytodo-pro; coverage data file goes to /tmp)
COVERAGE_FILE=/tmp/.coverage_pytodo PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest 02_White_Box_Coverage/tests \
  -p no:cacheprovider -v \
  --junitxml=02_White_Box_Coverage/results/junit_<YYYY-MM-DD>.xml \
  --cov=helpers --cov-branch --cov-report=term-missing \
  --cov-report=json:02_White_Box_Coverage/results/coverage.json \
  --cov-report=xml:02_White_Box_Coverage/results/coverage.xml \
  --cov-report=html:../tools_out/coverage_html
```

- The tests find the app through `PYTODO_APP_DIR` (default `../pytodo-pro`).
- Results go to `02_White_Box_Coverage/results/` (JUnit XML, coverage JSON/XML; save the console output as `pytest_run_<date>.txt`).
- The HTML coverage report contains the full app source, so it is written **outside the repo** (`../tools_out/coverage_html/`) and must not be committed.
- A non-zero exit code is expected while app defects make tests fail. See [02_White_Box_Coverage/03_Coverage_Report_and_Interpretation.md](02_White_Box_Coverage/03_Coverage_Report_and_Interpretation.md).

### Stage 6 web/API tests (pytest + requests)

These tests send real HTTP requests, so they need a **running disposable copy** of the app with a fresh database. They must never run against the live `../pytodo-pro` app: a guard in `04_Web_API/tests/conftest.py` stops the run before the first request unless port 5000 is served from the verified copy with an empty database. Full procedure (copy, verify, start, run, delete): [04_Web_API/01_Scope_and_Approach.md](04_Web_API/01_Scope_and_Approach.md), Section 8.

```bash
# from pytodo-pro-qa/, with the copy running (see the procedure)
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest 04_Web_API/tests -v \
  -rs --junitxml=04_Web_API/results/junit_<YYYY-MM-DD>.xml 2>&1 | tee 04_Web_API/results/pytest_run_<YYYY-MM-DD>.txt
```

Without a running copy, only the design check is possible: `.venv/bin/python -B -m pytest 04_Web_API/tests --collect-only -q` (74 collected: 70 test cases + 4 observation checks, which always end as skipped). Offline self-tests of the test helpers (no app, no requests): `.venv/bin/python -B -m pytest 04_Web_API/tests_offline -q -p no:cacheprovider`.

### Fresh disposable copy (needed by every run that sends requests: Stages 6, 7 and 8)

Requests never go to the live `../pytodo-pro` app. Each run uses a hash-checked copy with a fresh database in `tools_out/` (outside the repo); a guard stops the run before the first request otherwise. Run from the **workspace root** (the folder that contains `pytodo-pro/` and `pytodo-pro-qa/`); use `stage6_app`, `stage7_app` or `stage8_app` as `COPY`.

```bash
COPY=stage8_app
lsof -nP -iTCP:5000 -sTCP:LISTEN && echo "STOP: port 5000 in use" || echo "port 5000 free"
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify               # live app: MODIFIED 0, DELETED 0
rm -rf tools_out/$COPY && rsync -a --exclude .DS_Store --exclude pytodo_pro.db --exclude __pycache__ pytodo-pro/ tools_out/$COPY/
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify --app tools_out/$COPY   # copy: UNCHANGED 11, NEW 0
(cd tools_out/$COPY && ../../pytodo-pro-qa/.venv/bin/python app.py)   # as the app README documents; leave running in its own terminal
```

A second run needs a new copy: the guard refuses a database that already has users or tasks. Stop the copy with Ctrl+C, delete it, and run the integrity check on the live app again. The console of the copy shows the debugger PIN: do not commit it.

### Stage 7 security tests (pytest + requests)

With the `stage7_app` copy running (previous section), from `pytodo-pro-qa/`:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest 05_Security_Performance/tests -v -rs \
  --junitxml=05_Security_Performance/results/junit_<YYYY-MM-DD>.xml 2>&1 | tee 05_Security_Performance/results/pytest_run_<YYYY-MM-DD>.txt
```

- Recorded result (2026-11-09): 14 automated TC-SEC (6 Pass, 8 Fail) plus 5 observation checks, which always end as skipped. The 2 manual TCs (TC-SEC-006, TC-SEC-014) follow [06_Manual_Runbook.md](05_Security_Performance/06_Manual_Runbook.md).
- Tests that use the approved payload classes (P1, P2, P4–P7 in [04_Security_Test_Data.md](05_Security_Performance/04_Security_Test_Data.md)) skip unless `SEC_PAYLOADS_APPROVED=1` is set in front of the command.
- Design check without a copy: `.venv/bin/python -B -m pytest 05_Security_Performance/tests --collect-only -q` (19 collected).
- Request/response logs go to `05_Security_Performance/evidence/`; raw debug pages stay outside the repo.

### Stage 7 performance tests (k6)

Needs **k6 v2.3.0** (`brew install k6`; `k6 version` must print v2.3.0, otherwise the wrapper refuses to start). Use a fresh `stage7_app` copy, mains power, and keep the Mac awake:

```bash
# from pytodo-pro-qa/, with the stage7_app copy running
caffeinate -dims .venv/bin/python 05_Security_Performance/perf/run_perf.py            # TC-PERF-001..005
caffeinate -dims .venv/bin/python 05_Security_Performance/perf/run_perf.py --stress   # adds TC-PERF-006 (100 users, then recovery)
```

The wrapper runs the guard first and never starts k6 if it fails, seeds 5 users × 200 tasks, runs each scenario and samples server CPU and memory every 5 s. Output: `05_Security_Performance/perf/results/` (JSON summary and CSV per scenario). A scenario that was invalidated is kept and re-run under a new suffix. Results and limits: [09_Performance_Results.md](05_Security_Performance/09_Performance_Results.md).

### Stage 8 regression suite (pytest + requests, Selenium)

Needs Chrome (4 of the 23 automated tests drive a browser; 2 of them are in the regression suite) and, on the first run, network access: Selenium Manager downloads the matching chromedriver. With the `stage8_app` copy running, from `pytodo-pro-qa/`:

```bash
.venv/bin/python 06_Automation_Regression/run_regression.py --mode regression --run reg1   # 39 cases
.venv/bin/python 06_Automation_Regression/run_regression.py --mode full --run full         # all 23 automated tests
```

- Recorded result (2026-11-12): regression = `9 passed, 30 xfailed`, full = `13 passed, 10 xfailed`, exit code 0. Known open defects are strict expected failures: a new failure fails the run, and a defect that starts passing also fails it (then set that defect to Retest in the workbook).
- Output: `06_Automation_Regression/results/` (`junit_<run>.xml`, `pytest_<run>.txt`, `xfail_details_<run>.txt`, a line in `run_times.csv`) and `06_Automation_Regression/evidence/<run>/`. Use a new run label and a new app copy for each run.
- Design check without a copy: add `--collect-only` to the command.
- Full procedure and results: [02_Automation_Report.md](06_Automation_Regression/02_Automation_Report.md). An example CI workflow (manual trigger, not yet run): [.github/workflows/regression.yml](.github/workflows/regression.yml).

### Report and checks (no app needed)

```bash
.venv/bin/python -B 08_Final_QA_Report/tools/build_metrics.py      # rebuilds 02_Metrics.md and the charts from the workbook
.venv/bin/python -B 08_Final_QA_Report/tools/check_figures.py      # recounts every reported figure from the workbook
.venv/bin/python -B 08_Final_QA_Report/tools/check_submission.py   # the brief's final submission checklist
.venv/bin/python -B 07_Test_Management/tools/gen_defect_log.py     # regenerates 07_Test_Management/04_Defect_Log.md
```

## Repository structure

| Folder | Contents |
|---|---|
| `01_Black_Box/` | Feature inventory, scope/risk matrix, EP/BVA/decision-table/state-transition designs, test data, manual execution evidence |
| `02_White_Box_Coverage/` | Unit selection, control-flow graphs, white-box test cases, unit tests, coverage report; code inventory tool |
| `03_Special_Testing/` | Scope/approach, GUI checklist, compatibility/configuration matrix, usability observations (UO/IMP, hallway test), accessibility review (WCAG 2.2 AA), manual runbook, evidence |
| `04_Web_API/` | Web scenarios, endpoint inventory, API test suite, request data, expected vs actual, logs |
| `05_Security_Performance/` | STRIDE table, security tests/findings, performance plan, scripts, results, limitations |
| `06_Automation_Regression/` | Automation candidates, UI automation scripts, manual-to-automated mapping, regression suite, logs |
| `07_Test_Management/` | Test plan, strategy, master workbook, execution status, revision log, app baseline, environment, recon, reference |
| `08_Final_QA_Report/` | Final integrated QA report, charts, residual risk, ISO 25010 / CI-CD / Agile-DevOps section |
| `09_Presentation/` | Final presentation (PDF), demo script |
| `.github/workflows/` | Example CI workflow for the regression suite (manual trigger, not yet run) |

## ID conventions

| Item | Format | Example |
|---|---|---|
| Feature | `F-##` | F-01 |
| Risk | `R-##` | R-03 |
| Test case | `TC-<TYPE>-###`, TYPE = BB, WB, GUI, USA, ACC, CMP, WEB, API, SEC, PERF | TC-BB-001, TC-API-012 |
| Automated test | `AT-###` | AT-004 |
| Defect | `DEF-###` | DEF-007 |
| Evidence file | `EV_<TC-ID>_<YYYY-MM-DD>.<ext>` | EV_TC-BB-001_2026-11-10.png |
| Usability observation | `UO-###` (not a test case; Stage 5). TC-USA is not used in Stage 5; usability is recorded as UO-### (R7) | UO-001 |
| Observation check | `OC-###` (not a test case; Stage 6, assumption A-7): records behaviour that has no sourced pass/fail rule | OC-001 |
| Improvement recommendation | `IMP-###` (not a defect; Stage 5) | IMP-001 |
| Assumption | `A-#` | A-2 |

When a test needs several screenshots, a letter suffix is added (EV_TC-BB-###_YYYY-MM-DD_a.png, _b.png ...).

**Exception for Stage 5 (R11, shared evidence):** one screenshot per screen per manual session may serve several passing test cases. It is named `EV_S<session>_<screen>_<YYYY-MM-DD>.png` (e.g. EV_S1_tasks_2026-11-08.png), and each test case lists the shared shots it uses. Every failed test and every tool result still gets its own `EV_<TC-ID>_<YYYY-MM-DD>_a.png` (b, c, ...).

**Tool exports (Stage 5):** full Lighthouse/axe/WAVE exports are written to `../tools_out/stage5/` (outside the repo) and are never committed; the repo keeps screenshots and score/issue-count summaries only.

## Status

All eleven stages are complete. Brief weeks map to stages: W1 to Stage 3, W2 to 4, W3 to 5, W4 to 6, W5 to 7, W6 to 8, W7 to 9, W8 to 10, W9 to 11 (Stages 1–2 are setup and analysis). Each stage is delivered by its own pull request.

| Stage | Content | Result |
|---|---|---|
| 1 | Setup, integrity baseline, reconnaissance | App unchanged (11 files, fingerprint recorded) |
| 2 | Requirements, features, risks, master workbook | 25 requirements, 11 features, 14 risks |
| 3 | Black-box design and manual execution | 52 test cases: 41 Pass, 11 Fail; DEF-001..006 |
| 4 | White-box tests and coverage (helpers.py) | 32 tests: 28 Pass, 4 Fail; statement and branch coverage 100 %; DEF-007, 008 |
| 5 | GUI, compatibility, usability, accessibility | 26 test cases: 19 Pass, 7 Fail; DEF-009..016 (DEF-013 Rejected); 19 observations, 8 improvements |
| 6 | Web and API tests | 75 test cases: 45 Pass, 30 Fail; DEF-017..027 |
| 7 | Security (STRIDE) and performance (k6) | 22 test cases: 13 Pass, 9 Fail; DEF-028..031 |
| 8 | Automation and regression | 23 automated tests; regression suite 39 cases, 3 identical runs: 9 Pass, 30 expected failures |
| 9 | Test plan, strategy, execution status, defect lifecycle, Final Severity, RTM Overall Result, consolidated defect log | [07_Test_Management/](07_Test_Management/) |
| 10 | Final QA evaluation, metrics and charts, residual risk, recommendations | [08_Final_QA_Report/](08_Final_QA_Report/) |
| 11 | ISO/IEC 25010 and CI/CD integration, final presentation, demo script | [08_Final_QA_Report/05_Standards_Integration.md](08_Final_QA_Report/05_Standards_Integration.md), [09_Presentation/](09_Presentation/) |

**Project totals:** 207 test cases executed (146 Pass, 61 Fail, 0 Blocked, 0 Not Run); 31 defects (30 Open, 1 Rejected); Open defects by Final Severity: 2 Critical, 7 Major, 16 Moderate, 5 Minor; 11 of 14 risks High after testing. The app is not fit for release with multi-user data until the Critical and Major defects are fixed and retested.

Recon observations in 07_Test_Management/recon/ are unverified leads, not confirmed defects. Defects are only logged after test execution.
