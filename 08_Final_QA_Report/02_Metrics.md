# Metrics (Week 8)

> **Generated file – do not edit.** Built by [tools/build_metrics.py](tools/build_metrics.py) from the workbook [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) and existing evidence files (listed per table). The charts in [charts/](charts/) are produced by the same script. No test was re-run and the app was not started.

Brief Week 8 (p.5): "Calculate planned/executed/passed/failed/blocked test counts and relevant rates", "Analyse defects by severity and feature/module", "Interpret selected code coverage and automation results"; deliverable "Metrics tables/charts". Interpretation of these figures: [01_Final_QA_Report.md](01_Final_QA_Report.md).

## 1. Test execution

![Test cases by stage](charts/c1_test_results_by_stage.png)

| Stage (brief week) | Area | Planned | Executed | Pass | Fail | Blocked | Not Run | Pass rate |
|---|---|---|---|---|---|---|---|---|
| 3 (W1) | Black-box | 52 | 52 | 41 | 11 | 0 | 0 | 78.8 % |
| 4 (W2) | White-box | 32 | 32 | 28 | 4 | 0 | 0 | 87.5 % |
| 5 (W3) | GUI / ACC / CMP | 26 | 26 | 19 | 7 | 0 | 0 | 73.1 % |
| 6 (W4) | Web / API | 75 | 75 | 45 | 30 | 0 | 0 | 60.0 % |
| 7 (W5) | Security / Perf | 22 | 22 | 13 | 9 | 0 | 0 | 59.1 % |
| **Total** | | **207** | **207** | **146** | **61** | **0** | **0** | **70.5 %** |

| Prefix | Planned | Pass | Fail | Blocked | Not Run |
|---|---|---|---|---|---|
| TC-BB | 52 | 41 | 11 | 0 | 0 |
| TC-WB | 32 | 28 | 4 | 0 | 0 |
| TC-GUI | 11 | 9 | 2 | 0 | 0 |
| TC-ACC | 9 | 5 | 4 | 0 | 0 |
| TC-CMP | 6 | 5 | 1 | 0 | 0 |
| TC-WEB | 25 | 16 | 9 | 0 | 0 |
| TC-API | 50 | 29 | 21 | 0 | 0 |
| TC-SEC | 16 | 7 | 9 | 0 | 0 |
| TC-PERF | 6 | 6 | 0 | 0 | 0 |

| Rate | Formula | Value |
|---|---|---|
| Execution rate | Executed / Planned | 207 / 207 = **100.0 %** |
| Pass rate | Pass / Executed | 146 / 207 = **70.5 %** |
| Fail rate | Fail / Executed | 61 / 207 = **29.5 %** |
| Blocked rate | Blocked / Planned | 0 / 207 = **0.0 %** |
| Requirement coverage | REQ/NFR with ≥ 1 executed TC | 25 / 25 = **100.0 %** |
| Requirements with ≥ 1 failing TC | RTM Overall Result = Fail | 23 / 25 = **92.0 %** |

Source: TestCases sheet (Status), RTM sheet (Test Case IDs). Observation checks (OC), usability observations (UO) and improvements (IMP) are not test cases and are not counted.

## 2. Defects

**31 defects:** Open 30, Rejected 1. Rejection ratio 1 / 31 = 3.2 %. All figures below count the **Open** defects; DEF-013 (Rejected) has no severity.

### 2.1 By severity

![Open defects by severity](charts/c2_defects_by_severity.png)

| Severity | As recorded | Final (reporting) | Final priority High / Medium / Low |
|---|---|---|---|
| Critical | 1 | **2** | 2 / 0 / 0 |
| Major | 7 | **7** | 7 / 0 / 0 |
| Moderate | 17 | **16** | 0 / 13 / 3 |
| Minor | 5 | **5** | 0 / 0 / 5 |
| **Total** | 30 | **30** | 9 / 13 / 8 |

Final Severity = higher of the recorded value and the Stage 7 security rating (workbook README). Only DEF-022 differs (Moderate → Critical).

### 2.2 By feature / module

![Open defects by feature](charts/c3_defects_by_feature.png)

Feature IDs are read from the Defects column *Affected Feature*. A defect naming several features counts once in each ("all mentions"); "Primary" counts only the first feature named, so that column adds up to the number of Open defects.

| Feature | Critical | Major | Moderate | Minor | All mentions | Primary |
|---|---|---|---|---|---|---|
| F-01 Registration | 0 | 1 | 3 | 0 | 4 | 4 |
| F-02 Login & Logout | 0 | 3 | 2 | 1 | 6 | 3 |
| F-03 Create Task | 0 | 2 | 4 | 1 | 7 | 5 |
| F-04 Edit Task | 0 | 1 | 5 | 0 | 6 | 1 |
| F-05 Complete / Reopen Task | 0 | 0 | 3 | 0 | 3 | 3 |
| F-06 Delete Task | 1 | 0 | 0 | 0 | 1 | 1 |
| F-07 View, Filter, Search & Paginate | 1 | 2 | 4 | 1 | 8 | 5 |
| F-08 Urgency Classification | 0 | 1 | 0 | 0 | 1 | 1 |
| F-09 Dashboard | 0 | 2 | 2 | 0 | 4 | 2 |
| F-10 Categories | 0 | 0 | 0 | 1 | 1 | 1 |
| F-11 Access Control & Session | 1 | 2 | 0 | 1 | 4 | 0 |
| X Cross-cutting (all pages / routes / API errors) | 0 | 1 | 2 | 1 | 4 | 4 |
| **Total** | | | | | 49 | **30** |

Cross-cutting = defects that name no single feature: DEF-015, DEF-016, DEF-018, DEF-024 (navigation reflow, viewport, debugger pages, API error format).

### 2.3 By stage found

![Open defects by stage found](charts/c4_defects_by_stage_found.png)

| Stage found | All defects | Open: Critical | Major | Moderate | Minor |
|---|---|---|---|---|---|
| 3 | 6 | 0 | 3 | 3 | 0 |
| 4 | 2 | 0 | 0 | 2 | 0 |
| 5 | 8 | 0 | 0 | 7 | 0 |
| 6 | 11 | 1 | 2 | 4 | 4 |
| 7 | 4 | 1 | 2 | 0 | 1 |
| 8 | 0 | 0 | 0 | 0 | 0 |

### 2.4 Defect density (STQA1112 s.7)

STQA1112 s.7: "Defect Density: Measures the number of confirmed bugs relative to the size of the software (e.g., defects per 1,000 lines of code)." Confirmed bugs = the 30 Open defects (Rejected excluded). Size = **physical lines** (including blank and comment lines) of the supplied source files, as counted in Stage 1 ([recon_report.md:46-58](../07_Test_Management/recon/recon_report.md)); README.md and requirements.txt are not code and are excluded.

| Size basis | Lines | Defects / KLOC |
|---|---|---|
| **All source files** (app.py 482, helpers.py 75, 6 templates 169, style.css 79) – headline | **805** | **30 / 0.805 = 37.3** |
| Python only (app.py + helpers.py) | 557 | 30 / 0.557 = 53.9 |

The headline uses all source files because 8 of the 30 defects sit in templates or CSS (labels, contrast, viewport, layout). The Python-only figure is secondary: code size is often measured on program code only, but here it overstates density, because its numerator still includes the template/CSS defects. Both figures are for this evaluation only: one small app, physical lines, no comparison baseline.

## 3. Coverage and automation

| Measure | Value | Source |
|---|---|---|
| Statement coverage, helpers.py (4 selected units) | 31/31 = 100 % | 02_White_Box_Coverage/results/coverage.json |
| Branch coverage, helpers.py | 18/18 = 100 % | same |
| Coverage of app.py | not measured (brief W2: selected units only) | – |
| Automated tests (AT) | 23 (4 Selenium, 19 pytest + requests) | Automation sheet |
| Full AT run | 13 Pass, 10 XFAIL | Automation sheet; results/pytest_full.txt |
| AT in the regression suite | 18 AT + 21 referenced Stage 4/6/7 tests = 39 cases | Automation sheet; results/pytest_reg3.txt |
| Open defects checked automatically in every regression run | 25 / 30 | results/xfail_details_reg3.txt |
| Open defects checked manually only | DEF-004, DEF-009, DEF-012, DEF-015, DEF-031 | – |

![Automated runs](charts/c7_automation_runs.png)

| Run | Pass | XFAIL | Fail | XPASS | Error | pytest time (s) |
|---|---|---|---|---|---|---|
| full | 13 | 10 | 0 | 0 | 0 | 27.12 |
| reg1 | 9 | 30 | 0 | 0 | 0 | 16.47 |
| reg2 | 9 | 30 | 0 | 0 | 0 | 20.62 |
| reg3 | 9 | 30 | 0 | 0 | 0 | 17.46 |

pytest time is the duration printed by pytest; the wall times in 02_Automation_Report.md (27.4 / 16.8 / 21.0 / 17.8 s) include start-up.

## 4. Performance (TC-PERF, 2026-11-11)

![p95 by load step](charts/c6_performance_p95.png)

| TC-PERF | Scenario | Requests | req/s | avg | p90 | p95 | max | Error % | 5xx % |
|---|---|---|---|---|---|---|---|---|---|
| 001 | Baseline 1 VU | 81 | 3.9 | 8 | 20 | 22 | 75 | 0 | 0 |
| 002 | Web list GET / (ladder) | 7,222 | 15.7 | 72 | 30 | 91 | 2,905 | 0 | 0 |
| 003 _b | Dashboard (ladder) | 15,064 | 32.7 | 10 | 18 | 41 | 244 | 0 | 0 |
| 004 | API list per_page=100 (ladder) | 21,086 | 45.8 | 31 | 91 | 138 | 418 | 0 | 0 |
| 005 | API login every iter (ladder) | 6,344 | 13.8 | 207 | 570 | 639 | 755 | 0 | 0 |
| 006 | Stress 100 VUs, no think time | 2,237 | 61.4 | 824 | 3,379 | 5,331 | 9,607 | 0 | 0 |
| 001 (recovery) | Baseline after stress | 81 | 3.9 | 8 | 20 | 22 | 71 | 0 | 0 |

| p95 per step (ms) | 1 VU | 5 VU | 10 VU | 25 VU | 50 VU |
|---|---|---|---|---|---|
| 002 web list GET / | 25 | 26 | 32 | 54 | 75 |
| 003 dashboard (_b) | 10 | 15 | 17 | 60 | 46 |
| 004 API list (per_page=100) | 7 | 49 | 82 | 135 | 166 |
| 005 API login | 112 | 117 | 140 | 191 | 684 |

Times in ms; source [09_Performance_Results.md](../05_Security_Performance/09_Performance_Results.md). No documented performance target exists (NFR-04), so these are measurements, not Pass/Fail.

## 5. Risks: Stage 2 vs residual

![Residual risk](charts/c5_residual_risk.png)

| Risk | Stage 2 L × I | Level | Residual L × I | Level | Change |
|---|---|---|---|---|---|
| R-01 | 3 × 3 = 9 | High | 3 × 3 = 9 | High | Same |
| R-02 | 3 × 3 = 9 | High | 3 × 3 = 9 | High | Same |
| R-03 | 3 × 3 = 9 | High | 3 × 3 = 9 | High | Same |
| R-04 | 3 × 3 = 9 | High | 3 × 3 = 9 | High | Same |
| R-05 | 3 × 2 = 6 | High | 3 × 2 = 6 | High | Same |
| R-06 | 3 × 2 = 6 | High | 2 × 2 = 4 | Medium | Down |
| R-07 | 2 × 3 = 6 | High | 3 × 3 = 9 | High | Up |
| R-08 | 2 × 3 = 6 | High | 3 × 3 = 9 | High | Up |
| R-09 | 2 × 2 = 4 | Medium | 3 × 3 = 9 | High | Up |
| R-10 | 2 × 2 = 4 | Medium | 3 × 3 = 9 | High | Up |
| R-11 | 2 × 2 = 4 | Medium | 3 × 2 = 6 | High | Up |
| R-12 | 2 × 2 = 4 | Medium | 3 × 2 = 6 | High | Up |
| R-13 | 2 × 2 = 4 | Medium | 2 × 2 = 4 | Medium | Same |
| R-14 | 3 × 1 = 3 | Medium | 3 × 1 = 3 | Medium | Same |

Stage 2: High 8, Medium 6, Low 0. Residual: High 11, Medium 3, Low 0. Up 6, Down 1, Same 7. Rule and reasons: [03_Residual_Risk.md](03_Residual_Risk.md).

