# Standards Integration (Week 9)

| Item | Value |
|---|---|
| Document | 05_Standards_Integration.md – Stage 11A (brief Week 9), 2026-11-12 |
| Brief basis | Week 9 (p.6): which ISO/IEC 25010 characteristics were evaluated and which were not adequately evaluated; how automated regression tests fit CI/CD and continuous testing; QA/process improvements for Agile/DevOps; final presentation and live demo |
| Wording source | STQA1112 slides (`00_References/slides/`), cited as s.N. Evidence: workbook [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) and the stage reports; the IDs below are checked against the workbook by [tools/check_figures.py](tools/check_figures.py) |
| Scope | Short context only. No new testing was done and the app was not started |

## 1. ISO/IEC 25010 – characteristics evaluated

STQA1112 s.8: ISO/IEC 25010 (SQuaRE) "Replaced ISO 9126 … defining eight main characteristics: Functional Suitability, Performance Efficiency, Compatibility, Usability, Reliability, Security, Maintainability, and Portability."

| Characteristic | Evaluated | Test IDs (Pass / Fail) | Defects (Open, primary characteristic) | Report sections |
|---|---|---|---|---|
| **Functional Suitability** | Directly | TC-BB-001..052, TC-WB-001..032, TC-WEB-001..025, TC-API-001..050 (159: 114 / 45); REQ-01..21 | 13: DEF-001, 002, 003, 006, 007, 008, 019, 020, 023, 024, 025, 026, 027 | 01 §3, §4, §6.1; 02 |
| **Performance Efficiency** | Directly, no target | TC-PERF-001..006 (6 / 0); NFR-04 | none (R-13 unrated by a defect) | 01 §6.4; [09_Performance_Results.md](../05_Security_Performance/09_Performance_Results.md) |
| **Compatibility** | Directly for browsers; interoperability only touched | TC-CMP-001..006 (5 / 1); NFR-03; TC-WEB-001 (web and API share one session) | 1: DEF-016 | 01 §6.2; [03_Compatibility_Configuration_Matrix.md](../03_Special_Testing/03_Compatibility_Configuration_Matrix.md) |
| **Usability** (incl. accessibility) | Directly | TC-GUI-001..011, TC-ACC-001..009 (14 / 6); NFR-02; UO-001..019, IMP-001..008; hallway test (3 of 4 tasks, satisfaction 4/5) | 7: DEF-004, 009, 010, 011, 012, 014, 015 | 01 §6.2; [05_Accessibility_Review.md](../03_Special_Testing/05_Accessibility_Review.md) |
| **Security** | Directly | TC-SEC-001..007, 010..018 (7 / 9); 30 STRIDE rows; NFR-01; OC-007..018 | 7: DEF-005, 018, 022, 028, 029, 030, 031 | 01 §6.3; [01_Threat_Model_STRIDE.md](../05_Security_Performance/01_Threat_Model_STRIDE.md) |
| **Reliability** | Indirectly | Error handling and recovery inside other TCs: TC-API-018, 021, 029, 030; TC-WEB-023; TC-SEC-015, 016; TC-PERF-006 (recovery after stress) | 2: DEF-017, 021 | 01 §6.1, §6.4 |
| **Maintainability** | Indirectly | Control-flow complexity of 4 units (V(G) 5, 2, 3, 3 at decision level); 100 % statement and branch coverage of those units; `code_inventory.csv` (32 functions); automation maintenance notes | none | [02_Control_Flow_Analysis.md](../02_White_Box_Coverage/02_Control_Flow_Analysis.md); 06 Automation Report §7 |
| **Portability** | Indirectly | TC-CMP-001..004 (same flow in 4 desktop browsers); one documented setup on one machine | none | README "Setup"; [environment_record.md](../07_Test_Management/environment/environment_record.md) |

All 207 test cases and all 30 Open defects fall in exactly one row. The assignment of a defect to its **primary** characteristic is a QA team judgement (a defect can touch several). A row counts as "Directly" only if tests were designed for it; "Indirectly" means we have observations but no design aimed at the characteristic.

## 2. Characteristics not adequately evaluated

| Characteristic (sub-characteristic) | Gap | Reason | Risk left |
|---|---|---|---|
| Reliability (availability, maturity, recoverability) | No long-run, repeated-failure, restart or database backup/restore test; one stress recovery only | Not in the weekly activities; short course runs on a dev server | Unknown (R-07, R-13) |
| Performance Efficiency (capacity, scalability) | No documented target; dev server; shared CPU; 5 × 200 tasks; one run per scenario | Supplied start method; NFR-04 gives no number | Unknown (R-13) |
| Maintainability (modularity, analysability, modifiability, testability) | No metric beyond V(G) of 4 units; no review of app.py structure, duplication or churn | Brief W2: selected units only | Unknown |
| Portability (adaptability, installability) | macOS only; Windows, Linux and real phones untested; one Python version | Out of scope (01_Test_Plan §5) | R-12 on other platforms |
| Compatibility (co-existence, interoperability) | No test with other software or other API clients | Not applicable to a standalone app | Low |
| Security (confidentiality in transit, accountability) | No HTTPS; session forging not exercised; ZAP not run; logging and attribution only observed (OC-017, OC-018) | Course-safe testing rules; plain HTTP locally | R-08 |
| Usability (learnability, user-error protection at scale) | One walkthrough and one hallway participant known to the team; VoiceOver only | Time; scope | R-11 |
| Functional Suitability (appropriateness for real user needs) | Judged against the README and spec only, not against real users | Independent evaluation without stakeholders | Low |

Reasons and residual risk detail: [03_Residual_Risk.md §4](03_Residual_Risk.md).

## 3. Quality standards and maturity (STQA1112 s.8–s.9)

| Standard / model | Slide wording | How it relates to this project (self-assessment, not an appraisal) |
|---|---|---|
| ISO 9001:2015 | "Focuses on the quality management system (QMS) of the organization, ensuring processes are in place to deliver quality software" | We did not run a QMS. The process records are its test-level analogue: plan and strategy, ID conventions, frozen expected results with change control, a revision log for every change, integrity checks and scripted cross-checks |
| IEEE 829 | "Known as the software test documentation" | Plan, strategy, case and defect templates follow the brief and STQA0910; IEEE 829 wording is used only for suspension and resumption (01_Test_Plan §13.3) |
| CMMI / TMMi (general stages) | Level 3 "Processes are standardized and documented"; Level 4 "monitored and controlled using metrics"; Level 5 "continuous process improvement" | **Level 3** for the test process (documented and repeatable across six stages). **Some Level 4 practices**: formula-driven Metrics, scripted checks of every reported figure. **Not Level 5**: no improvement loop with a development team |

## 4. Regression suite in CI/CD and continuous testing

STQA1112 s.11: CI/CD "automates the process of building, testing, and releasing software"; continuous testing gives "Early Defect Detection", "Rapid Feedback", "Ensured Quality" and "Confidence in Deployment".

**Fit of our assets to the pipeline stages** (example workflow: [.github/workflows/regression.yml](../.github/workflows/regression.yml); manual trigger only). **The workflow is an example and has not been run, because the app package is not in this repository.**

| Pipeline stage (s.11) | Our asset |
|---|---|
| Source / Commit | This repository and the app package, checked out side by side (the scripts expect that layout) |
| Build | Python 3.12 venv, pinned `requirements-qa.txt` (pytest 9.2.0, requests 2.34.2, selenium 4.52.0) |
| Test | `run_regression.py --mode regression`: 39 cases = 18 AT + 21 referenced Stage 4/6/7 tests, mixing HTTP checks, 2 of the 4 Selenium tests and unit tests |
| Staging | A hash-checked disposable copy of the app with a fresh database; the run guard refuses anything else |
| Deploy / Monitor | Out of scope: nothing is deployed. Monitoring ideas are in §5 |

**Pass/fail gate:** exit code 0 means 0 Fail, 0 XPASS, 0 Error. Known Open defects are strict xfails, so the job stays green while they are unfixed. It goes **red** for a new failure (regression) or for a known defect that now passes (a fix arrived: set the defect to Retest, then re-run its linked TCs).

**What it gives, with our evidence (reg1–3, 2026-11-12):**
- **Early detection:** 25 of the 30 Open defects are re-checked on every run (DEF-004, 009, 012, 015, 031 stay manual).
- **Rapid feedback:** 39 cases in 16.5–20.6 s of pytest time per run.
- **Ensured quality:** identical outcomes and assertion texts in all three runs (no flakiness); no known defect fixed.
- **Not claimed:** "confidence in deployment". 30 of the 39 cases are xfails, and the suite is a regression guard, not full coverage (26 manual TCs stay manual).

**Decisions needed before enabling it on push or pull requests:**
1. **Where the app package comes from.** It is not in this repo, and no licence was supplied. The example assumes a private repository holding the unmodified package.
2. **Chrome and driver versions.** Chrome auto-updates (156 → 157 during the project) and Selenium Manager downloads the driver at run time. Pin or record the version per run (the example records it).
3. **One run at a time.** The suite needs port 5000 and a fresh copy; the example serialises runs.
4. **Date-dependent tests.** Urgency and dashboard tests compute dates at run time, so a run around midnight can straddle two dates.
5. **Results.** Keep JUnit and console output as workflow artefacts. The raw server log is excluded because it holds the debugger PIN and error pages.
6. **Further checks for the Test stage** (recommendations Q4): static analysis, an HTML/axe accessibility check, and the 4 white-box failures marked as known defects so the unit tests can run too.

## 5. QA and process improvements for Agile/DevOps

STQA1112 s.10 key aspects: Continuous Testing, Shift-Left, Automation-First, Collaboration and Shared Responsibility, "From Gatekeeper to Enabler".

| Practice (s.10) | What this project showed | Improvement |
|---|---|---|
| Shift-left | Boundary defects (DEF-001, 006, 007, 008) came from rules that are documented but never turned into examples | Agree boundary examples with the requirement in sprint planning; write the test with the story (04 Q1, Q6) |
| Automation-first | Unit and API tests were automated from Stages 4 and 6, but the manual black-box and GUI tests were automated afterwards (Stage 8: 19 of 85). The regression suite found no new defect and now guards 25 known ones | Build unit and API tests with each feature and run them on every commit (04 Q4, F2) |
| Continuous testing | One run takes about 20 s, yet runs only on request | Run on every pull request; run the HTTP smoke test TC-WEB-001 after each deployment (04 F2) |
| Shared responsibility | Validation, access-control and accessibility defects were found by QA at the end | Definition of done with a negative test and a WCAG spot check; an access-control matrix owned by the team (04 Q2, Q3, Q6) |
| Gatekeeper to enabler | 9 validation defects share one cause, missing server-side validation | QA reviews designs and checklists instead of finding each instance (04 Q2) |
| Monitoring (DevOps) | The app has no error handlers and its logs name no user (DEF-018, 024; OC-017, OC-018) | Alert on 5xx rate, log the acting user, release checklist with debug off (04 Q5) |
| Risk-based testing (s.6) | The Stage 2 risk scores moved after testing (11 of 14 risks High, was 8) | Re-score risks each sprint from the defect data; select regression by risk (03_Residual_Risk.md) |

Prioritised product and process actions: [04_Recommendations.md](04_Recommendations.md).

## 6. Limits of this section

- The CI workflow is an example derived from the documented local procedure. It was **not run**, so its timing, the runner's Chrome version and the `lsof` step are untested.
- The maturity statements are a self-assessment against the slide's general stages. They are not a formal CMMI or TMMi appraisal.
- The characteristic assignment of defects is a QA team judgement.
