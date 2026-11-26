# Change Log – Stage 6 (Web and API)

Rule (01_Scope_and_Approach.md, Section 6): Expected Results are frozen at design. After execution, test CODE may be fixed and each fix is logged here; any change to an Expected Result requires SQA-lead approval and an entry here.

| Date | Item | Change | Type | Approved by |
|---|---|---|---|---|
| 2026-11-09 | Stage 6A design (all TCs) | Design fixes before execution (step 3): A-5 smoke test, A-6 Blocked rule, A-7 observation checks, oracle-gap decisions G1-G12, Expected Result fixes for TC-API-016, 021 (split), 025, 026, 027, 033, 035, 041, TC-WEB-004..011, 015, 021, 023; renumbering below. No test had been executed. | Design (before freeze) | SQA lead (step 3 instructions) |
| 2026-11-09 | TC-API-039, 011, 012; TC-WEB-004..011 (G5 code); OC-006; RTM | Step 4 design fixes before execution: TC-API-039 gets explicit hard assertions (no 5xx, first delete 2xx, other task kept), the DELETE-missing status is recorded only; non-code sources cited for the BVA limits of TC-API-012 (REQ-02, /register hint, TC-BB-002..007) and TC-API-011 (README.md:45-47, REQ-19, TC-BB-043..047), no BVA removed; G5 message detection strips the submitted values (raw and HTML-escaped) before comparing pages (test code; Expected Results unchanged); new OC-006 (server console, L38); copy started exactly as README.md documents; RTM: four 'Planned in later stages …' texts that the generator had overwritten are restored and the Stage 6 text appended. No test executed. | Design (before freeze) | SQA lead (step 4 instructions) |

## Renumbering of 2026-11-09 (design, before execution)

Removed: TC-API-011 (→ OC-002), TC-WEB-022 (→ OC-004). New: TC-WEB-001 (A-5 smoke), TC-API-020 (wrong password, split from the former TC-API-021), TC-API-050 (L11 end-to-end chain). All other IDs not listed are unchanged.

| Old ID | New ID |
|---|---|
| TC-API-012 | TC-API-011 |
| TC-API-013 | TC-API-012 |
| TC-API-014 | TC-API-013 |
| TC-API-015 | TC-API-014 |
| TC-API-016 | TC-API-015 |
| TC-API-017 | TC-API-016 |
| TC-API-018 | TC-API-017 |
| TC-API-019 | TC-API-018 |
| TC-API-020 | TC-API-019 |
| TC-WEB-001 | TC-WEB-002 |
| TC-WEB-002 | TC-WEB-003 |
| TC-WEB-003 | TC-WEB-004 |
| TC-WEB-004 | TC-WEB-005 |
| TC-WEB-005 | TC-WEB-006 |
| TC-WEB-006 | TC-WEB-007 |
| TC-WEB-007 | TC-WEB-008 |
| TC-WEB-008 | TC-WEB-009 |
| TC-WEB-009 | TC-WEB-010 |
| TC-WEB-010 | TC-WEB-011 |
| TC-WEB-011 | TC-WEB-012 |
| TC-WEB-012 | TC-WEB-013 |
| TC-WEB-013 | TC-WEB-014 |
| TC-WEB-014 | TC-WEB-015 |
| TC-WEB-015 | TC-WEB-016 |
| TC-WEB-016 | TC-WEB-017 |
| TC-WEB-017 | TC-WEB-018 |
| TC-WEB-018 | TC-WEB-019 |
| TC-WEB-019 | TC-WEB-020 |
| TC-WEB-020 | TC-WEB-021 |
| TC-WEB-021 | TC-WEB-022 |

## Code fixes after execution

| Date | Test / file | Fix | Reason | Expected Result changed? |
|---|---|---|---|---|
| 2026-11-09 (before run _a) | tests/conftest.py (evidence writer) | Log files get a run letter: EV_<ID>_<date>_a.log for the first run, _b for a re-run; earlier logs are never overwritten | Stage 6B instruction (evidence names EV_TC-<ID>_<date>_a.log; keep both results if a TC is re-run) | No |

## Run record

| Run | Date | Scope | Result | Test bugs found | Re-runs |
|---|---|---|---|---|---|
| _a | 2026-11-09 | Full suite (74 collected) on a fresh, hash-checked copy started as README.md documents | 41 Pass, 29 Fail, 0 Blocked, 0 Error; 4 OCs skipped (recorded) | None: all 29 failures triaged as app results (b) | None |
| Manual | 2026-11-09 | TC-WEB-002, 003, 013, 014, 018 (Chrome 156) and OC-004, OC-006 on a fresh copy (reset after run _a) | 4 Pass, 1 Fail (TC-WEB-002, DEF-001); OC-004 and OC-006 recorded | – | None |

## Citation fixes (wording of the source only)

| Date | Where | Change | Expected behaviour changed? |
|---|---|---|---|
| 2026-11-09 (Stage 6 wrap-up) | Expected Result of TC-WEB-002, TC-WEB-004, TC-WEB-005, TC-API-013, TC-API-014 (TestCases sheet), their docstrings in tests/test_api_functional.py and tests/test_client_server.py, the TC-WEB-002 section of 03_Manual_Runbook.md, the source list in 01_Scope_and_Approach.md | Code citations replaced with non-code sources: `spec helpers.py:44` → /register UI hint '(min 8 characters)', Stage 3 TC-BB-010..012; `spec helpers.py:53` → /register UI hint '(3-20 chars, letters/numbers/underscore)', Stage 3 TC-BB-002..008. REQ-02/REQ-03 citations kept. The stored run output (results/junit_2026-11-09.xml, results/pytest_run_2026-11-09.txt) is the record of run _a and still shows the old wording. | No – same values, same pass/fail rule |

## Workbook layout and formula changes (no data changed)

| Date | Where | Change | Data changed? |
|---|---|---|---|
| 2026-11-09 (Stage 6 close-out) | Defects sheet | Column "Related Defect(s)" moved from the end (R) to directly after Evidence (L), so the Defect Report Template fields keep their order: ID, Title, Affected Feature, Environment, Preconditions, Steps to Reproduce, Expected Result, Actual Result, Severity, Priority, Evidence, Related defect. Status, Linked TC ID(s), Date Found, Detected By, Requirement IDs, Risk IDs move one column right; the Status dropdown moves with it (L → M). | No (cell-by-cell check: every value in the same row under the same header) |
| 2026-11-09 (Stage 6 close-out) | Metrics sheet | Formula fix: "Unresolved (New + Confirmed + Open)" and the Stage 6 defect counts now point to the moved columns (Status Defects!L → M, Date Found Defects!N → O). The Unresolved formula already counted Open; the Stage 6 wrap-up report said it did not (wrong, misread from a truncated printout). Result: 26 unresolved. | No |
| 2026-11-09 (Stage 6 close-out) | Defects DEF-018, DEF-022 (Evidence) | "(redacted copy pending)" removed: EV_OC-004_2026-11-09_a.png is now redacted and in evidence/. | No |
| 2026-11-09 (Stage 6 close-out) | evidence/EV_TC-WEB-014_2026-11-09_a.png | Cookie request-header value covered with a solid black box (the file still showed the full value); nothing else in the image changed. | No |
| 2026-11-09 (PR #6 pre-merge) | OC-006 result (03_Manual_Runbook.md, 05_Observation_Log.md) | Traceback count: the first manual count (33) was wrong; a recount with `grep -c '^Traceback' 04_Web_API/evidence/EV_OC-006_2026-11-09.log` gives 88 (= the 88 responses 500 in the run _a access log). Corrected to 88, approved by the tester (Hazeeq). The count command is now in the OC-006 row. | No (evidence file unchanged; only the recorded count) |
