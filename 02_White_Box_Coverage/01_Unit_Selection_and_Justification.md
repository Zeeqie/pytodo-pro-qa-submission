# Unit Selection and Justification (Stage 4A)

Stage 4 covers the brief's "Project Week 2 – White-Box Testing and Coverage". This file says which units we test with white-box techniques and why. The control-flow analysis is in [02_Control_Flow_Analysis.md](02_Control_Flow_Analysis.md). The test cases (TC-WB-001 to TC-WB-032) are in the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx).

All line numbers refer to the unchanged app file `pytodo-pro/helpers.py` (fingerprint in [source_fingerprint.md](../07_Test_Management/app_baseline/source_fingerprint.md)). Decision counts come from [code_inventory.csv](code_inventory.csv).

## Selected units

| # | Unit | Location | What it does | REQ IDs | Risk IDs | Defects / recon leads | Why chosen |
|---|---|---|---|---|---|---|---|
| U1 | `compute_urgency(due_date_str, today=None)` | helpers.py:12-39 | Turns a task's due date into one urgency label (No due date / Overdue / Due Today / Due Soon / Upcoming). | REQ-19, REQ-20, REQ-11 | R-01, R-07 | DEF-006; lead L1 (no "Due Today" branch) | **Importance:** every task row and two dashboard counters use it (app.py:94, 301-302, 471-472). **Complexity:** highest in the app's pure logic, 4 decisions (code_inventory.csv). **Risk:** R-01 is a High risk (score 9); spec and code differ (helpers.py:19 vs 33-34). Also parses an unvalidated date string (helpers.py:31, R-07). |
| U2 | `is_valid_password(password)` | helpers.py:42-49 | Returns True if the password is long enough. | REQ-03, REQ-01 | R-05 | DEF-001; lead L2 (`> 8` instead of `>= 8`) | **Importance:** gate for every registration (app.py:146, 322). **Complexity:** low (1 decision), but it is an off-by-one boundary. **Risk:** R-05 (score 6, High); spec helpers.py:44 vs code helpers.py:49. |
| U3 | `is_valid_username(username)` | helpers.py:52-58 | Returns True if the username is 3-20 characters and only letters, numbers or underscore. | REQ-02, REQ-01 | none recorded | None found yet (TC-BB-002 to TC-BB-009 passed) | **Importance:** gate for every registration (app.py:144, 320). **Complexity:** has the most conditions per line: a chained comparison (helpers.py:56) and a loop with `or` inside `all()` (helpers.py:58), so decision-level and condition-level counts differ. **Risk:** not covered by black-box tests at condition level; `str.isalnum()` accepts non-ASCII letters and digits, noted for Stage 7 (see TC-WB-022). |
| U4 | `completed_in_last_n_days(completed_at_str, n=7, now=None)` | helpers.py:61-75 | Returns True if a task was completed within the last n days. | REQ-21, REQ-20 | R-06 | Lead L3 (`age.days < n` excludes "exactly N days ago") | **Importance:** drives the dashboard "Completed (last 7 days)" counter (app.py:303, 473). **Complexity:** 2 decisions plus a compound return condition (helpers.py:75). **Risk:** R-06 (score 6, High); spec helpers.py:63-65 vs code helpers.py:75. REQ-21 was planned for white-box testing in Stage 3 because the 7-day boundary cannot be reached through the UI without waiting 7 days. |

All four units take only plain values (strings, dates) and return a value. Two of them (U1, U4) accept an injected `today` / `now`, so every boundary can be tested with fixed dates. The test date used throughout is **today = 2026-11-05** and **now = 2026-11-05 12:00:00**.

Recon leads L1, L2 and L3 are rows L1-L3 of the "Recon lead register" in [recon_report.md](../07_Test_Management/recon/recon_report.md). L1 and L2 were later confirmed in the UI as DEF-006 and DEF-001 ([05_Initial_Defect_Reports.md](../01_Black_Box/05_Initial_Defect_Reports.md)).

## Why these units and not app.py

- The app's own README points testers to this file: "The exact rules are implemented in `helpers.py` — a good place to start if you're designing white-box test cases." (README.md:47-49).
- The module docstring says the functions "can be unit tested (e.g. with pytest) without a running Flask app, a database, or an HTTP client" (helpers.py:4-6).
- `helpers.py` contains exactly these four functions (code_inventory.csv), so the selection covers the whole module.
- The functions in `app.py` are Flask route handlers and database helpers. They need a request context, a session and the SQLite database, so they cannot be tested as isolated units without the web layer. They are covered by the black-box tests (Stage 3) and by the web/API tests planned for Stage 6. They are not unit-tested here.

## Oracle rule

When the spec (README, docstrings, UI messages) and the code disagree, the expected result comes from the spec. Every TC-WB row cites the spec line its expected result comes from. Where the spec does not state a result directly (invalid formats, a future time, age 0, non-ASCII letters, non-string input), the expected result was decided in the Stage 4A audit (2026-11-06) and is written with its basis; the one interpretation is recorded as assumption A-1 in [02_Control_Flow_Analysis.md](02_Control_Flow_Analysis.md#assumptions).
