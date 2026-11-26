# Test Execution and Regression Status

| Item | Value |
|---|---|
| Document | 03_Execution_Status.md – **DRAFT 0.2** (Stage 9A draft; Stage 9B decisions applied, 2026-11-12) |
| Brief basis | Week 7: "Summarise execution and regression status"; deliverable "Test execution/regression status" (brief p.4–5) |
| Data source | [PyTodo_QA_Master.xlsx](PyTodo_QA_Master.xlsx) after Stage 9B (TestCases, Defects, RTM, Automation sheets). The counts were re-computed from the sheets with openpyxl, and the Metrics and RTM formulas were evaluated by script because the file has no cached values. Both agree, including the Stage 6 defect block, which was fixed in Stage 9B (audit CNT-3). |
| App version | Fingerprint `c9037094…a3ab`; integrity after Stage 8: UNCHANGED 11, MODIFIED 0, DELETED 0, NEW 2 |

## 1. Test cases per stage

| Stage | Brief week | Prefix | Planned | Executed | Pass | Fail | Blocked | Not Run | Pass rate | Executed on |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | W1 | TC-BB | 52 | 52 | 41 | 11 | 0 | 0 | 78.8 % | 2026-11-05 |
| 4 | W2 | TC-WB | 32 | 32 | 28 | 4 | 0 | 0 | 87.5 % | 2026-11-06 |
| 5 | W3 | TC-GUI | 11 | 11 | 9 | 2 | 0 | 0 | 81.8 % | 2026-11-07/08 |
| 5 | W3 | TC-ACC | 9 | 9 | 5 | 4 | 0 | 0 | 55.6 % | 2026-11-07/08 |
| 5 | W3 | TC-CMP | 6 | 6 | 5 | 1 | 0 | 0 | 83.3 % | 2026-11-08 |
| 6 | W4 | TC-WEB | 25 | 25 | 16 | 9 | 0 | 0 | 64.0 % | 2026-11-09 |
| 6 | W4 | TC-API | 50 | 50 | 29 | 21 | 0 | 0 | 58.0 % | 2026-11-09 |
| 7 | W5 | TC-SEC | 16 | 16 | 7 | 9 | 0 | 0 | 43.8 % | 2026-11-09 ¹ |
| 7 | W5 | TC-PERF | 6 | 6 | 6 | 0 | 0 | 0 | 100 % | 2026-11-11 |
| **Total** | | | **207** | **207** | **146** | **61** | **0** | **0** | **70.5 %** | |

Per stage: Stage 3 52/41/11 (78.8 %), Stage 4 32/28/4 (87.5 %), Stage 5 26/19/7 (73.1 %), Stage 6 75/45/30 (60.0 %), Stage 7 22/13/9 (59.1 %). Execution rate 207/207 = 100 %. Executed = Pass + Fail; Blocked would not count as executed.

¹ TC-SEC-006 and TC-SEC-014 (manual) were corrected in Stage 9B from Executed On 2026-11-11 (the recording date) to 2026-11-09, the session date in their evidence and the observation log (audit TC-9, Q8).

How to read the pass rates: a Fail means the application broke a documented rule. It is not a test error, and every one of the 61 failures has its own defect (no test bugs remained after triage in Stages 6–8). The lower pass rates in Stages 6–7 come from deliberate negative and security testing of the API (wrong types, invalid dates, injection, access control). Stage 7 performance passed 6/6, but there is no documented performance target (NFR-04), so "Pass" means no errors and stable response times under the stated load, not that a target was met.

Not counted as test cases (A-7, R7): observation checks OC-001..018 (OC-016 not run, optional), usability observations UO-001..019, improvement suggestions IMP-001..008, hallway test P1.

## 2. Coverage

| Measure | Value | Source |
|---|---|---|
| Requirements with ≥ 1 executed TC | 25 / 25 (REQ-01..21, NFR-01..04) | RTM (audit RTM-1) |
| Requirements with ≥ 1 failing TC | 23 / 25 (only REQ-16 and NFR-04 have no failure) | RTM column H "Overall Result" (formula, Stage 9B) |
| Test cases with a Risk ID | 147 / 207; 60 marked `N/A` (no risk row applies, Stage 9B Q6) | TestCases column N |
| Risks with ≥ 1 TC / confirmed by a defect | 14 / 14 · 13 / 14 (not R-13) | Risks, TestCases, Defects |
| Statement / branch coverage of the selected units (`helpers.py`, 4 units) | 31/31 = 100 % · 18/18 = 100 % | [02_White_Box_Coverage/03](../02_White_Box_Coverage/03_Coverage_Report_and_Interpretation.md) |
| Manual TCs mapped for automation (85) | 19 automated · 28 covered by existing tests · 12 deferred · 26 keep manual | [02_Automation_Report.md](../06_Automation_Regression/02_Automation_Report.md) |

## 3. Regression status (Stage 8)

All runs on 2026-11-12, each on a fresh hash-checked copy with a fresh database. Chrome 157.0.8103.51 headless, selenium 4.52.0, pytest 9.2.0.

| Run | Cases | Pass | XFAIL (known Open defect) | XPASS | Fail | Error | Wall time |
|---|---|---|---|---|---|---|---|
| Full (all AT) | 23 AT | 13 | 10 | 0 | 0 | 0 | 27.4 s |
| Regression 1 | 39 | 9 | 30 | 0 | 0 | 0 | 16.8 s |
| Regression 2 | 39 | 9 | 30 | 0 | 0 | 0 | 21.0 s |
| **Regression 3 (latest)** | **39** | **9** | **30** | **0** | **0** | **0** | **17.8 s** |

**Latest regression (reg3) summary.** 39 cases = 18 AT + 21 referenced Stage 4/6/7 tests. Console: "9 passed, 5 deselected, 30 xfailed in 17.46s" ([pytest_reg3.txt](../06_Automation_Regression/results/pytest_reg3.txt)); 17.8 s is the wall time including start-up. Every one of the 30 xfails failed for its own known defect, with the assertion text recorded in `xfail_details_reg3.txt`, and that text was identical across reg1–3.

- **No new regression:** 0 Fail, 0 Error.
- **No defect fixed:** 0 XPASS. No fixed version of the app has been supplied, so none was expected.
- **No flakiness:** the same outcome and assertion text for all 39 cases in all three runs.

Of the 30 Open defects, 25 are checked automatically in every regression run. Five can only be checked manually: DEF-004 (layout), DEF-009 (visible label), DEF-012 (contrast), DEF-015 (reflow at 320 px) and DEF-031 (static review).

## 4. Defects

### 4.1 Status

| Status | Count | Defects |
|---|---|---|
| Open | 30 | DEF-001..012, DEF-014..031 |
| Rejected | 1 | DEF-013 (SC 2.5.8 outside the selected WCAG set; kept as observation and lead L27) |
| New / Confirmed / Retest / Closed / Duplicate / Deferred | 0 | – |
| **Total** | **31** | |

The Metrics sheet now lists every lifecycle status, and its status total (31) equals the defect total (Stage 9B, audit Q2). "Unresolved" = New + Confirmed + Open + Retest = 30.

### 4.2 Open defects by severity and priority

**As recorded** (Severity / Priority columns, never overwritten):

| Severity \ Priority | High | Medium | Low | Total |
|---|---|---|---|---|
| Critical | 1 (DEF-028) | – | – | **1** |
| Major | 7 (DEF-002, 005, 006, 017, 018, 029, 031) | – | – | **7** |
| Moderate | 1 (DEF-022) | 13 | 3 (DEF-004, 007, 008) | **17** |
| Minor | – | – | 5 (DEF-024, 025, 026, 027, 030) | **5** |
| **Total** | **9** | **13** | **8** | **30** |

**Final** (Final Severity / Final Priority columns, Stage 9B, audit P2-A / Q3). This is the view used for reporting:

| Final Severity \ Priority | High | Medium | Low | Total |
|---|---|---|---|---|
| Critical | 2 (DEF-022, DEF-028) | – | – | **2** |
| Major | 7 (DEF-002, 005, 006, 017, 018, 029, 031) | – | – | **7** |
| Moderate | – | 13 | 3 (DEF-004, 007, 008) | **16** |
| Minor | – | – | 5 (DEF-024, 025, 026, 027, 030) | **5** |
| **Total** | **9** | **13** | **8** | **30** |

Only DEF-022 changes: Moderate → Critical, from its Stage 7 rating (SQL injection across users, TC-SEC-004). DEF-005, DEF-017 and DEF-018 keep Major/High; their Stage 7 ratings ("High", "Availability / DoS of own data") were put on the scale as Major. The basis for each defect is in Defects column U and in [04_Defect_Log.md](04_Defect_Log.md).

### 4.3 Defects by stage found

| Stage (brief week) | Found | Critical | Major | Moderate | Minor | Rejected | Defect IDs |
|---|---|---|---|---|---|---|---|
| 3 (W1 black-box) | 6 | – | 3 | 3 | – | – | DEF-001..006 |
| 4 (W2 white-box) | 2 | – | – | 2 | – | – | DEF-007, 008 |
| 5 (W3 GUI/ACC/CMP) | 8 | – | – | 7 | – | 1 | DEF-009..016 (013 Rejected) |
| 6 (W4 web/API) | 11 | – | 2 | 5 | 4 | – | DEF-017..027 |
| 7 (W5 security/perf) | 4 | 1 | 2 | – | 1 | – | DEF-028..031 |
| 8 (W6 automation) | 0 | – | – | – | – | – | – (no new failures; known defects re-confirmed 3×) |
| **Total** | **31** | **1** | **7** | **17** | **5** | **1** | |

Source: Defects column V "Stage Found" (added in Stage 9B, audit Q4). Metrics counts by it, because Date Found 2026-11-09 covers both Stage 6 and Stage 7. Severity in this table is as recorded; by Final Severity, Stage 6 has Critical 1 (DEF-022), Major 2, Moderate 4, Minor 4.

Defects re-confirmed in later stages (linked, not duplicated): DEF-001, 002, 003 and 006 in Stage 6; DEF-005, 017, 018, 021 and 022 in Stage 7 (re-rated); 25 Open defects in each of the 3 regression runs.

### 4.4 Open defects by risk

| Risk (level) | Open defects |
|---|---|
| R-01 (High) urgency | DEF-006 |
| R-02 (High) cross-user delete | DEF-028 |
| R-03 (High) injection | DEF-005, DEF-022 |
| R-04 (High) duplicate usernames | DEF-002 |
| R-05 (High) password length | DEF-001 |
| R-06 (High) completed-in-N-days | DEF-007, DEF-008 |
| R-07 (High) invalid task data | DEF-003, 004, 017, 019, 020, 021, 027 |
| R-08 (High) session/config | DEF-018, 029, 031 |
| R-09 (Medium) completion state | DEF-006, DEF-023 |
| R-10 (Medium) filter/search | DEF-022, DEF-025 |
| R-11 (Medium) usability/accessibility | DEF-009..012, 014..016 |
| R-12 (Medium) cross-browser | DEF-016 |
| R-13 (Medium) performance | – |
| R-14 (Medium) categories without login | DEF-030 |
| N/A (no risk row applies) | DEF-024, DEF-026 (Stage 9B, audit Q6) |

Every High risk has at least one Open defect.

## 5. Open items

- Stage 9B applied decisions Q1–Q18 (recorded in [revision_log.md](revision_log.md)). The workbook, this status and [04_Defect_Log.md](04_Defect_Log.md) agree.
- Risk re-scoring with the observed evidence, defect counts per feature and the residual-risk analysis are done in Week 8: see [03_Residual_Risk.md](../08_Final_QA_Report/03_Residual_Risk.md) and [02_Metrics.md](../08_Final_QA_Report/02_Metrics.md).
- QA/Test Lead approval of the plan and strategy drafts (0.2) is still pending.
