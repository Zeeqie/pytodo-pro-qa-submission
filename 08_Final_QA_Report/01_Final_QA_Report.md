# Final QA Evaluation Report – PyTodo Pro

| Item | Value |
|---|---|
| Document | 01_Final_QA_Report.md – Stage 10A (brief Week 8), 2026-11-12 |
| Brief basis | Week 8 "SQA, Metrics and Final Quality Evaluation" (p.5): counts and rates; defects by severity and feature/module; coverage and automation; API, usability, security and performance evidence; residual risks and untested areas; process improvements; an evidence-based overall assessment "without claiming that testing proves the software is defect-free" |
| Application | PyTodo Pro as supplied (Flask 3.0.3, SQLite; 11 files). Folder fingerprint `c90370946c94…a3ab`; integrity check before and after this stage: UNCHANGED 11, MODIFIED 0, DELETED 0, NEW 2 (runtime files only) |
| Evidence base | Master workbook [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) and the stage results in 01–06. No test was re-run and the app was not started for this report. Every figure was checked against the workbook by [tools/check_figures.py](tools/check_figures.py). |
| Companion documents | [02_Metrics.md](02_Metrics.md) (tables and charts) · [03_Residual_Risk.md](03_Residual_Risk.md) · [04_Recommendations.md](04_Recommendations.md) · [04_Defect_Log.md](../07_Test_Management/04_Defect_Log.md) |

---

## 1. Summary

We evaluated PyTodo Pro as an independent QA team over six testing stages (brief Weeks 1–6), using 207 designed test cases, 23 automated regression tests and a controlled performance experiment.

- **Execution:** all **207** test cases were executed: **146 Pass, 61 Fail**, 0 Blocked, 0 Not Run (pass rate **70.5 %**).
- **Requirement coverage:** every one of the **25** requirements has executed tests, and **23 of 25** have at least one failing test. Only REQ-16 (pagination) and NFR-04 (performance) have none.
- **Defects:** **31** were reported. **30** are Open and **1** was rejected (DEF-013). By Final Severity the Open defects are **2 Critical, 7 Major, 16 Moderate and 5 Minor**.
- **Defect density:** **37.3 defects per KLOC** (30 confirmed defects over 805 physical source lines).
- **Most serious findings:** both Critical defects break user isolation. One user can delete another user's tasks through the API (DEF-028), and a search payload can read other users' tasks (DEF-022).
- **Residual risk:** after testing, **11 of 14** risks are High (Stage 2 estimate: 8).
- **Assessment:** the app does its main single-user task flows, but in its current state it **should not be used with real multi-user data**. This is a judgement on the evidence, not a proof. Testing found defects; it cannot show that none remain.

## 2. Scope and approach (short)

| Brief week (stage) | What was tested | Main technique / tool | Test cases |
|---|---|---|---|
| W1 (3) | Functions through the UI | EP, BVA, decision tables, state transition; manual | 52 TC-BB |
| W2 (4) | 4 units in helpers.py | Basis path, statement/branch coverage; pytest + pytest-cov | 32 TC-WB |
| W3 (5) | GUI, 4 desktop browsers, 2 widths, usability, WCAG 2.2 AA | Checklist, configuration matrix, WAVE, axe, VoiceOver, hallway test | 11 TC-GUI, 9 TC-ACC, 6 TC-CMP |
| W4 (6) | Web workflows, client-server validation, REST API | Contract, EP/BVA, error guessing, end-to-end; pytest + requests | 25 TC-WEB, 50 TC-API |
| W5 (7) | Security (STRIDE), performance | STRIDE-derived tests; k6 load/stress | 16 TC-SEC, 6 TC-PERF |
| W6 (8) | Automation and regression | pytest + requests, Selenium; strict xfail for known defects | 23 AT (traced to TCs) |

The oracle is the app's documentation first: the README, the spec docstrings in helpers.py, the UI text and REQ/NFR. The course slides and named standards are used only where those are silent. The strategy is in [02_Test_Strategy.md](../07_Test_Management/02_Test_Strategy.md). Expected Results were written before execution and frozen.

## 3. Test execution (brief W8: counts and rates)

| Stage | Planned | Executed | Pass | Fail | Blocked | Not Run | Pass rate |
|---|---|---|---|---|---|---|---|
| 3 Black-box | 52 | 52 | 41 | 11 | 0 | 0 | 78.8 % |
| 4 White-box | 32 | 32 | 28 | 4 | 0 | 0 | 87.5 % |
| 5 GUI / ACC / CMP | 26 | 26 | 19 | 7 | 0 | 0 | 73.1 % |
| 6 Web / API | 75 | 75 | 45 | 30 | 0 | 0 | 60.0 % |
| 7 Security / Perf | 22 | 22 | 13 | 9 | 0 | 0 | 59.1 % |
| **Total** | **207** | **207** | **146** | **61** | **0** | **0** | **70.5 %** |

**Rates:**
- Execution rate: 207 / 207 = 100 %.
- Pass rate: 146 / 207 = 70.5 %.
- Fail rate: 61 / 207 = 29.5 %.
- Blocked rate: 0 %.
- Requirement coverage: 25 / 25.

Chart: [c1](charts/c1_test_results_by_stage.png).

**Interpretation:**
- **A Fail is an application result, not a test error.** Every one of the 61 Fail rows has a defect ID, and no test bug remained after triage.
- **Pass rates are lower in Stages 6–7 (60.0 % and 59.1 %) by design.** Those stages sent wrong types, invalid dates, injection payloads and other users' IDs straight to the server. Most of the failures there come from one weakness, **missing server-side validation**, rather than from many unrelated faults.
- **Stage 4 has the highest pass rate (87.5 %),** but its 4 failures sit exactly on the documented boundaries (Section 5).

## 4. Defects (brief W8: by severity and feature/module)

### 4.1 By severity

| Final Severity | Open | Priority High / Medium / Low | Defects |
|---|---|---|---|
| Critical | 2 | 2 / 0 / 0 | DEF-022 (SQL injection in API search, cross-user read), DEF-028 (API DELETE not owner-scoped) |
| Major | 7 | 7 / 0 / 0 | DEF-002, 005, 006, 017, 018, 029, 031 |
| Moderate | 16 | 0 / 13 / 3 | 13 Medium; Low: DEF-004, 007, 008 |
| Minor | 5 | 0 / 0 / 5 | DEF-024, 025, 026, 027, 030 |
| **Total** | **30** | **9 / 13 / 8** | DEF-013 Rejected (outside the selected WCAG SC set) is not counted |

- **Recorded vs Final severity:** the recorded severities give 1 / 7 / 17 / 5. Only DEF-022 changes (Moderate → Critical, after Stage 7 showed the injection reads other users' tasks). Both views are in [02_Metrics.md §2.1](02_Metrics.md).
- **Priority:** all 9 Critical and Major defects are High priority (fix before release).

### 4.2 By feature / module

Counted from the Defects column "Affected Feature". A defect that names several features counts in each, so the total is more than 30. Chart: [c3](charts/c3_defects_by_feature.png); full table: [02_Metrics.md §2.2](02_Metrics.md).

| Feature | Open defects (all mentions) | Of which Critical / Major |
|---|---|---|
| F-07 View, Filter, Search & Paginate | 8 | 1 / 2 |
| F-03 Create Task | 7 | 0 / 2 |
| F-02 Login & Logout | 6 | 0 / 3 |
| F-04 Edit Task | 6 | 0 / 1 |
| F-01 Registration, F-09 Dashboard, F-11 Access Control & Session | 4 each | F-01: 0 / 1; F-09: 0 / 2; F-11: 1 / 2 |
| Cross-cutting (DEF-015, 016, 018, 024) | 4 | 0 / 1 |
| F-05 Complete / Reopen | 3 | 0 / 0 |
| F-06 Delete, F-08 Urgency, F-10 Categories | 1 each | F-06: 1 / 0; F-08: 0 / 1 |

By **module**, using the QA team's classification of the root cause behind each Open defect (from the defect reports; every defect is in exactly one group):

| Root-cause group | Defects | Count |
|---|---|---|
| Missing or incomplete **server-side input validation** (app.py routes) | DEF-002, 003, 017, 019, 020, 021, 023, 025, 027 | 9 |
| **UI templates / CSS**: accessibility markup and layout | DEF-004, 009, 010, 011, 012, 014, 015, 016 | 8 |
| **Business-rule logic in helpers.py** at documented boundaries | DEF-001, 006, 007, 008 | 4 |
| **Configuration and error handling** (debug mode, secret key, no error handlers) | DEF-018, 024, 026, 031 | 4 |
| **Access control and session** | DEF-028, 029, 030 | 3 |
| **Injection / output encoding** | DEF-005, 022 | 2 |

**What this shows:**
- **Concentration:** the defects cluster in the **list/search and task-form features** (F-07, F-03, F-04) and in **missing server-side validation**.
- **Severity sits elsewhere:** the most severe defects are not in the largest group. They are in **access control and injection** (5 defects, including both Critical ones).
- **The 8 template/CSS defects** are all Moderate. They make the app harder to use, but they do not corrupt data.

### 4.3 By stage found and defect density

| Stage found | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|
| Defects (incl. Rejected) | 6 | 2 | 8 | 11 | 4 | 0 |

Stage 8 found no new defect. That is expected: its job was regression, and all 25 automatically checked defects reproduced in all three regression runs. Chart: [c4](charts/c4_defects_by_stage_found.png).

**Defect density** (STQA1112 s.7: "the number of confirmed bugs relative to the size of the software (e.g., defects per 1,000 lines of code)") = 30 Open defects / 805 physical source lines = **37.3 defects/KLOC**. The line counts come from the Stage 1 recon. The headline uses all source files because 8 of the 30 defects sit in templates/CSS. A secondary figure counts Python only (557 lines): **53.9 defects/KLOC**. It is shown because code size is often measured on program code only. It overstates density here, because its numerator still includes the 8 template/CSS defects. This is a single figure for one small app with no baseline to compare it against, so it should be read as a scale indicator only.

## 5. Coverage and automation (brief W8: interpret)

**Code coverage:**
- **What was measured:** the four selected units in helpers.py reached **100 % statement (31/31) and 100 % branch (18/18) coverage**.
- **What it did not catch:** 4 of the 32 unit tests still failed (DEF-006, 001, 007, 008). Each one was on a line that coverage marks as executed:
  - The "Due Today" rule has **no code at all**, so there is no line that could appear uncovered.
  - `len(password) > 8` and the 7-day window comparisons run in both directions but use the wrong boundary.
- **Conclusion:** coverage shows **which code ran, not whether it was right**. Here it worked as an exit check; the defects were found by spec-based expected values at the boundaries.
- **app.py:** its routes were not measured structurally (brief W2: selected units only). Their logic is covered by 52 black-box, 75 web/API and 16 security test cases, with no coverage figure.

**Automation** ([02_Automation_Report.md](../06_Automation_Regression/02_Automation_Report.md)):
- **Selection:** 85 manual test cases were reviewed:
  - 19 automated;
  - 28 already covered by an existing automated test;
  - 12 feasible but deferred;
  - 26 kept manual (visual, subjective or screen-reader checks).
- **Tests built:** 23 AT, of which 4 use Selenium.
- **Full run:** 13 Pass, 10 XFAIL.
- **Regression runs:** three runs of 39 cases, each **9 Pass, 30 XFAIL, 0 Fail, 0 XPASS, 0 Error**.

How to read the regression results:
- Known Open defects are strict xfails. A new regression would show as Fail, and a fixed defect as XPASS. Neither happened, and the outcomes and assertion texts were identical in all three runs (no flakiness).
- **25 of the 30** Open defects are checked automatically in every run. DEF-004, 009, 012, 015 and 031 need a manual check (layout, visible label, contrast, reflow, static review).
- The 19 automated test cases take about 26 s, against an estimated 81–92 min manually.

Limits of the automation: Chrome auto-updated (156 → 157) between stages; it runs only against the dev server; and the HTML proxy checks (AT-020..023) confirm markup, not the WCAG outcome.

## 6. Consolidated evidence (brief W8: API, usability, security, performance)

### 6.1 Web and API (Stage 6)

- **Scope:** 75 test cases (TC-WEB 25: 16 Pass / 9 Fail; TC-API 50: 29 Pass / 21 Fail) over 22 route/method combinations, including the 9 JSON API endpoints.
- **Defects:** 11 new (DEF-017..027), plus DEF-001, 002, 003 and 006 confirmed again through the API.
- **Pattern:** the browser blocks bad input that the **server accepts when it is sent directly**:
  - A spaces-only title on edit (DEF-019).
  - An unknown category (DEF-020).
  - A badly formatted due date (DEF-017). This one then breaks the user's list and dashboard on every later request.
- **Bad input often produces a 500:**
  - Wrong JSON types give a 500 with the debugger page (DEF-021, DEF-018).
  - An apostrophe in an API search breaks the SQL (DEF-022).
- **Error responses ignore the API's JSON contract:** HTML 404/405 pages (DEF-024), and 401 instead of 400 (DEF-026). The app has no error handler.
- **Working areas:** pagination (REQ-16), the documented happy paths of all 9 endpoints, and the session shared between web and API.

### 6.2 Usability and accessibility (Stage 5)

- **Test results:**
  - GUI: 11 test cases (9 Pass, 2 Fail).
  - Compatibility/configuration: 6 (5 / 1).
  - WCAG 2.2 AA: 9 (5 / 4).
- **Accessibility defects:** 7 Open, all Moderate under rule R10:
  - Form labels are not linked to their inputs (DEF-010).
  - The filter controls have no visible labels (DEF-009).
  - Two table header cells are empty (DEF-011).
  - Done-task titles have a contrast of 2.84:1 (DEF-012).
  - The toggle button is named by a glyph (DEF-014).
  - The navigation does not reflow at 320 px (DEF-015).
  - There is no viewport meta tag (DEF-016).
- **No keyboard blocker or trap was found** (TC-ACC-003 Pass), so no accessibility defect is rated Major.
- **Browsers:** the main flow worked the same in Chrome, Safari, Firefox and Edge on macOS (TC-CMP-001..004 Pass).
- **Usability:**
  - 19 observations (4 positive) and 8 improvement suggestions (IMP-001 success messages and IMP-004 no-cache after logout are Medium).
  - In the hallway test the participant completed 3 of 4 tasks and rated satisfaction 4 of 5.
  - The one failed task was finding the done toggle and the dashboard count. The main error was the refused 8-character password (DEF-001).
- **Evidence limits:** one participant, known to the team, and screen-reader checks with VoiceOver only.

### 6.3 Security (Stage 7)

- **Method:** a STRIDE table of **30 threat rows** (S 6, T 5, R 2, I 9, D 4, E 4) led to 16 security test cases (**7 Pass, 9 Fail**) and 12 observation checks (11 executed).
- **New defects:** 4 (DEF-028..031).
- **Earlier defects confirmed as security issues:** DEF-022 (SQL injection), DEF-005 (stored HTML), DEF-018 (debugger disclosure) and DEF-017 (persistent denial of own data).
- **Controls that held:**
  - Another user's task cannot be read (TC-SEC-012).
  - It cannot be changed by API PUT or the web edit/toggle/delete (TC-SEC-018). Only API DELETE is unscoped.
  - Tampered cookies are rejected (TC-SEC-005).
  - Wrong passwords are refused (TC-SEC-001).
- **Observed weaknesses:** no lockout (OC-007), no idle timeout (OC-009), cookie without Secure or SameSite (OC-011), no Cache-Control (OC-012), no audit attribution (OC-017/018).
- **The cross-site request test passed only because of Chrome's default cookie policy** (TC-SEC-006), not because of any app control.

### 6.4 Performance (Stage 7)

Six scenarios, all **Pass** against the only sourced assertion: no load-caused 5xx, and recovery after stress. There is no documented response-time target (NFR-04), so times are measurements, not verdicts.
- **Light and medium load:** the web list and dashboard stay at p95 ≤ 75 ms up to 50 virtual users.
- **API list:** with per_page=100 it is the most load-sensitive (p95 7 ms → 166 ms).
- **Login has the clearest knee:** p95 191 ms at 25 VUs, then 684 ms at 50 VUs. CPU reached 311 % and memory 1.35 GB, because of the memory-hard scrypt hashing.
- **Stress:** 100 VUs with no think time gave p95 5,331 ms (max 9.6 s); the 5 s stop threshold ended the run. There were 0 errors, and the baseline afterwards was back to normal.
- **Ramp-down tail not in the stage report:** we re-checked the raw k6 data for TC-PERF-002. During its 10 s ramp-down, 154 requests had a median of about 1.7 s, and the 2,905 ms maximum falls there. This is why the scenario's overall p95 (91 ms) is higher than any per-step p95 (≤ 75 ms). It is observed app behaviour, not a measurement artefact, and Stage 10B added it to the Stage 7 report. Its cause was not investigated.

## 7. Residual risks and untested areas (brief W8)

Full assessment: [03_Residual_Risk.md](03_Residual_Risk.md).

**The re-score:** every risk was re-scored from its observed tests and Open defects. **11 High, 3 Medium** remain (Stage 2: 8 High, 6 Medium); 6 rose, 1 fell (R-06) and 7 stayed the same. 13 of 14 risks are confirmed by an Open defect.

**The highest residual risks:**
- Cross-user data access and loss (R-02, R-03, R-10).
- Session and configuration weaknesses (R-08).
- Invalid data that crashes a user's own pages (R-07).
- Wrong core rules seen by every user (R-01, R-04, R-05).

**Areas where the risk is unknown rather than low:**
- Session forging with the hard-coded key.
- An authenticated dynamic scan.
- HTTPS.
- Structural coverage of app.py.
- Performance on a production server and with real data volumes.
- Real mobile devices, Windows and Linux.
- Screen readers other than VoiceOver.
- Concurrent edits.
- Any fixed version: none was supplied, so nothing has been retested.

## 8. How these defects could be prevented (brief W8: QA activities)

STQA1112 s.4–s.6 calls QA "not just detecting defects but preventing them" and lists shift-left, automation, clear standards and risk-based testing. Each defect group in Section 4.2 points to an activity that would most likely have stopped it earlier:

| Defect group | Escaped because | Preventive QA activity |
|---|---|---|
| Boundary rules in helpers.py (DEF-001, 006, 007, 008) | The spec docstrings state the rules, but there were no tests at the boundaries | Requirement review with worked boundary examples; unit tests at every documented limit, run on each commit |
| Server-side validation (9 defects) | Validation lives in the browser form and in some API paths only | One shared validation layer for web and API; a code-review checklist item "is every input checked on the server?"; negative API tests in CI |
| Injection and access control (DEF-005, 022, 028) | SQL built by string concatenation; the owner check is missing on one route | Secure-coding standard (parameterised queries, output escaping, ownership check on every task route); static analysis (SAST) in CI; security review of each new route |
| Configuration (DEF-018, 031) and error handling (DEF-024, 026) | The development defaults shipped as the run configuration | Release checklist (debug off, secret from the environment); global error handlers with JSON for /api |
| Session (DEF-029, 030) | The auth model is not written down per route | A documented access-control matrix (route × role); tests generated from it |
| Accessibility and layout (8 defects) | No accessibility check in the definition of done | Automated axe/HTML checks in CI plus a short manual WCAG checklist per UI change |

The project also showed what worked:
- Risk-based ordering found the Critical defects in the risks rated High at Stage 2 (R-02, R-03).
- Frozen expected results kept the oracle honest.
- The regression suite with strict xfail is ready to confirm fixes (Section 5).

Prioritised actions: [04_Recommendations.md](04_Recommendations.md).

## 9. Overall quality assessment (brief W8)

| Quality aspect | Evidence | Assessment |
|---|---|---|
| Functional correctness | 146/207 Pass; 23/25 requirements with ≥ 1 failure; core rules wrong (DEF-001, 002, 006) | **Partly adequate.** The main create / edit / complete / delete / filter flows work for a single user; several documented rules do not hold |
| Security | 2 Critical and 5 Major security-relevant Open defects (DEF-022, 028; DEF-005, 017, 018, 029, 031) | **Not adequate** for multi-user data. User isolation is broken on two paths, and sessions cannot be revoked |
| Reliability / error handling | Bad input leads to 500s and a persistent failure (DEF-017); no error handlers | **Weak.** Robust only while clients send what the browser form sends |
| Usability / accessibility | 7 WCAG AA failures; 3 of 4 hallway tasks; satisfaction 4/5 | **Fair for sighted mouse users, poor for assistive technology** |
| Compatibility | Same behaviour in 4 desktop browsers; no mobile layout (DEF-016) | **Adequate on desktop macOS only** |
| Performance | 0 errors up to 100 VUs; login knee at 50 VUs; dev server only | **Acceptable for a small team on this setup.** No target to judge against |

**Overall:** PyTodo Pro is a working prototype whose main single-user flows behave as documented. It is **not fit for release with real multi-user data** until the two Critical access-control/injection defects and the Major session, configuration and validation defects are fixed and retested. This conclusion rests on 207 executed test cases, 30 Open defects and the residual-risk analysis.

It does **not** mean that the parts which passed are free of defects. Testing can show that defects are present; it cannot show that there are none, and Section 7 lists the areas where evidence is missing.

## 10. Limitations of this evaluation

- **Platform:** one host and OS (macOS 26.5, Apple M1). The app ran on the supplied Flask development server with debug on, over plain HTTP.
- **Course-safe security only:** no active scanning, no session forging, ZAP passive scan not run. The absence of a finding is not proof of security.
- **Performance:**
  - Client and server shared one CPU; small data set (5 users × 200 tasks); one run per scenario; no documented target.
  - The cause of the ramp-down slowdown in TC-PERF-002 (Section 6.4) was not investigated.
- **Usability:** one walkthrough and one hallway participant known to the team. Screen-reader checks used VoiceOver only.
- **Structural coverage:** measured on helpers.py only.
- **Browser versions changed** between stages (Chrome 156 → 157).
- **No fixed version** was supplied, so there are no confirmation tests and no closure data. The defect lifecycle stops at Open.
- **No independent peer review** of the test designs or results.
- **Derived figures are analysis, not raw data:**
  - The root-cause grouping in Section 4.2 and the residual Likelihood values are QA team judgements, stated with their rules.
  - Defect density depends on the size measure chosen (physical lines).
