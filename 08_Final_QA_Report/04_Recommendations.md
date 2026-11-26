# Recommendations and Future Testing

| Item | Value |
|---|---|
| Document | 04_Recommendations.md – Stage 10A (brief Week 8), 2026-11-12 |
| Brief basis | Week 8 deliverable "Prioritised recommendations and future testing"; activity "Evaluate which QA activities could prevent recurrence or improve the development process" (p.5) |
| Basis | Open defects and Final Severity ([04_Defect_Log.md](../07_Test_Management/04_Defect_Log.md)), residual risks ([03_Residual_Risk.md](03_Residual_Risk.md)), Stage 5 improvements (IMP-001..008), Stage 7 security/performance recommendations ([10_Limitations_and_Recommendations.md](../05_Security_Performance/10_Limitations_and_Recommendations.md)) |

We do not fix the app (brief p.1). These recommendations are addressed to its developers and owner. Priority follows the residual risk and the Final Severity / Final Priority of the defects behind each item.

## 1. Product fixes, in priority order

### P1 – Before any use with real multi-user data (Critical / Major, High priority)

| # | Recommendation | Defects | Residual risk | Retest with |
|---|---|---|---|---|
| 1 | Check the task owner on **every** task route, including `DELETE /api/tasks/<id>` | DEF-028 (Critical) | R-02 | TC-SEC-017, TC-SEC-018 |
| 2 | Use **parameterised queries** for search; never build SQL from user text | DEF-022 (Critical) | R-03, R-10 | TC-API-045, TC-SEC-003, TC-SEC-004 |
| 3 | **Invalidate sessions server-side on logout** and add an idle timeout | DEF-029 (Major); OC-008, OC-009 | R-08 | TC-SEC-002 |
| 4 | Load `SECRET_KEY` from the environment and **turn debug off** for any shared run; return short error pages without tracebacks | DEF-031, DEF-018 (Major) | R-08 | TC-SEC-014, TC-SEC-010, TC-WEB-023 |
| 5 | **Escape task titles** on output | DEF-005 (Major) | R-03 | TC-BB-027, TC-SEC-007, AT-004 |
| 6 | **Validate the due date on the server** (YYYY-MM-DD, real date) on create and edit, web and API | DEF-017 (Major) | R-07 | TC-API-030, 031, 037, TC-WEB-007, 009, TC-SEC-015 |
| 7 | Reject a **duplicate username** at registration (unique check + DB constraint) | DEF-002 (Major) | R-04 | TC-BB-013, TC-BB-022, TC-API-015, AT-002 |
| 8 | Add the **"Due Today"** urgency branch so a task due today is not Overdue | DEF-006 (Major) | R-01, R-09 | TC-WB-004, TC-BB-044, 048, 049, 050, AT-016, AT-017 |

### P2 – Next cycle (Moderate, mostly Medium priority)

| # | Recommendation | Defects | Residual risk |
|---|---|---|---|
| 9 | **One server-side validation layer** shared by web and API: required, non-blank title on create and edit; category from the seeded list; JSON body must be an object with the right types; `done` must be a boolean | DEF-003, 019, 020, 021, 023 | R-07, R-09 |
| 10 | Accept passwords of **8 or more** characters, as documented | DEF-001 | R-05 |
| 11 | Make the 7-day window **inclusive at both ends**, as the spec says | DEF-007, DEF-008 | R-06 |
| 12 | Fix the **accessibility markup**: `<label for>`/`id` on all inputs; visible labels on the filters; names for the empty table headers and the toggle; contrast of done titles ≥ 4.5:1; navigation that reflows at 320 px; a viewport meta tag | DEF-009, 010, 011, 012, 014, 015, 016 | R-11, R-12 |
| 13 | Truncate or wrap **long titles** in the task list | DEF-004 | R-07 |

### P3 – When convenient (Minor, Low priority) and improvements

| # | Recommendation | Source |
|---|---|---|
| 14 | Add JSON **error handlers** for `/api` (404/405 as JSON; 400 for missing login fields) | DEF-024, DEF-026 |
| 15 | Reject unknown `status` filter values; require a session on `/api/categories`; trim the description the same way on web and API | DEF-025, DEF-030, DEF-027 |
| 16 | Show success messages after create/edit/delete; send `Cache-Control: no-store` on logged-in pages | IMP-001, IMP-004 (Medium) |
| 17 | Use one secondary-button style; link the dashboard counters to filtered lists; separate empty state; show the completed-this-week count; add confirm-password and show-password controls | IMP-002, 003, 005, 006, 007, 008 (Low) |
| 18 | Hardening seen in the observation checks: login rate limit, `Secure` + `SameSite` cookie over HTTPS, CSRF tokens and a POST logout, no version in the `Server` header, audit log entries that name the user | OC-007, 010, 011, 012, 017, 018; TC-SEC-006 |
| 19 | Performance: run behind a production WSGI server, cap `per_page`, plan login capacity for the cost of scrypt | 09_Performance_Results.md; OC-014 |

## 2. Process recommendations (preventing recurrence)

These follow the root-cause groups in [01_Final_QA_Report.md §4.2 and §8](01_Final_QA_Report.md) and the practices in STQA1112 s.6 ("Start Early", "Automate Repetitive Tasks", "Define Clear Standards", "Use Risk-Based Testing") and s.10–s.11 (continuous testing in CI/CD).

| # | Activity | Prevents | When |
|---|---|---|---|
| Q1 | **Requirement review with boundary examples** (8 characters, due today, exactly 7 days): agree the examples before coding | DEF-001, 006, 007, 008 | Requirements / design |
| Q2 | **Secure-coding standard and review checklist**: parameterised SQL, output escaping, owner check on every route, server-side validation of every input | DEF-005, 022, 028 and the 9 validation defects | Code review of each change |
| Q3 | **Access-control matrix** (route × logged in / owner / other user), with tests generated from it | DEF-028, 029, 030 | Design; regression |
| Q4 | **CI pipeline** running the existing unit, API and regression suites on every commit, plus static analysis (SAST) and an HTML/axe accessibility check | Regressions; DEF-022-type SQL; DEF-009..016-type markup | Every commit |
| Q5 | **Release checklist**: debug off, secret from the environment, error handlers present, HTTPS | DEF-018, 031, 024, 026 | Before each release |
| Q6 | **Definition of done** that includes a negative test (bad type, blank, out of range) for each new input, and a WCAG 2.2 AA spot check for each UI change | Validation and accessibility groups | Each feature |
| Q7 | **Documented non-functional targets** (e.g. p95 per endpoint at a stated load), so performance can be judged as Pass/Fail | NFR-04 gap (R-13 unknown) | Requirements |

## 3. Future testing

| # | What to test next | Why | How (existing assets) |
|---|---|---|---|
| F1 | **Confirmation tests and regression on a fixed version** | No fix has been verified; the defect lifecycle stops at Open | New fingerprint → `run_regression.py`; a strict-xfail XPASS moves the defect to Retest; re-run its linked TCs (01_Test_Plan §14) |
| F2 | Run the regression suite in **CI** on every change | Continuous testing (STQA1112 s.11); brief Week 9 | 39-case regression set, one command |
| F3 | **Session forging** with the known key, in a controlled setup | DEF-031 is confirmed by static review only (R-08) | Stage 7 harness; needs explicit approval |
| F4 | **Authenticated passive/active DAST** (e.g. ZAP) on a disposable copy | OC-016 not run; only 16 TC-SEC were executed | Stage 6 guard + disposable copy |
| F5 | **Structural coverage of app.py** routes | Only helpers.py was measured | pytest-cov over the Stage 6 API suite |
| F6 | **Performance on a production-like server** with agreed targets, larger data and repeated runs | Dev server, one CPU, one run each; slow ramp-down tail in TC-PERF-002 (cause not investigated) | k6 scenarios in `05_Security_Performance/perf/` |
| F7 | **Real phones/tablets, Windows and Linux browsers; NVDA/JAWS** | Emulation and VoiceOver only (R-11, R-12) | Stage 5 runbook and checklists |
| F8 | **Concurrency and data integrity** (simultaneous edits, DB locking, backup/restore) | Not covered by any stage | New API tests with parallel clients |
| F9 | **Larger usability study** (5+ participants not known to the team; a return visit for memorability) | One participant, known to the team | Stage 5 hallway protocol |
| F10 | **HTTPS deployment checks** (Secure cookie, HSTS) | App served over HTTP only (OC-011) | Observation checks OC-011/012 as test cases once targets exist |
