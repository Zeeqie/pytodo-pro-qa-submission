# Test Strategy – PyTodo Pro Independent QA Evaluation

| Item | Value |
|---|---|
| Document | 02_Test_Strategy.md – **DRAFT 0.2 for QA/Test Lead review** (Stage 9A draft 2026-11-12; Stage 9B decisions applied 2026-11-12) |
| Brief basis | Week 7 deliverable "Test Strategy" (brief p.4) |
| Role of this document | STQA0910 s.11: "A test strategy is broader and more stable … strategy answers questions like 'What is our general approach to automation, test levels, risk handling, and environments across projects?'" The project-specific schedule, scope, criteria and roles are in [01_Test_Plan.md](01_Test_Plan.md). |
| Source of rules | Decisions already taken and applied in Stages 1–8 (cited per rule). This document collects them. The only new rules are the defect lifecycle, Final Severity and the Risk ID 'N/A' marker, decided in Stage 9B (audit Q1, Q3, Q6). |

---

## 1. Principles

1. **Independence.** We evaluate PyTodo Pro and never modify, fix or copy its source into the repository (brief p.1; README "Independence statement").
2. **Evidence first.** Actual Result, Status and Evidence are written only from real execution. Nothing is fabricated (workbook README row 7).
3. **Documentation is the oracle, not code.** Code shows where to test and never what to expect (Section 4).
4. **Risk-based.** Test effort and regression selection follow the risk register (R-01..R-14) and the defects found (STQA0910 s.7, s.12).
5. **One source of truth.** The workbook holds every ID, status and count, and documents are readable views of it. When they disagree, the workbook wins and the document is corrected through [revision_log.md](revision_log.md) ([07_Test_Management/README.md](README.md)).
6. **Tools support design, they do not replace it** (brief learning outcome "Use testing tools without allowing the tool to replace sound test design").

## 2. Test levels and types per stage

STQA0910 s.6 pyramid: "Lower layers contain small, isolated, fast tests … Top layer contains slower, more complex end-to-end tests"; "More unit tests, fewer UI tests".

| Stage (brief week) | Level | Test types | Execution | TCs |
|---|---|---|---|---|
| 3 (W1) | System, through the UI | Functional black-box | Manual, Chrome | 52 TC-BB |
| 4 (W2) | Unit (`helpers.py`) | Structural white-box, functional at unit level | Automated: pytest + pytest-cov | 32 TC-WB |
| 5 (W3) | System, through the UI | GUI, compatibility/configuration, accessibility; usability as observations (UO/IMP) | Manual; WAVE, axe, VoiceOver | 11 TC-GUI, 9 TC-ACC, 6 TC-CMP |
| 6 (W4) | API/integration and system | Web workflows, client-server validation, API contract/functional/end-to-end, UI vs API comparison | Automated: pytest + requests (70); manual browser (5) | 25 TC-WEB, 50 TC-API |
| 7 (W5) | API/integration and system | Security (STRIDE-derived), performance (baseline, load, stress) | Automated: pytest (14), k6 (6); manual (2) | 16 TC-SEC, 6 TC-PERF |
| 8 (W6) | All three layers | Regression; automation of selected manual TCs | pytest + requests (19), Selenium (4) | 23 AT (traced to TCs, not counted as TCs) |

Observation checks (OC-001..018) and usability observations (UO-001..019, IMP-001..008) are recorded but are not test cases, and they are not counted in the metrics (A-7, R7).

## 3. Techniques, with project examples

| Technique | Where | Example from this project |
|---|---|---|
| Equivalence partitioning | W1, W4, W5 | TC-BB-008 invalid username characters; TC-API-030 invalid date format |
| Boundary value analysis | W1, W2, W4 | TC-BB-002..007 username 2/3/4/19/20/21; TC-BB-010..012 password 7/8/9 (found DEF-001); TC-BB-043..047 due date D-1..D+3 |
| Decision table | W1, W4 | TC-BB-016..018 login rules 1–3; TC-BB-041 / TC-API-022 category × status × search |
| State transition | W1, W4 | TC-BB-032..034 Open ↔ Done, Overdue → Done; TC-BB-048 urgency life cycle (found DEF-006) |
| Basis path, statement, branch coverage | W2 | TC-WB-001..008 `compute_urgency` (U1) basis paths P1–P5 plus white-box BVA; 4 units, 100 % statement 31/31, branch 18/18 |
| Checklist walkthrough | W3 | TC-GUI-001..011: one STQA06 checklist item per TC, checked on every screen |
| Configuration / compatibility matrix | W3 | TC-CMP-001..004 sanity flow in 4 browsers; TC-CMP-005/006 375/768 px (found DEF-016) |
| Standards review (WCAG 2.2 AA) | W3 | TC-ACC-001 tool scan; TC-ACC-007 VoiceOver names (found DEF-010, 014) |
| Contract testing | W4 | TC-API-001..010 documented request/response bodies and status codes |
| Client-server validation, UI vs API comparison | W4 | TC-WEB-002 (browser half) vs TC-WEB-005 (form route sent directly) vs TC-API-014 (API) |
| Error guessing | W4, W5 | TC-API-018 JSON that is not an object (found DEF-021); TC-SEC-015 one bad due date (DEF-017) |
| End-to-end workflow | W4 | TC-API-047..050 full task life cycle |
| STRIDE-derived security tests | W5 | TC-SEC-004 (T, P2 payload, found the DEF-022 SQL injection); TC-SEC-017 (E, found DEF-028) |
| Static review | W5 | TC-SEC-014 hard-coded SECRET_KEY (DEF-031) |
| Load / stress testing | W5 | TC-PERF-002..005: 1/5/10/25/50 VU steps; TC-PERF-006 0→100 VU stress + recovery |
| Exploratory / hallway test | W3 | Hallway test P1; usability observations UO-001..019 |

Technique choice follows the nature and risk of each feature (brief learning outcome): BVA wherever a documented limit exists (REQ-02, 03, 11, 19, 21); decision tables wherever two or more conditions combine (login, filters); state transition for task status and urgency; STRIDE for the High security risks R-02, R-03, R-08.

## 4. Oracle policy

### 4.1 Citation order

| Stage | Order of sources for Expected Results |
|---|---|
| 3–4 | App README and UI text, `helpers.py` spec docstrings (accepted as app documentation since Stage 2), REQ-## → the brief. Spec beats code (workbook README row 8: "when the documented spec and the code disagree, the expected result comes from the spec"). |
| 5 | App spec / NFR-02, NFR-03 → WCAG 2.2 AA success criteria (A-2) → brief W3 / STQA06 checklist wording |
| 6 (A-4) | 1. App documentation (README, spec docstrings, REQ/NFR) → 2. STQA07 (e.g. s.13 status codes, s.10 "Never trust client input") → 3. RFC 9110, only where 1 and 2 are silent ([04_Web_API/01_Scope_and_Approach.md §3](../04_Web_API/01_Scope_and_Approach.md)) |
| 7 | README / REQ / NFR → STQA08 (quoted, s.N) → OWASP Top Ten as named in STQA08 s.6 ([05_Security_Performance/02_Scope_and_Approach.md §4](../05_Security_Performance/02_Scope_and_Approach.md)) |
| 8 | No new oracle: automated tests reuse the frozen manual Expected Results (each AT docstring carries the original TC ID and ER) |

Expected Results cite their source in abbreviated form: `README.md:N`, `REQ-##`, `STQA07 s.N`, `RFC 9110 §N`, `TC-BB-###` (an earlier TC with the same rule), `A-#`, `G#`.

### 4.2 Classification rules

| Rule | Content | Source |
|---|---|---|
| A-4 | A **5xx caused by client input** (or by load) → defect. Input accepted against a documented rule → defect. An **unusual but valid** status (e.g. 200 on deleting a missing task) → observation or IMP, unless a cited source says otherwise. Existing defects are linked, not duplicated. | Stage 6 decision 2026-11-08 |
| A-7 | A TC needs at least one hard assertion with a cited source. A check without one becomes an **observation check OC-###**: it records, has no Pass/Fail and is not counted in the metrics (e.g. TC-SEC-008/009 → OC-017/018). | QA/Test Lead decision 2026-11-09 |
| A-6 | A test whose **setup** fails is **Blocked**, not Fail. Steps that are part of the check never use the setup helper. | Stage 6 |
| Usability | A subjective usability point → IMP-### (not a defect). A failure against a cited source (spec, NFR, WCAG SC, STQA06 item) → DEF-###. | Stage 5 scope |
| Gaps | Where all sources are silent, an oracle-gap decision G# is recorded before execution (G1–G12, Stage 6) | Stage 6 |

### 4.3 Assumptions register

| ID | Assumption | Stage |
|---|---|---|
| A-1 | "Completed within the last N days" includes a task completed 0 seconds ago | 4 |
| A-2 | WCAG 2.2 Level AA is the accessibility oracle | 5 |
| A-3 | Baseline = Chrome 156, desktop, 100 % zoom; a browser difference is a defect only if function or layout breaks | 5 |
| A-4 | Stage 6 oracle order and classification (4.1, 4.2) | 6 |
| A-5 | One session cookie authenticates both web and API (checked by smoke test TC-WEB-001) | 6 |
| A-6 | Setup failure → Blocked | 6 |
| A-7 | Unfailable check → observation check OC-### | 6 |

## 5. Frozen Expected Results and change control

- Expected Results are written **before** execution (brief template: "Expected behaviour defined before execution").
- From the end of design (Stage 6A step 3, Stage 7B) they are **frozen**. Any change needs QA/Test Lead approval and an entry in the stage change log ([04_Web_API/04_Change_Log.md](../04_Web_API/04_Change_Log.md), [05_Security_Performance/03_Change_Log.md](../05_Security_Performance/03_Change_Log.md), [06_Automation_Regression/01_Change_Log.md](../06_Automation_Regression/01_Change_Log.md)).
- A **test bug** is fixed in test code only and logged. App behaviour is never "fixed" by editing an expected value.
- Retired IDs are not reused or renumbered after execution (TC-SEC-008/009; DEF-013 kept so DEF-014..016 keep their numbers).
- Changes to artefacts of earlier stages are logged in [revision_log.md](revision_log.md) with the evidence that triggered them (brief p.1 item 4: "Earlier artefacts may be revised when later testing reveals new information").

## 6. Environment, integrity and disposable copies

| Rule | Detail | Source |
|---|---|---|
| Baseline | SHA-256 manifest of the 11 supplied files taken before any setup | [app_baseline/](app_baseline/) |
| Integrity check | `python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify` must report MODIFIED 0, DELETED 0; NEW only runtime files (`pytodo_pro.db`, `__pycache__/`); run at the start and end of every stage | README "Independence statement" |
| Read-only imports | White-box tests import `helpers.py` read-only; new runs use `python -B` so no bytecode is written | Stage 4, 00_Recon_Automation.md:29 |
| Disposable copy | Every run that writes data (Stages 6–8) uses a fresh copy (`../tools_out/stage6`, `stage7`, `stage8_app`), verified against the manifest, with **no database** before start | Stage 6 decision Q3 |
| Start as documented | `python app.py` inside the copy, debug setting as supplied, never changed | Stage 6, D7 |
| Run guard | pytest guard refuses to send the first request unless port 5000 is served from the verified copy with an empty database | `04_Web_API/tests/conftest.py`, reused by Stages 7–8 |
| One run, one copy | A second run needs a new copy; the guard refuses a database that already has users or tasks | Stage 6 §8 |
| Host state | Performance runs on AC power under `caffeinate`, one scenario at a time; an invalidated run is kept and re-run with a new suffix | Stage 7 (TC-PERF-003 _a → _b) |
| Versions | Tools pinned in `requirements-qa.txt`; browser versions read on the day and stored with the results (`browser_versions.txt`) | all |

## 7. Evidence rules

| Rule | Detail |
|---|---|
| Naming | `EV_<TC-ID>_<YYYY-MM-DD>[_<letter>].<ext>`; session shots `EV_S<n>_<screen>_<date>.png`; observation checks `EV_OC-###_…` |
| Location | `<stage>/evidence/` and `<stage>/results/` (JUnit XML, console output, coverage JSON/XML) in the repo |
| One reference per executed TC | The TestCases Evidence cell names the files; every name must resolve (audit TC-4: 487/487) |
| Kept outside the repo | Raw Werkzeug debug pages, raw server logs, HTML coverage report (contains app source) → `../tools_out/` only (Stage 6 decision Q8) |
| Redaction | Session cookie values replaced (flags kept); SECRET_KEY and debugger PIN blacked out; P7 response bodies never written (status/headers/byte count only); app source lines and paths redacted in screenshots |
| Never | The interactive debugger console is never opened. No real personal data is used, and passwords appear only for throw-away accounts. |
| Pre-merge | Secrets grep over all text files and the workbook; each manual PNG has exactly one (redacted) blob in history |

## 8. Automation and regression approach

| Topic | Approach | Source |
|---|---|---|
| What to automate | Brief W6 criteria: repetition, stability, criticality, regression value, each scored 1–3 (STQA0910 s.5–s.7), plus a feasibility gate. Automate if feasible, **≥ 10/12** and not already covered by an existing automated test. | [02_Automation_Report.md](../06_Automation_Regression/02_Automation_Report.md), decision Q1 |
| What stays manual | "highly exploratory, visually subjective, rapidly changing, or performed only once" (STQA0910 s.6): visual layout, contrast, wording, screen-reader output, other browsers → 26 TCs stay manual | Stage 8 |
| Which level | HTTP level (pytest + requests) unless real browser behaviour is the point of the check; Selenium for 4 tests only (STQA0910 s.6 "More unit tests, fewer UI tests"; s.8 Selenium "slower and more fragile") | Stage 8 |
| Traceability | Every AT docstring carries its original TC ID and frozen ER; Automation sheet maps AT → TC → REQ → DEF with result per run and runtime | Automation sheet |
| Regression set | 18 AT + 21 referenced Stage 4/6/7 tests (smoke + one per open-defect area) = 39 cases, covering 25 of 30 Open defects (DEF-004, 009, 012, 015, 031 manual only). STQA0910 s.7: emphasise "high-risk areas, frequently changed features, critical business workflows, and interfaces with strong dependency chains". | `regression_manifest.txt` |
| Known defects | Strict xfail (`strict=True, raises=AssertionError`) from `known_defects.json`, applied **only while the defect's Status is `Open`** (`aut_plugin.py:44-45`). Known defects show as XFAIL; a new failure fails the run; a fixed defect XPASSes and fails the run strictly → "update DEF-xxx to Retest". | Stage 8 |
| Run discipline | One command (`run_regression.py --mode regression --run <label>`), fresh copy per run, 3 consecutive runs to check flakiness | Stage 8 |
| CI | Not executed (the app is a sibling folder, not in the repo); how the suite would fit CI/CD is a Week 9 topic | Stage 8 Q11 |

## 9. Defect management approach

STQA0910 s.13: "Defect management is a process in which defects are reported, evaluated, resolved, and finally closed … a defect is not just a bug note; it is a managed workflow item with visibility, accountability, and closure criteria."

| Step | Rule |
|---|---|
| Raise | A Fail against a cited source → DEF-### in the Defects sheet with all brief template fields (p.5–6), linked TC(s), requirement and risk IDs, Stage Found, evidence. One primary DEF per failing TC; several (primary first) only where one check found separate defects (audit Q11). Recon leads (L1–L39) are **not** defects until a TC confirms them. |
| No duplicates | An existing defect seen again is linked, and its row gets a dated note with the new environment and evidence. Severity is not changed silently. Same-root-cause defects are cross-linked in Related Defect(s). |
| Rate | Severity and priority from the scale in [01_Test_Plan.md §14](01_Test_Plan.md): impact vs urgency (STQA0910 s.14). Accessibility follows R10. |
| Re-rate | A later stage that changes the view of a defect records it **without overwriting** the earlier value: dated note in the row, table in the stage results, revision-log entry (D11). A Final Severity / Final Priority pair (Defects columns S–U) takes the higher of the two ratings and states its basis; Metrics counts both (Stage 9B, audit P2-A / Q3). |
| Status | Lifecycle New → Confirmed → Open → Retest → Closed, side paths Rejected / Duplicate / Deferred, Reopened as Retest → Open (Stage 9B, audit P1-A / Q1, from brief p.6 and STQA0910 s.13; definitions in the workbook README and [01_Test_Plan.md §14](01_Test_Plan.md)). As an independent team we stop at Open unless a fixed version is supplied. |
| Reject | A report that does not fail a cited source is Rejected with its reason; severity and priority are left empty; the ID is kept (DEF-013). |
| Report | Defect reports serve "immediate correction and long-term learning" (STQA0910 s.13): each stage summarises new and re-confirmed defects; [04_Defect_Log.md](04_Defect_Log.md) is the consolidated log, generated from the workbook (audit Q14); the final report analyses them by severity, feature and stage (Week 8). |
| Verify | If a fixed version were supplied: new fingerprint → strict-xfail XPASS flags the defect → Retest → linked TCs re-run → Closed or back to Open → regression suite re-run (STQA0910 s.7). |

## 10. Risk handling

- The Stage 2 risk register (R-01..R-14, L × I) drives the technique plan and the order of work. Seven of the eight High risks have TCs from two or more test families (e.g. R-07: BB, WB, WEB, API, SEC); R-06 is covered at unit level only (TC-WB-023..032).
- Each TC and defect carries its Risk ID(s), or `N/A` where no row of the risk register applies (Stage 9B, audit Q6). The RTM shows the Risk ID(s) per requirement (STQA0910 s.12) and the Risks sheet records the observed evidence per risk (column K).
- Recon leads (code-reading hints) direct *where* to test. They are confirmed or dropped by tests and never become expected results.
- The regression suite is selected by risk and open-defect area (Section 8).
- Residual risk is assessed from the test results and open defects by risk (STQA0910 s.12): [03_Residual_Risk.md](../08_Final_QA_Report/03_Residual_Risk.md).
