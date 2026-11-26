# Live Demo Script (about 5 minutes)

| Item | Value |
|---|---|
| Document | 02_Demo_Script.md – Stage 11A (brief Week 9: "Prepare the final presentation and live demonstration"), 2026-11-12 |
| Goal | Show three things on the real artefacts: (1) the regression suite runs and separates known defects from regressions, (2) a Critical defect reproduced, (3) traceability from requirement to test to defect, and the metrics behind the report |
| Status | **Prepared, not rehearsed.** All commands come from the repository's documented procedures; the read-only ones were checked, the live ones were not run in this stage. Rehearse once before presenting and record the timing in the rehearsal log |
| Needs | macOS, the workspace layout (`pytodo-pro/` and `pytodo-pro-qa/` side by side), the venv from README "Setup", Chrome (two regression tests drive a browser), `curl` and `jq` |
| Slides | [Final_Presentation.pdf](Final_Presentation.pdf); slide 9 is the live-proof (demo) slide. The presentation budgets 15 minutes: about 10 for the other slides and these 5 |

## 0. Before the demo (not part of the 5 minutes; about 3 minutes)

Run from the **workspace root** (the folder that contains `pytodo-pro/` and `pytodo-pro-qa/`).

```bash
# 1. Port 5000 must be free (the live app must not be running)
lsof -nP -iTCP:5000 -sTCP:LISTEN && echo "STOP: port 5000 in use" || echo "port 5000 free"
# 2. The original app is unchanged: expect UNCHANGED 11, MODIFIED 0, DELETED 0
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify
# 3. Fresh disposable copy (no database, no bytecode) and check it: expect UNCHANGED 11, NEW 0
rm -rf tools_out/stage8_app && rsync -a --exclude .DS_Store --exclude pytodo_pro.db --exclude __pycache__ pytodo-pro/ tools_out/stage8_app/
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify --app tools_out/stage8_app
```

**Terminal 1 (leave it open, keep it off the projector: the debugger PIN is printed there):**

```bash
cd tools_out/stage8_app && ../../pytodo-pro-qa/.venv/bin/python app.py
```

**Terminal 2 (the one the audience sees):**

```bash
cd pytodo-pro-qa
BASE=http://127.0.0.1:5000
```

Do not open the app in a browser before the regression run: the run guard refuses a database that already holds users or tasks.

## 1. Run the regression suite (0:00 – 1:50)

| Time | Say | Do |
|---|---|---|
| 0:00 | "This is the app as supplied, started from a hash-checked copy. We never change it." | Show the integrity output from step 2 |
| 0:30 | "One command runs the 39-case regression suite: 18 automated tests, 21 earlier tests, 2 of them drive a real browser." | Run the command below |
| 0:45 | While it runs (about 20 s; the runner prints nothing until it finishes): "Known open defects are strict expected failures. A new failure fails the run. A fixed defect also fails it, so someone must update its status." | – |
| 1:10 | "9 pass, 30 are known defects failing as documented, and none failed, passed unexpectedly or errored." | Point at the last line |

```bash
.venv/bin/python 06_Automation_Regression/run_regression.py --mode regression --run demo > /dev/null
echo "exit code of the suite: $?"
tail -n 1 06_Automation_Regression/results/pytest_demo.txt
```

**Expected:** `9 passed, 5 deselected, 30 xfailed in about 17–21s` and exit code `0` (recorded: reg1–3 in [06_Automation_Regression/results/](../06_Automation_Regression/results/)).

## 2. Known defects in the output (1:50 – 2:30)

```bash
grep -c "^XFAIL" 06_Automation_Regression/results/pytest_demo.txt            # expect 30
grep "DEF-028" 06_Automation_Regression/results/pytest_demo.txt | cut -c1-170
grep -A3 "tc_sec_017" 06_Automation_Regression/results/xfail_details_demo.txt | cut -c1-230
```

Say: "The suite recorded why each one fails. For DEF-028 it says: B deletes A's task, expected status 403 or 404, actual 200."

## 3. A Critical defect reproduced by hand (2:30 – 4:00)

DEF-028: any logged-in user can delete another user's task through the API (TC-SEC-017, requirement REQ-08, risk R-02). The steps are the same as in the recorded evidence `EV_TC-SEC-017_2026-11-09_a.log`.

```bash
S=$(mktemp -d)                                    # scratch folder for the cookie files (outside the repo)
UA=demo_a_$RANDOM; UB=demo_b_$RANDOM; J='Content-Type: application/json'
for U in $UA $UB; do
  curl -s -o /dev/null -X POST $BASE/api/register -H "$J" -d "{\"username\":\"$U\",\"password\":\"Passw0rd123\"}"
  curl -s -o /dev/null -c $S/$U.jar -X POST $BASE/api/login -H "$J" -d "{\"username\":\"$U\",\"password\":\"Passw0rd123\"}"
done
ID=$(curl -s -b $S/$UA.jar -X POST $BASE/api/tasks -H "$J" -d '{"title":"A private task"}' | jq .id)
echo "user A created task $ID"
curl -s -o /dev/null -w "user B deletes A's task:  HTTP %{http_code}   (expected 403 or 404)\n" -b $S/$UB.jar -X DELETE $BASE/api/tasks/$ID
curl -s -o /dev/null -w "user A reads own task:    HTTP %{http_code}   (expected 200)\n"         -b $S/$UA.jar $BASE/api/tasks/$ID
```

**Expected output:** `HTTP 200` for B's delete and `HTTP 404` when A reads the task: B deleted A's task. This matches the recorded evidence (#6 `200 OK`, #7 `404 NOT FOUND`).

Say: "Critical because it breaks the rule that a user can only change their own tasks. A second Critical defect, DEF-022, lets a search payload read other users' tasks. Both are Open."

Clean up the scratch files: `rm -rf "$S"`.

## 4. Traceability and metrics (4:00 – 4:50)

```bash
.venv/bin/python -B 08_Final_QA_Report/tools/show_rtm.py REQ-08
.venv/bin/python -B 08_Final_QA_Report/tools/check_figures.py | tail -n 1
open 08_Final_QA_Report/charts/c2_defects_by_severity.png
```

**Expected:**
- **`show_rtm.py`:** REQ-08 has 6 test cases (4 Pass, 2 Fail) with Overall Result `Fail`, the failing TCs `TC-SEC-004` and `TC-SEC-017`, and DEF-022 and DEF-028 both `Critical/High Open`.
- **`check_figures.py`:** `<N> checks, <N> OK, 0 mismatches` (N is the number of checks, about 250; every figure in the report was recounted from the workbook).
- **Chart:** 2 Critical, 7 Major, 16 Moderate, 5 Minor Open defects (Final Severity).

Say: "Requirement, test, defect, in one line. And every number in the report is recounted from the workbook by a script."

## 5. Close (4:50 – 5:00)

Say: "30 open defects, 11 of 14 risks high after testing: not fit for multi-user data until the Critical and Major defects are fixed. The same suite will confirm fixes."

## 6. Clean up after the demo

```bash
# stop the app in Terminal 1 with Ctrl+C, then from the workspace root:
rm -rf tools_out/stage8_app
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify   # UNCHANGED 11, MODIFIED 0, DELETED 0
cd pytodo-pro-qa
rm -rf 06_Automation_Regression/evidence/demo 06_Automation_Regression/results/*_demo.*
git checkout -- 06_Automation_Regression/results/run_times.csv
git status --short                                  # must be empty
```

## 7. Fallback: recorded output if the live run fails

Use this if the app does not start, port 5000 is busy, the guard stops the run (message `Stage 6 guard: … No request was sent.`, exit code 3), or Chrome fails. Every command below only reads files already in the repository, so it needs no app. Say so openly: "The live run failed; this is the recorded output from 2026-11-12."

| Part | Instead of | Show this recorded evidence |
|---|---|---|
| 1 and 2 | Regression run | `tail -n 1 06_Automation_Regression/results/pytest_reg3.txt` → `9 passed, 5 deselected, 30 xfailed in 17.46s` · `grep -c "^XFAIL" 06_Automation_Regression/results/pytest_reg3.txt` → `30` · `grep -A3 tc_sec_017 06_Automation_Regression/results/xfail_details_reg3.txt \| cut -c1-230` |
| 3 | Critical defect by hand | `grep -E "^--- #\|^< status" 05_Security_Performance/evidence/EV_TC-SEC-017_2026-11-09_a.log` → seven steps ending `DELETE … 200 OK` then `GET … 404 NOT FOUND` |
| 3 (visual) | – | `open 06_Automation_Regression/evidence/reg3/EV_AT-004_2026-11-12_fail.png` (DEF-005: the HTML title shown as bold text) |
| 4 | RTM and metrics | These need no app; if Python fails, open `08_Final_QA_Report/02_Metrics.md` and `07_Test_Management/04_Defect_Log.md` and show REQ-08 in the RTM sheet of the workbook |

| Likely failure | Cause | Quick fix (or go to the fallback) |
|---|---|---|
| `port 5000 in use` | Another app instance or an old copy is running | `lsof -nP -iTCP:5000 -sTCP:LISTEN`, then `kill -TERM <pids>`; start again from step 3 of section 0 |
| Guard: `database is not fresh` | The copy was used before the run | New copy (section 0 step 3), restart Terminal 1 |
| Guard: `runs from … not from the copy` | The app was started from the wrong folder | Stop it; start from `tools_out/stage8_app` |
| `selenium` / Chrome error | Chrome missing or driver download blocked (needs network the first time) | Go to the fallback; the 2 browser tests are the only ones that need Chrome |
