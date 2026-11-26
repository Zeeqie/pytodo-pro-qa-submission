# Software Test Plan – PyTodo Pro Independent QA Evaluation

| Item | Value |
|---|---|
| Document | 01_Test_Plan.md – **DRAFT 0.2 for QA/Test Lead review** (Stage 9A draft 2026-11-12; Stage 9B decisions Q1–Q18 applied 2026-11-12) |
| Project | TEB3433/TFB3433 Software Testing and Quality Assurance, group project (September 2026) |
| Test object | PyTodo Pro, folder `pytodo_pro_student` as supplied (11 files, SHA-256 fingerprint `c9037094…a3ab`) |
| Brief basis | "Project Week 7 – Formalise the test plan using evidence and experience from Weeks 1-6" (brief p.4) |
| Structure | STQA0910 s.10 "Test Plan Structure" (testing context, scope, objectives, assumptions, constraints, stakeholders, communication, risk information, approach, levels, types, techniques, entry and exit criteria, metrics, test data, environment needs, budget/schedule), grouped by the five questions on the same slide. One section uses IEEE 829 wording because the slides have no equivalent: suspension/resumption (Section 13.3). |
| Companion documents | [02_Test_Strategy.md](02_Test_Strategy.md) (general approach), [03_Execution_Status.md](03_Execution_Status.md) (status), [PyTodo_QA_Master.xlsx](PyTodo_QA_Master.xlsx) (single source of truth), [revision_log.md](revision_log.md) |

STQA0910 s.11: "strategy defines the general approach, and the plan tailors it to a project or release". This plan says *what* is tested, in what order, with which environment and under which criteria. The *how* is in the strategy, which this plan follows. Section 18 lists the places where the project departs from the brief.

This plan is written after Stages 1–8 were run (brief: "using evidence and experience from Weeks 1-6"). Wherever a section states a fact about the project, the fact comes from executed work and the source file is cited.

---

## Part 1 – Why are we testing? (objectives and risks)

### 1. Testing context

PyTodo Pro is a Flask 3.0.3 task-management web application with server-rendered pages, a JSON REST API under `/api` and an SQLite database (README.md of the app). The course supplied it as complete and working. The group acts as an **independent Software Quality Assurance team**: it evaluates the application and does not develop, fix or modify it (brief p.1, item 1). That has three consequences for planning:

- No fixed versions will be supplied. Defects are expected to remain **Open**, and exit criteria cannot require zero open defects (Section 13.2).
- The app's files are never edited. Integrity is checked by SHA-256 against the baseline (strategy Section 6).
- The expected behaviour comes from the app's documentation and the course sources, never from the code (oracle, strategy Section 4).

### 2. Objectives

The plan adopts the ten objectives of the brief (p.1). In our terms:

| # | Objective (brief p.1) | How it is met | Status 2026-11-12 |
|---|---|---|---|
| O1 | Understand the application, users, features, quality expectations | Recon, 25 requirements (REQ-01..21, NFR-01..04), 11 features | Done (Stages 1–2) |
| O2 | Identify testable requirements, quality attributes, risks, priorities | Requirements, Features, Risks sheets; risk matrix | Done; evidence per risk recorded (Risks sheet, column K); residual re-score in [03_Residual_Risk.md](../08_Final_QA_Report/03_Residual_Risk.md) (Risks columns L–Q) |
| O3 | Structured test plan and RTM | This plan; RTM sheet (25 rows, Overall Result and Risk ID(s) added in Stage 9B) | Draft 0.2 (Stage 9) |
| O4 | Black-box tests with appropriate techniques | 52 TC-BB (EP, BVA, decision table, state transition) | Done (Stage 3) |
| O5 | Selected white-box tests and coverage | 32 TC-WB on helpers.py, 100 % statement and branch coverage | Done (Stage 4) |
| O6 | Record, classify and analyse defects consistently | 31 defects; lifecycle and severity rules (Section 14) | Consolidation in Stage 9 |
| O7 | Automate selected tests, justify candidates | 23 AT tests, regression suite of 39 cases | Done (Stage 8) |
| O8 | API, UI and performance tests with tools | 75 web/API TCs, 26 GUI/ACC/CMP TCs, 6 TC-PERF (k6) | Done (Stages 5–7) |
| O9 | Metrics and risk analysis to interpret quality | Metrics sheet; residual risk | Done – [08_Final_QA_Report/](../08_Final_QA_Report/) (Stage 10A/10B) |
| O10 | Report, repository, presentation, live demo | 08_Final_QA_Report, 09_Presentation | Weeks 8–9 |

### 3. Risk information

#### 3.1 Product risks (Risks sheet, Stage 2 scores; Level = L × I: 6–9 High, 3–5 Medium)

| Risk | Summary | Level | Tested in | Confirmed by (defects) |
|---|---|---|---|---|
| R-01 | Wrong urgency labels / dashboard counts | High (9) | W1, W2 | DEF-006 |
| R-02 | Delete another user's task via API | High (9) | W4, W5 | DEF-028 |
| R-03 | Injection via search (SQL) or title (HTML/script) | High (9) | W4, W5 | DEF-005, DEF-022 |
| R-04 | Duplicate usernames | High (9) | W1, W4 | DEF-002 |
| R-05 | 8-character password rejected | High (6) | W1, W2 | DEF-001 |
| R-06 | "Completed in last 7 days" boundary | High (6) | W1, W2 | DEF-007, DEF-008 |
| R-07 | Invalid task data accepted or crashes pages | High (6) | W1, W4 | DEF-003, 004, 017, 019, 020, 021, 027 |
| R-08 | Session/configuration weaknesses | High (6) | W5 | DEF-018, 029, 031 |
| R-09 | Inconsistent completion state | Medium (4) | W1, W4 | DEF-006, DEF-023 |
| R-10 | Wrong filter/search/pagination results | Medium (4) | W1, W4 | DEF-022, DEF-025 |
| R-11 | Usability/accessibility barriers | Medium (4) | W3 | DEF-009..012, 014..016 |
| R-12 | Cross-browser inconsistency | Medium (4) | W3 | DEF-016 |
| R-13 | Slow responses under load | Medium (4) | W5 | none (6/6 TC-PERF Pass; no documented target) |
| R-14 | Categories readable without login | Medium (3) | W4, W5 | DEF-030 |

13 of 14 risks were confirmed by at least one defect. The evidence per risk (TCs, Open defects) is recorded in the Risks sheet, column K "Observed"; likelihood and impact are re-scored in [03_Residual_Risk.md](../08_Final_QA_Report/03_Residual_Risk.md) (Risks columns L–Q, Stage 10A; audit Q16).

#### 3.2 Project risks

| Risk | Effect | Mitigation | Outcome |
|---|---|---|---|
| Team of 2 instead of 4 (brief p.2) | Team of 2 instead of 4; the four suggested roles are covered by two members holding two roles each. | Roles in Section 7; scope kept to brief activities | Accepted; see limitations |
| No independent peer review | Errors in design or results not caught by a second person | Pre-merge checklists, scripted consistency checks, QA/Test Lead review of each stage | Recorded as a limitation |
| Single machine and OS (macOS 26.5, Apple M1) | Results tied to one platform | Environment recorded per stage; Windows/Linux stated as untested | Accepted |
| Browsers auto-update | Results tied to the version used that day | Versions re-read and recorded per run | Chrome 156 (Stages 5–7) → 157.0.8103.51 (Stage 8) |
| Accidental change to the app, or tests run against the live copy | Invalid results, integrity broken | Integrity script; disposable copies; run guard (strategy Section 6) | Integrity clean after every stage |
| Sensitive data in evidence (cookies, SECRET_KEY, debugger PIN, source) | Disclosure through the public repository | Redaction rules, secrets grep before merge, raw pages kept in `../tools_out/` | Clean at every merge |
| Host power management during performance runs | Invalid timings | `caffeinate`, power-state check | TC-PERF-003 run _a invalidated and re-run as _b |

---

## Part 2 – What are we testing? (scope, test basis, requirements)

### 4. Test items and features

| Test item | Identification |
|---|---|
| PyTodo Pro application | `pytodo_pro_student`, 11 files, 32,397 bytes, folder fingerprint `c90370946c94ce8a901913d1ad90c1315165b08dd2face4739e653075ba1a3ab` ([source_fingerprint.md](app_baseline/source_fingerprint.md)) |
| Runtime | Flask 3.0.3 / Werkzeug 3.1.9 development server, Python 3.12.15, started as the app README documents (`python app.py`, debug setting as supplied) |

| Feature | Name | Entry points | Requirements |
|---|---|---|---|
| F-01 | Registration | GET/POST /register; POST /api/register | REQ-01..04 |
| F-02 | Login & Logout | /login, /logout; POST /api/login | REQ-04..06 |
| F-03 | Create Task | /tasks/new; POST /api/tasks | REQ-09..11 |
| F-04 | Edit Task | /tasks/&lt;id&gt;/edit; PUT /api/tasks/&lt;id&gt; | REQ-10..12 |
| F-05 | Complete / Reopen | /tasks/&lt;id&gt;/toggle; PUT (done) | REQ-13 |
| F-06 | Delete Task | /tasks/&lt;id&gt;/delete; DELETE /api/tasks/&lt;id&gt; | REQ-08, REQ-14 |
| F-07 | View, Filter, Search, Paginate | GET /; GET /api/tasks[/&lt;id&gt;] | REQ-15..17 |
| F-08 | Urgency Classification | list, API JSON, dashboard | REQ-19 |
| F-09 | Dashboard | /dashboard; GET /api/dashboard | REQ-20, REQ-21 |
| F-10 | Categories | GET /api/categories; form select | REQ-18 |
| F-11 | Access Control & Session | all task routes | REQ-07, REQ-08 |
| – | Non-functional | security, usability/accessibility, compatibility, performance | NFR-01..04 |

### 5. Scope

**Test basis** (in oracle order, strategy Section 4): the app README and the spec docstrings in `helpers.py`, the UI text, and REQ/NFR in the workbook; the course slides for each topic (STQA06, STQA07, STQA08, STQA0910); external standards only where the slides point to them (WCAG 2.2 AA, RFC 9110, OWASP Top Ten as named in STQA08).

| In scope | Out of scope (reason) |
|---|---|
| All 11 features through the web UI and the REST API | Changing or fixing the app (brief p.1; independence) |
| Black-box functional tests (W1) | Exhaustive structural testing of app.py (brief W2: "do not attempt exhaustive structural testing") |
| White-box unit tests of the selected helpers.py units (W2) | Mobile devices and native mobile browsers (Stage 6 decision Q1); only responsive widths 375/768 px in desktop browsers |
| GUI checklist, 4 desktop browsers, 2 viewport widths, usability observations, WCAG 2.2 AA basic review (W3) | Screen readers other than VoiceOver; WCAG AAA and SCs outside the selected set (observations only) |
| Web workflows, client-server validation, REST API contract/functional/end-to-end (W4) | HTTPS / transport security (app is served over HTTP) |
| STRIDE threat table, course-safe security tests, controlled performance experiment (W5) | Uncontrolled penetration testing, active scanners, destructive payloads, session forging, opening the debugger console (brief W5; STQA08) |
| Automation of selected manual tests, regression suite (W6) | CI/CD pipeline execution (brief W9 asks only to *explain* CI fit) |
| Test planning, RTM, defect consolidation, status (W7); metrics, residual risk (W8); standards (W9) | Windows and Linux hosts (untested) |

---

## Part 3 – How will we test? (approach, levels, techniques, tools)

### 6. Approach summary

The details are in [02_Test_Strategy.md](02_Test_Strategy.md). In short:

| Level (STQA0910 s.6 pyramid) | Types | Techniques | Stage |
|---|---|---|---|
| Unit / component | Functional, structural | Basis path, statement and branch coverage, white-box BVA | 4 |
| API / integration | Functional, contract, negative, security, performance | EP, BVA, decision table, error guessing, STRIDE-driven, load/stress | 6, 7 |
| UI / end-to-end (system) | Functional, GUI, usability, accessibility, compatibility, security | EP, BVA, decision table, state transition, checklist, WCAG review, configuration matrix | 3, 5, 6, 7 |
| Regression | Re-execution of selected automated tests | Risk-based selection (STQA0910 s.7) | 8 |

**Oracle.** The expected result comes first from the app documentation and REQ/NFR, then from the course slide for the topic, then from the external standard the slide points to. The code shows *where* to test, never *what* to expect. Expected results are written before execution and frozen; any change goes through a change log with QA/Test Lead approval (strategy Sections 4–5).

**Defects.** Every failure that breaks a cited source becomes a DEF-### in the workbook with its evidence. Severity and priority follow Section 14, and so does the lifecycle (decided in Stage 9B, audit Q1). Subjective usability points become improvement suggestions (IMP-###). Checks that cannot fail become observation checks (OC-###, A-7).

#### 6.1 Tools and versions

| Purpose | Tool and version | Stage |
|---|---|---|
| Runtime of the app | Python 3.12.15 (Homebrew), Flask 3.0.3, Werkzeug 3.1.9, SQLite (Python `sqlite3`) | all |
| Version control / review | Git 2.39.5, GitHub CLI 2.102.0, GitHub pull requests | all |
| Workbook | openpyxl 3.1.5 (scripted edits), Excel-compatible `.xlsx` | all |
| Unit tests and coverage | pytest 9.2.0, pytest-cov 7.1.0 (coverage 7.17.2) | 4 |
| HTTP tests | pytest 9.2.0 + requests 2.34.2 | 6, 7, 8 |
| Browser automation | selenium 4.52.0, Chrome 157.0.8103.51 headless, chromedriver 157.0.8103.50 (Selenium Manager) | 8 |
| Performance | k6 v2.3.0 (Homebrew) | 7 |
| Accessibility | WAVE 3.3.1.0, axe DevTools 4.140.0 (axe-core 4.13.0), Chrome DevTools Accessibility pane, macOS VoiceOver (Safari) | 5 |
| Browsers (manual) | Chrome 156.0.8078.80 (baseline), Safari 26.5, Firefox 159.0.1, Edge 156.0.4314.58 | 5, 6, 7 |
| Integrity | `verify_app_integrity.py` (SHA-256, Python stdlib), `shasum` | all |

QA Python packages are pinned in [requirements-qa.txt](../requirements-qa.txt). Browser versions are re-read on each test day.

### 7. Roles and responsibilities

The brief suggests four coordinator roles for a group of four (p.2): QA/Test Lead, Test Design Coordinator, Automation/Tool Coordinator, and Defect & Metrics Coordinator. This group has two members, so each member holds two of the four roles (deviation D1, Section 18).

| Name | Student ID | Role |
|---|---|---|
| Muhammad Hazeeq Bin Aidinorazri | 22012139 | QA/Test Lead + Automation/Tool Coordinator |
| Mohd Afiq Fahmi bin Mohd Sani | 22003060 | Test Design Coordinator + Defect & Metrics Coordinator |

Decisions on oracles, frozen Expected Results, security payloads, severity ratings and merges are taken by the QA/Test Lead (named "SQA lead" in the Stage 1–8 documents) and recorded in the stage documents and [revision_log.md](revision_log.md).

### 8. Communication

| What | Channel | When |
|---|---|---|
| Stage work | One Git branch per stage, one pull request per stage with a summary (counts, defects, limitations) | End of each stage |
| Decisions (oracle, assumptions A-1..A-7, Q-lists) | Stage recon/scope documents; [revision_log.md](revision_log.md) | When taken |
| Changes to earlier artefacts | revision_log.md row: date, artefact, change, triggering evidence | Every change |
| Status | Metrics sheet; [03_Execution_Status.md](03_Execution_Status.md) | After each stage |

---

## Part 4 – When and with what? (schedule, resources, environments, data)

### 9. Schedule

Course weeks follow the brief. Stages are the project's working units; dates are those of the actual work (git history).

| Brief week | Topic | Stage | Work dates | Merged (PR) |
|---|---|---|---|---|
| – | Setup, integrity baseline, recon | 1 | 2026-11-04 | #1 (77ff3e1) |
| Week 1 (part) | Application analysis: requirements, features, risks, workbook | 2 | 2026-11-04 | #2 (21b01ee) |
| Week 1 | Black-box testing | 3 | 2026-11-04/05 | #3 (4c78b9b) |
| Week 2 | White-box testing and coverage | 4 | 2026-11-06/07 | #4 (563f7e3) |
| Week 3 | GUI, compatibility, usability, accessibility | 5 | 2026-11-07/08 | #5 (8f0cfe6) |
| Week 4 | Web and API testing | 6 | 2026-11-08/09 | #6 (674d567) |
| Week 5 | Security and performance | 7 | 2026-11-09/11 | #7 (e613af9) |
| Week 6 | Automation and regression | 8 | 2026-11-12 | #8 (4202fd2) |
| Week 7 | Test planning, traceability, defect management | 9 | 2026-11-12 – | planned |
| Week 8 | SQA, metrics, final quality evaluation | 10 | done (branch stage-10-final-qa) | – |
| Week 9 (course week 12) | Standards integration, final presentation, live demo | 11 | planned | – |
| Deadline | End of course Week 12 (brief p.1) | | | |

The stages ran in a compressed calendar, earlier than the course weeks. Week 7 asks for the plan to be formalised from the experience of Weeks 1–6, and this document does that.

### 10. Environment needs

| Item | Value |
|---|---|
| Host | Apple M1, 8 cores, 8 GB RAM, macOS 26.5 (build 25F71), arm64 ([environment_record.md](environment/environment_record.md)) |
| App location | Live copy `../pytodo-pro` (sibling folder, never edited); **disposable copies** for every run that writes data (Stages 6–8): `../tools_out/stage6`, `stage7`, `stage8_app` |
| Start | `python app.py` inside the copy, as the app README documents; debug setting as supplied; http://127.0.0.1:5000 |
| Database | Fresh SQLite file per run (copy has no `pytodo_pro.db` before start) |
| Network | localhost only; first Selenium run needs network for the driver download |
| Isolation | One scenario at a time; performance runs on AC power under `caffeinate` |
| Evidence storage | `<stage>/evidence/`, `<stage>/results/` in the repo; raw debugger pages and server logs in `../tools_out/` (outside the repo) |

### 11. Test data

| Data | Source / rule | Stage |
|---|---|---|
| Accounts | Created per test or session (e.g. `qa_alice`, `qa_pw8`); no pre-seeded user exists | all |
| BVA/EP values | Derived from REQ-02/03 (username 3–20, password ≥ 8), REQ-11 (YYYY-MM-DD), REQ-19 (today ±1, ±2, +3) | 3, 4, 6 |
| Seed tasks for GUI/ACC | Runbook S0 (6 tasks across urgency states) | 5 |
| Request data | [04_Web_API/02_Request_Test_Data.md](../04_Web_API/02_Request_Test_Data.md) | 6 |
| Security payloads | Classes P1–P7, approved by the QA/Test Lead, mirrored byte-exact into `tests/payloads.json`; P3 rejected; P7 bodies never stored | 7 |
| Performance seed | 5 users × 200 tasks, valid ISO dates, ~20 % done (`perf/seed_data.py`) | 7 |
| Fixed clock | today = 2026-11-05 for white-box date logic (U1) | 4 |
| Privacy | No real personal data; passwords in evidence only for throw-away accounts; hallway participant anonymised (P1) | all |

---

## Part 5 – How will we know we are done? (entry/exit criteria, metrics, reporting)

### 12. Entry criteria (STQA0910 s.11: "availability of resources, tools, environments, test data … test basis, and acceptable initial quality such as passing smoke tests")

| # | Criterion | Applies to |
|---|---|---|
| EN-1 | Previous stage merged into `main`; new stage branch created from `main` | every stage |
| EN-2 | App integrity: `verify_app_integrity.py verify` reports MODIFIED 0, DELETED 0 (NEW only runtime files) | every stage |
| EN-3 | Test basis cited and expected results written **before** execution, then frozen | every execution |
| EN-4 | Tools installed at the recorded versions; browser versions read on the day | every execution |
| EN-5 | Disposable copy verified by hash and started with a fresh database; run guard passes (refuses the live app) | Stages 6–8 |
| EN-6 | Smoke test passes: Stage 1 [smoke_check.md](environment/smoke_check.md); TC-WEB-001 (A-5) before web/API runs | Stages 1, 6–8 |
| EN-7 | Test data / payloads approved (security P1–P7 by the QA/Test Lead) | Stage 7 |

### 13. Exit criteria (STQA0910 s.11: "achieved coverage, unresolved defect levels, failed test counts, binary completion rules, or … accepted … constraints when stakeholders accept the residual risk")

#### 13.1 Per stage

| # | Criterion | Met so far |
|---|---|---|
| EX-1 | All planned TCs of the stage executed (Not Run = 0) or Blocked with a stated reason | Yes – 207/207 executed, 0 Blocked |
| EX-2 | Every Fail linked to a DEF-### and every executed TC has evidence on disk | Yes – 61/61 Fail linked; 487 evidence references resolve (audit TC-4) |
| EX-3 | RTM, Metrics and revision log updated | Yes; the Metrics Stage 6 block was fixed in Stage 9B and now counts by Stage Found (audit CNT-3) |
| EX-4 | App integrity clean after the stage | Yes – after every stage |
| EX-5 | Pre-merge checks: secrets grep clean, evidence redacted, no app source in the repo | Yes – PRs #5–#8 |

#### 13.2 Project (end of Week 8)

| # | Criterion | Status 2026-11-12 |
|---|---|---|
| EX-6 | Requirement coverage: every REQ/NFR has ≥ 1 executed TC | 25/25 |
| EX-7 | Structural coverage of the selected units: 100 % statement and branch on `helpers.py` | 31/31 statements, 18/18 branches |
| EX-8 | Regression suite: 0 Fail, 0 XPASS, 0 Error over 3 consecutive runs (known Open defects as strict xfail) | Met (reg1–3: 9 Pass, 30 XFAIL each) |
| EX-9 | Every defect has a status from the agreed lifecycle, and every Open defect has a severity and priority from Section 14 | Met – Open 30 (30/30 rated, with Final Severity/Priority), Rejected 1; lifecycle in Section 14 and the workbook README (audit Q1) |
| EX-10 | **No requirement to close defects.** The evaluation exits with the Open defects accepted as residual risk and stated in the final report (independent QA team, no fixes supplied) | – |
| EX-11 | Residual risks and untested areas listed (brief W8) | Met – [03_Residual_Risk.md](../08_Final_QA_Report/03_Residual_Risk.md) §2–§4 |

#### 13.3 Suspension and resumption (IEEE 829 wording as a fallback – STQA0910 has no equivalent; audit Q17)

| Suspend when | Resume when |
|---|---|
| Integrity check shows MODIFIED or DELETED files | App folder restored from `inputs/pytodo_pro_student` and verified |
| Run guard fails, or a run hits the live app | New disposable copy verified; run repeated from the start |
| Smoke test TC-WEB-001 fails (A-5): dependent tests would be Blocked (A-6) | Smoke test passes on a fresh copy |
| Host state invalidates measurements (sleep, low-power mode, other heavy load) | Condition removed; run repeated with a new suffix (e.g. `_b`); invalid run kept and marked |
| Sensitive data (cookie value, SECRET_KEY, PIN, P7 body) appears in a file meant for the repo | Removed or redacted; history checked before push |
| Tool or browser version changes mid-run | Run repeated on one version; both versions recorded |

### 14. Severity and priority definitions

From the workbook README (rows 16–19), the Stage 5 accessibility rule R10 ([05_Accessibility_Review.md:91](../03_Special_Testing/05_Accessibility_Review.md)) and STQA0910 s.14 ("Severity reflects the degree of impact on stakeholders or requirements, while priority reflects the urgency of fixing it"). The security column records how the Stage 7 ratings were put on this scale for the Final Severity in Stage 9B (audit P3, Q3).

| Severity | Definition | Functional example | Accessibility (R10) | Security (Stage 7 ratings, Q3) |
|---|---|---|---|---|
| Critical | Security breach, data loss, or crash blocking core use | – | – | Cross-user read/change/delete shown (DEF-028; DEF-022 Final) |
| Major | Core function wrong, no reasonable workaround | Duplicate username accepted, account unusable (DEF-002) | Keyboard blocker or trap (SC 2.1.1, 2.1.2) | Weakness confirmed, no breach demonstrated (DEF-029, DEF-031; DEF-005, DEF-017, DEF-018 Final) |
| Moderate | Wrong result or misleading information, with a workaround | 8-character password refused (DEF-001) | Level A failure not blocking a task; any AA failure | – |
| Minor | Cosmetic or wording issue | 404/405 as HTML instead of JSON (DEF-024) | Cosmetic | Low-impact exposure (DEF-030) |

| Priority | Definition | Typical |
|---|---|---|
| High | Fix before release | Critical/Major; Moderate with security impact or on a common path |
| Medium | Fix in the next cycle | Moderate |
| Low | Fix when convenient | Minor; Moderate at a rare boundary (DEF-007/008) |

**Defect status / lifecycle** (decided in Stage 9B, audit P1-A / Q1; brief p.6 + STQA0910 s.13; same text in the workbook README):

| Status | Meaning in this project | Allowed next |
|---|---|---|
| New | Logged from a failed TC, not yet triaged | Confirmed, Rejected, Duplicate |
| Confirmed | Reproduced at least twice with evidence; severity and priority set | Open, Deferred, Duplicate |
| Open | Reported to the stakeholder in a merged stage report and waiting to be fixed (s.13 "waiting to be fixed") | Retest, Deferred |
| Retest | A fixed version (new app fingerprint) supplied, or a strict-xfail test XPASSed; confirmation test pending | Closed, Open ("Reopened") |
| Closed | Confirmation test passed on the fixed version and regression shows no side effect (s.7) | – (final) |
| Rejected | Not a defect against a cited source; reason recorded; no severity/priority | – (final) |
| Duplicate | Same failure as an existing DEF, named in Related Defect(s) | – (final) |
| Deferred | Real issue knowingly not pursued in this evaluation; reason and QA/Test Lead decision recorded | Open |

Mapping to the 13 states of STQA0910 s.13: Assigned and Fixed are developer-side and not used (we never fix the app, brief p.1); Pending Retest = Retest; Verified = Closed; Not A Bug = Rejected; Reopened is the Retest → Open transition, not a resting state. Confirmed is the brief's value, used as our triage step between New and Open. Current data: 30 Open, 1 Rejected (DEF-013). The regression plugin applies strict xfail only while Status is exactly `Open` (`06_Automation_Regression/aut_plugin.py:44-45`), so a fixed defect is flagged by an XPASS and moved to Retest.

**Final severity / priority** (Stage 9B, audit P2-A / Q3): Severity and Priority stay as recorded when the defect was found (D11). Defects columns S–U add Final Severity, Final Priority and Final Rating Basis = the higher of the recorded value and a later rating on this scale. Only DEF-022 changes (Moderate → **Critical**/High, TC-SEC-004). DEF-005, DEF-017 and DEF-018 stay Major/High, and the Stage 7 wording ("High", "Availability / DoS") is put on this scale as Major.

### 15. Metrics and reporting

| Metric | Definition | Where |
|---|---|---|
| Planned / executed / passed / failed / blocked / not run | Counts over TestCases Status; Executed = Pass + Fail | Metrics sheet |
| Execution rate, pass rate, fail rate | Executed / Planned; Pass / Executed; Fail / Executed | Metrics sheet |
| Defects by severity (recorded and Final), priority, status, stage found, feature | Counts over Defects | Metrics sheet (by stage, status and Final severity since Stage 9B); by feature: [02_Metrics.md §2.2](../08_Final_QA_Report/02_Metrics.md) |
| Requirement coverage | REQ/NFR rows with ≥ 1 executed TC | RTM |
| Structural coverage | Statement and branch % of the selected units | 02_White_Box_Coverage results |
| Automation | AT count, pass/xfail per run, runtime, manual-to-automated mapping | Automation sheet |
| Performance | p90/p95/max response time, throughput, error rate per step | 05_Security_Performance/09 |

Reporting: per-stage PR summary → [03_Execution_Status.md](03_Execution_Status.md) (Week 7) → final QA report (Week 8).

---

## 16. Deliverables

| Brief week | Deliverable | Location |
|---|---|---|
| 1 | Overview and feature inventory; scope/risk matrix; black-box cases; test data and technique justification; evidence and initial defects | [01_Black_Box/](../01_Black_Box/) |
| 2 | Unit selection; control-flow analysis; white-box cases; unit tests; coverage report | [02_White_Box_Coverage/](../02_White_Box_Coverage/) |
| 3 | GUI checklist/results; compatibility matrix; usability observations; accessibility findings; defects and improvements | [03_Special_Testing/](../03_Special_Testing/) |
| 4 | Web scenarios; API suite; request data; expected vs actual; evidence and defects | [04_Web_API/](../04_Web_API/) |
| 5 | STRIDE table; security cases and findings; performance objective, workload, results; limitations | [05_Security_Performance/](../05_Security_Performance/) |
| 6 | Automation candidates; scripts; manual-to-automated traceability; logs; regression suite and reflection | [06_Automation_Regression/](../06_Automation_Regression/) |
| 7 | **Test plan** (this), **test strategy**, **updated RTM**, **master test-case repository**, **consolidated defect log**, **execution/regression status** | [07_Test_Management/](.) – plan, strategy, status here; RTM, TestCases, Defects in the workbook |
| 8 | Final integrated QA report; metrics tables/charts; residual risk; findings and limitations; recommendations | [08_Final_QA_Report/](../08_Final_QA_Report/) |
| 9 | ISO/IEC 25010, CI/CD, Agile/DevOps contextualisation; slides; demo | [08_Final_QA_Report/](../08_Final_QA_Report/), [09_Presentation/](../09_Presentation/) |

## 17. Limitations

- One host, one OS (macOS 26.5, Apple M1). Windows and Linux are untested, and mobile devices are out of scope.
- Flask development server with debug on as supplied. Client and server share the CPU, so performance results are relative and there are no documented targets (NFR-04).
- Course-safe security testing only. The absence of a finding is not proof of security.
- Accessibility covers a selected WCAG 2.2 AA set with one screen reader (VoiceOver).
- Browser versions changed between stages (Chrome 156 → 157).
- No independent peer review of designs or results.
- The plan is formalised after execution, as the brief's Week 7 asks. The entry and exit criteria here are those applied in Stages 3–8, written down in one place.

## 18. Deviations from the brief (STQA0910 s.10: a plan "demonstrates alignment … or explains deviations")

| # | Brief | Project | Reason / effect |
|---|---|---|---|
| D1 | Groups of four; four suggested roles (p.2) | Team of 2 instead of 4; the four suggested roles are covered by two members holding two roles each. | Group size as formed (Section 7) |
| D2 | Test Case Template has 12 fields (p.5) | All 12, plus Req ID(s), Risk ID, Executed On, Executed By | Traceability (STQA0910 s.12) |
| D3 | Defect Status "Open / Confirmed / Retest / Closed as applicable" (p.6) | Eight-state lifecycle: the brief's four plus New, Rejected, Duplicate and Deferred from STQA0910 s.13 (Section 14). Used: Open 30, Rejected 1 | DEF-013 was outside the oracle; Confirmed kept as a triage step; decided in Stage 9B (audit Q1) |
| D4 | Usability recorded via TC-USA in the README convention | Usability recorded as UO-### observations and IMP-### improvements, not test cases (R7) | Usability findings are mostly subjective; A-7 |

## 19. Approvals

| Role | Decision | Date |
|---|---|---|
| QA/Test Lead (author) | Draft 0.1 submitted for review; Draft 0.2 with Stage 9B decisions | 2026-11-12 |
| QA/Test Lead (decisions) | Decisions Q1–Q18 given (Stage 9B); approval of the plan as a whole pending | 2026-11-12 |
