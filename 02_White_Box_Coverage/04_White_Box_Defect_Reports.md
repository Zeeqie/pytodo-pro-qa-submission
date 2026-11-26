# White-Box Defect Reports (Stage 4B)

This log records the 2 new defects found by the automated white-box unit tests of `pytodo-pro/helpers.py`, run with pytest on 2026-11-06 (4 of 32 tests failed). The other 2 failures (TC-WB-004, TC-WB-011) confirm the existing defects DEF-006 and DEF-001 at unit level and are not logged again. Both new defects have status Open. The application is not modified by the QA team; these reports describe the behaviour of the unchanged app.

The same data is held in the Defects sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx). Test design and results: [02_Control_Flow_Analysis.md](02_Control_Flow_Analysis.md), [03_Coverage_Report_and_Interpretation.md](03_Coverage_Report_and_Interpretation.md).

## Summary

| ID | Title | Feature | Severity | Priority | Linked TCs |
|---|---|---|---|---|---|
| DEF-007 | completed_in_last_n_days excludes a task completed exactly N days ago (spec says inclusive) | F-09 Dashboard (completed_in_last_n_days) | Moderate | Low | TC-WB-028 (related passes: TC-WB-027, TC-WB-029) |
| DEF-008 | completed_in_last_n_days excludes a task completed at exactly 'now' (age 0) | F-09 Dashboard (completed_in_last_n_days) | Moderate | Low | TC-WB-031 (related pass: TC-WB-030) |

Existing defects confirmed at unit level: DEF-006 by TC-WB-004 (`compute_urgency('2026-11-05', today=date(2026, 11, 5))` returned 'Overdue'); DEF-001 by TC-WB-011 (`is_valid_password('Abcdefgh')` returned False).

## DEF-007

- **Defect ID:** DEF-007
- **Title:** completed_in_last_n_days excludes a task completed exactly N days ago (spec says inclusive)
- **Affected Feature:** F-09 Dashboard (completed_in_last_n_days, helpers.py:61-75; feeds the 'Completed (last 7 days)' counter, app.py:303, 473)
- **Environment:** macOS 26.5, Apple M1, Python 3.12.15, pytest 9.2.0, pytest-cov 7.1.0 (coverage 7.17.2); unit-level test of helpers.py (pytodo-pro/helpers.py imported read-only, no Flask app or database); tested 2026-11-06
- **Preconditions:** helpers.py imported read-only from ../pytodo-pro by 02_White_Box_Coverage/tests/conftest.py; fixed clock now = datetime(2026, 11, 5, 12, 0, 0); n = 7 (default)
- **Steps to Reproduce:** 1. Call completed_in_last_n_days('2026-10-29 12:00:00', now=datetime(2026, 11, 5, 12, 0, 0)) (completed exactly 7 d 0 s before now) 2. Compare the return value with the spec. Automated: pytest 02_White_Box_Coverage/tests/test_helpers.py::test_tc_wb_028_completed_exactly_7_days
- **Expected Result:** Returns True: a task completed exactly 7 days ago is counted (spec helpers.py:63-65 'inclusive of exactly N days ago')
- **Actual Result:** Returns False (AssertionError: expected True, actual False). Boundary results in the same run: 6 d 23 h 59 m 59 s ago -> True (TC-WB-027, Pass); 7 d 0 h 0 m 1 s ago -> False (TC-WB-029, Pass), so only the exact N-day point is wrong. Code analysis: helpers.py:75 uses age.days < n (recon lead L3).
- **Severity:** Moderate. Moderate per the workbook README scale (wrong result with a workaround); Low priority because it only affects the exact boundary instant.
- **Priority:** Low
- **Evidence:** [pytest_run_2026-11-06.txt](results/pytest_run_2026-11-06.txt); [junit_2026-11-06.xml](results/junit_2026-11-06.xml) (test_tc_wb_028_completed_exactly_7_days)
- **Status:** Open
- **Linked:** TC-WB-028 (related passes: TC-WB-027, TC-WB-029); REQ-21; R-06
- **Date Found / Detected By:** 2026-11-06, pytest (automated)

## DEF-008

- **Defect ID:** DEF-008
- **Title:** completed_in_last_n_days excludes a task completed at exactly 'now' (age 0)
- **Affected Feature:** F-09 Dashboard (completed_in_last_n_days, helpers.py:61-75; feeds the 'Completed (last 7 days)' counter, app.py:303, 473)
- **Environment:** macOS 26.5, Apple M1, Python 3.12.15, pytest 9.2.0, pytest-cov 7.1.0 (coverage 7.17.2); unit-level test of helpers.py (pytodo-pro/helpers.py imported read-only, no Flask app or database); tested 2026-11-06
- **Preconditions:** helpers.py imported read-only from ../pytodo-pro by 02_White_Box_Coverage/tests/conftest.py; fixed clock now = datetime(2026, 11, 5, 12, 0, 0); n = 7 (default)
- **Steps to Reproduce:** 1. Call completed_in_last_n_days('2026-11-05 12:00:00', now=datetime(2026, 11, 5, 12, 0, 0)) (age 0 s) 2. Compare the return value with the spec under assumption A-1. Automated: pytest 02_White_Box_Coverage/tests/test_helpers.py::test_tc_wb_031_completed_age_zero
- **Expected Result:** Returns True: under assumption A-1 'within the last N days' includes age 0 (spec helpers.py:63-65; A-1 in 02_Control_Flow_Analysis.md, Assumptions)
- **Actual Result:** Returns False (AssertionError: expected True, actual False). This is a defect only under assumption A-1; the spec does not mention age 0 explicitly. A completion 1 s in the future returns False as expected (TC-WB-030, Pass). Code analysis: helpers.py:75 requires age.total_seconds() > 0. The app stores completed_at without microseconds (app.py:278, 441), so age 0 only happens when now falls exactly on the stored second.
- **Severity:** Moderate. Moderate per the workbook README scale (wrong result with a workaround); Low priority because it only affects the exact boundary instant.
- **Priority:** Low
- **Evidence:** [pytest_run_2026-11-06.txt](results/pytest_run_2026-11-06.txt); [junit_2026-11-06.xml](results/junit_2026-11-06.xml) (test_tc_wb_031_completed_age_zero)
- **Status:** Open
- **Linked:** TC-WB-031 (related pass: TC-WB-030); REQ-21; R-06
- **Date Found / Detected By:** 2026-11-06, pytest (automated)
