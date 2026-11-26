# Coverage Report and Interpretation (Stage 4B)

The 32 white-box test cases (TC-WB-001 to TC-WB-032) were run automatically with pytest on 2026-11-06, with statement and branch coverage measured on `pytodo-pro/helpers.py`.

**Result: 28 passed, 4 failed. Coverage of helpers.py: statements 31/31 = 100%, branches 18/18 = 100%.** The 4 failures are spec violations in the app (DEF-006, DEF-001, DEF-007, DEF-008), not test errors.

Design: [01_Unit_Selection_and_Justification.md](01_Unit_Selection_and_Justification.md), [02_Control_Flow_Analysis.md](02_Control_Flow_Analysis.md). Tests: [tests/test_helpers.py](tests/test_helpers.py). Raw output: [results/](results/).

## How it was run

From the repo root `pytodo-pro-qa/` (2026-11-06 19:57:16 +0800):

```bash
COVERAGE_FILE=/tmp/.coverage_pytodo PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest 02_White_Box_Coverage/tests \
  -p no:cacheprovider -v \
  --junitxml=02_White_Box_Coverage/results/junit_2026-11-06.xml \
  --cov=helpers --cov-branch --cov-report=term-missing \
  --cov-report=json:02_White_Box_Coverage/results/coverage.json \
  --cov-report=xml:02_White_Box_Coverage/results/coverage.xml \
  --cov-report=html:/Users/admin/Downloads/STQA_Project/tools_out/coverage_html
```

Exit code 1 (expected, because tests failed). Full console output: [results/pytest_run_2026-11-06.txt](results/pytest_run_2026-11-06.txt).

- **Kept out of the app folder:** `-B` / `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` stop pytest writing `__pycache__` or cache files, and the coverage data file goes to `/tmp`.
- **Kept out of the repo:** the HTML coverage report shows the full app source, so it is written outside the repo (`tools_out/coverage_html/`) and is not committed.
- **Committed reports** (no source code in them): term-missing text, JSON, XML and JUnit.

## Environment

| Item | Value |
|---|---|
| Machine | macOS 26.5, Apple M1 |
| Python | 3.12.15 (project `.venv`) |
| Test tools | pytest 9.2.0, pytest-cov 7.1.0, coverage 7.17.2 (pinned in [requirements-qa.txt](../requirements-qa.txt)) |
| Unit under test | `pytodo-pro/helpers.py`, unchanged (integrity check: 0 modified), imported read-only via [tests/conftest.py](tests/conftest.py) |
| Test clock | today = 2026-11-05, now = 2026-11-05 12:00:00 (injected; TC-WB-001 and 026 use the real clock with inputs whose result does not depend on it) |

## Results

| TC | Unit | Input | Expected (spec) | Actual | Result | Defect |
|---|---|---|---|---|---|---|
| TC-WB-001 | compute_urgency | `''`, today omitted | 'No due date' | 'No due date' | Pass | |
| TC-WB-002 | compute_urgency | None | 'No due date' | 'No due date' | Pass | |
| TC-WB-003 | compute_urgency | 2026-11-04 | 'Overdue' | 'Overdue' | Pass | |
| TC-WB-004 | compute_urgency | 2026-11-05 (today) | 'Due Today' (helpers.py:19) | **'Overdue'** | **Fail** | DEF-006 |
| TC-WB-005 | compute_urgency | 2026-11-06 | 'Due Soon' | 'Due Soon' | Pass | |
| TC-WB-006 | compute_urgency | 2026-11-07 | 'Due Soon' | 'Due Soon' | Pass | |
| TC-WB-007 | compute_urgency | 2026-11-08 | 'Upcoming' | 'Upcoming' | Pass | |
| TC-WB-008 | compute_urgency | '05/11/2026' | raises ValueError | raised ValueError | Pass | |
| TC-WB-009 | is_valid_password | None | False | False | Pass | |
| TC-WB-010 | is_valid_password | 7 chars | False | False | Pass | |
| TC-WB-011 | is_valid_password | 8 chars | True (helpers.py:44) | **False** | **Fail** | DEF-001 |
| TC-WB-012 | is_valid_password | 9 chars | True | True | Pass | |
| TC-WB-013 | is_valid_password | `''` | False | False | Pass | |
| TC-WB-014 | is_valid_username | None | False | False | Pass | |
| TC-WB-015 | is_valid_username | 'ab' | False | False | Pass | |
| TC-WB-016 | is_valid_username | 'abc' | True | True | Pass | |
| TC-WB-017 | is_valid_username | 20 chars | True | True | Pass | |
| TC-WB-018 | is_valid_username | 21 chars | False | False | Pass | |
| TC-WB-019 | is_valid_username | 'qa_bob' | True | True | Pass | |
| TC-WB-020 | is_valid_username | 'qa-bob' | False | False | Pass | |
| TC-WB-021 | is_valid_username | ' qa_bob ' | False | False | Pass | |
| TC-WB-022 | is_valid_username | 'josé_1' | True | True | Pass | |
| TC-WB-023 | completed_in_last_n_days | None | False | False | Pass | |
| TC-WB-024 | completed_in_last_n_days | `''` | False | False | Pass | |
| TC-WB-025 | completed_in_last_n_days | 4 d ago | True | True | Pass | |
| TC-WB-026 | completed_in_last_n_days | 2000-01-01, now omitted | False | False | Pass | |
| TC-WB-027 | completed_in_last_n_days | 6 d 23 h 59 m 59 s ago | True | True | Pass | |
| TC-WB-028 | completed_in_last_n_days | exactly 7 d ago | True (helpers.py:63-65 inclusive) | **False** | **Fail** | DEF-007 |
| TC-WB-029 | completed_in_last_n_days | 7 d 0 h 0 m 1 s ago | False | False | Pass | |
| TC-WB-030 | completed_in_last_n_days | 1 s in the future | False | False | Pass | |
| TC-WB-031 | completed_in_last_n_days | age 0 s | True (assumption A-1) | **False** | **Fail** | DEF-008 |
| TC-WB-032 | completed_in_last_n_days | '2026-10-29' | raises ValueError | raised ValueError | Pass | |

For the failures, the actual value is the one shown by pytest (e.g. `AssertionError: expected 'Due Today', actual 'Overdue'`). For the passes, the assertion `actual == expected` (or `pytest.raises(ValueError)`) held, so the actual value equals the expected value. The same results are in the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx).

## Coverage

coverage.py output for `helpers.py`: 31 statements, 0 missed; 18 branches, 0 partial; missing lines: none; missing branches: none.

Formulas (STQA05):

- **Statement coverage** = executed statements / total statements × 100% = **31 / 31 × 100% = 100%**
- **Branch coverage** = executed branches / total branches × 100% = **18 / 18 × 100% = 100%**

What coverage.py counts:

| | Count | Detail |
|---|---|---|
| Statements | 31 | 26 inside the four functions (= the 26 statement nodes in the CFGs: 11 + 3 + 5 + 7) + 5 module-level lines that run on import (the `import` on line 9 and the four `def` lines 12, 42, 52, 61). Docstrings are not counted. |
| Branches | 18 | 2 outcomes for each of the 9 `if` statements: lines 26, 28, 33, 37 (U1), 47 (U2), 54, 56 (U3), 69, 71 (U4). This is exactly the decision-level CFG (4 + 1 + 2 + 2 = 9 decisions). |

Per unit (from coverage.json): compute_urgency 11/11 statements, 8/8 branches; is_valid_password 3/3, 2/2; is_valid_username 5/5, 4/4; completed_in_last_n_days 7/7, 4/4.

**Path coverage:** all basis paths were executed (U1 P1-P5, U2 P1-P2, U3 C1-C6, U4 P1-P4), which is the path coverage the method asks for (independent paths only).

**Condition level:** coverage.py measures branches between lines, so it cannot see the conditions inside one line. It does not track the chained comparison on line 56, the `or` and loop inside `all()` on line 58, or the `and` on line 75. Those were covered by test design rather than measured: the condition-level basis paths C1-C6 (U3) and P4 (U4) each have a passing or failing test that drives them (see 02_Control_Flow_Analysis.md).

## Interpretation

### What is not covered, and why

Nothing in helpers.py is unexecuted. Some things still do not show up in the coverage numbers:

- **"Due Today" has no code.** The spec has five urgency outcomes (helpers.py:17-21) but the code has only four `return` labels. A missing branch cannot be "uncovered", because there is nothing to execute. Coverage reports 100% while the most visible urgency rule is missing. Only a spec-based expected result (TC-WB-004) finds it.
- **Exception exits.** The `ValueError` from `strptime` (lines 31, 73) is not a branch in coverage.py: the line counts as executed whether or not it raises. These exits were tested on purpose (TC-WB-008, 032) because the tool would not have asked for them.
- **Boundaries inside a branch.** Line 75 is one statement with no `if`. Coverage needs only one execution of it, but the defect is at one exact value (7 d 0 s). TC-WB-027/028/029 around that point were needed to find DEF-007.

### Why 100% coverage does not prove correctness

The suite reached 100% statement and 100% branch coverage and still found 4 spec violations. Coverage shows which code ran, not whether the result was right. In the failed cases the code ran exactly as written, and what it is written to do differs from the spec:

- `due <= today` (helpers.py:33) is fully covered, but `<=` should be `<` plus a "Due Today" branch (DEF-006).
- `len(password) > 8` (helpers.py:49) is covered in both directions, but the 8-character boundary is wrong (DEF-001).
- `age.days < n` and `total_seconds() > 0` (helpers.py:75) are covered, but both edges of the window are exclusive where the spec is inclusive (DEF-007, and DEF-008 under assumption A-1).

A suite that only checked "returns a string" would also reach 100%. The defects were found by the oracle (spec-based expected results) combined with boundary values, not by the coverage figure. Coverage is useful here as an exit check that no statement or branch was left untested. It tells us nothing about wrong conditions or missing code.

### What this coverage cannot see

- **Integration with app.py.** Only helpers.py was measured. How the routes call it is not covered here: `today`/`now` are never injected in the app (app.py:94, 301-303, 471-473), callers strip usernames (app.py:142, 318), and saved due dates are not format-checked (app.py:234, 259, 410, 437). Neither is what a `ValueError` from a stored bad date does to the task list or dashboard. These are tested in Stage 6 (web/API), including lead L11.
- **Data flow across the routes.** Def-use pairs in this stage are within each function. The pairs that cross the database (completed_at written at app.py:278/441 and read at helpers.py:73; due_date written at app.py:234/259/410/437 and read at helpers.py:31) are outside unit coverage.
- **Real clock behaviour.** TC-WB-001 and 026 run node 2 / node 4 with the real clock but with inputs whose result does not depend on it. Time-zone or midnight effects in the running app are not measured.

## Defects linked to failures

| TC | Defect | Summary |
|---|---|---|
| TC-WB-004 | DEF-006 (Stage 3, existing) | Task due today labelled "Overdue". The unit test confirms the root cause is in helpers.py:33-34. |
| TC-WB-011 | DEF-001 (Stage 3, existing) | 8-character password refused. The unit test confirms the root cause is helpers.py:49. |
| TC-WB-028 | DEF-007 (new) | completed_in_last_n_days excludes a task completed exactly N days ago (recon lead L3 confirmed). |
| TC-WB-031 | DEF-008 (new) | completed_in_last_n_days excludes a task completed at exactly 'now' (rests on assumption A-1). |

New defect reports: [04_White_Box_Defect_Reports.md](04_White_Box_Defect_Reports.md).
