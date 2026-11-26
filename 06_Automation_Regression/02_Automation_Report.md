# Automation Report – Test Automation and Regression (Stage 8)

Brief "Project Week 6 - Test Automation and Regression" deliverables: automation candidate justification, automated scripts, manual-to-automated traceability, execution report/logs, regression suite and automation reflection. Runs on 2026-11-12, each on a fresh hash-checked disposable copy of the app (Stage 6 guard). Expected Results are the frozen manual ones; no new oracle.

## 1. Summary

| Item | Result |
|---|---|
| Manual TCs reviewed | 85 (Stages 3, 5, 6, 7) |
| Mapping | **19 automated** · **28 covered** by an existing automated Stage 6/7 test · **12 suitable, deferred** · **26 keep manual** |
| AT tests | **23** = 19 automated manual TCs (AT-001..019) + 4 HTTP proxy checks (AT-020..023); 19 pytest+requests, 4 Selenium |
| Full AT run | **13 Pass, 10 XFAIL** (known open defects), 0 Fail, 0 XPASS, 0 Error – 27.4 s wall |
| Regression runs 1–3 | 39 cases each: **9 Pass, 30 XFAIL**, 0 Fail, 0 XPASS, 0 Error – 16.8 s / 21.0 s / 17.8 s wall |
| Flakiness | **none** – identical outcome and identical xfail assertion text for all 39 cases in all 3 runs |
| Test bugs found | 0 |
| Time | 19 automated TCs: ≈ 26 s automated vs **≈ 81–92 min manual (estimate)** |

## 2. Candidate justification

Criteria from the brief ("repetition, stability, criticality and regression value"), scored 1–3 with wording from STQA0910 s.5–s.7, plus a feasibility gate (STQA0910 s.6: "Tests that are highly exploratory, visually subjective, rapidly changing, or performed only once may be better done manually"). Full scoring of all 85 manual TCs: [00_Recon_Automation.md](00_Recon_Automation.md) Section 2; final mapping: Section 10.

Selection rule (decision Q1): automate a manual TC if it is feasible, scores **≥ 10/12** and is **not already covered** by an existing automated test. Tool rule (STQA0910 s.6 pyramid "More unit tests, fewer UI tests"; s.8 Selenium "realistic browser control" but "slower and more fragile"): HTTP level unless real browser behaviour is part of the check.

| AT | Automates | Score | Why automated | Tool |
|---|---|---|---|---|
| AT-001 | TC-BB-009 | 10 | Deterministic input normalisation; not covered | pytest+requests |
| AT-002 | TC-BB-022 | 11 | Open DEF-002; duplicate-account login not checked by TC-API-015 | pytest+requests |
| AT-003 | TC-BB-023 | 12 | Critical create workflow; TC-WEB-024 checks neither category nor urgency | pytest+requests |
| AT-004 | TC-BB-027 | 12 | Open DEF-005; the rendered text needs a browser | Selenium |
| AT-005 | TC-BB-028 | 10 | Web form with empty optional fields (separate server branch) | pytest+requests |
| AT-006 | TC-BB-030 | 11 | Open DEF-003 on the web **edit** form | pytest+requests |
| AT-007 | TC-BB-033 | 12 | Reopen through the web toggle; not covered | pytest+requests |
| AT-008 | TC-BB-034 | 11 | Done-over-Overdue label rule | pytest+requests |
| AT-009 | TC-BB-035 | 11 | Delete through the JavaScript confirm dialog | Selenium |
| AT-010..015 | TC-BB-037..042 | 10–11 | Web list filters/search use different code from the API filters (TC-API-022 does not cover them) | pytest+requests |
| AT-016 | TC-BB-048 | 10 | Open DEF-006, urgency life cycle | pytest+requests |
| AT-017 | TC-BB-050 | 11 | Open DEF-006, dashboard after reopen | pytest+requests |
| AT-018 | TC-WEB-002 | 10 | Open DEF-001; browser-side form rules need a browser | Selenium |
| AT-019 | TC-WEB-014 | 10 | Back/history after logout needs a browser | Selenium |
| AT-020..023 | parts of TC-ACC-007, TC-ACC-001, TC-CMP-005/TC-GUI-010 | – | Decision Q6: deterministic HTML checks for open DEF-010, 011, 014, 016 (the manual TCs stay manual) | pytest+requests |

Not automated: **covered (28)** – e.g. TC-BB-002..007 by TC-API-012, TC-BB-010..012 by TC-WEB-005, TC-BB-043..047 by TC-API-011, TC-BB-031/052 by TC-SEC-012; **deferred (12)** – feasible but score 8–9 (TC-BB-014, 015, 019, 025, 036, 051, TC-GUI-005, TC-ACC-006, TC-ACC-008, TC-CMP-001, TC-WEB-003, TC-WEB-018); **keep manual (26)** – visual or subjective judgement, checklist walkthroughs, WCAG confirmation of tool output, other browsers (TC-CMP-002..004, Q3), Stage 7 security/static tests (TC-SEC-006, 014).

## 3. Manual-to-automated traceability

AT-### → original TC → requirement → defect. Stored in the workbook sheet **Automation** (decision Q10) with the test node, tool, regression membership, result per run and runtime.

| AT | Original TC | Requirement | Open defect (strict xfail) |
|---|---|---|---|
| AT-001 | TC-BB-009 | REQ-01, REQ-02 | – |
| AT-002 | TC-BB-022 | REQ-04, REQ-05 | DEF-002 |
| AT-003 | TC-BB-023 | REQ-09, REQ-19 | – |
| AT-004 | TC-BB-027 | REQ-09 | DEF-005 |
| AT-005 | TC-BB-028 | REQ-09, REQ-19 | – |
| AT-006 | TC-BB-030 | REQ-10 | DEF-003 |
| AT-007 | TC-BB-033 | REQ-13 | – |
| AT-008 | TC-BB-034 | REQ-13, REQ-19 | – |
| AT-009 | TC-BB-035 | REQ-14 | – |
| AT-010..015 | TC-BB-037..042 | REQ-15 | – |
| AT-016 | TC-BB-048 | REQ-19, REQ-13 | DEF-006 |
| AT-017 | TC-BB-050 | REQ-20, REQ-13 | DEF-006 |
| AT-018 | TC-WEB-002 | REQ-02, REQ-03 | DEF-001 |
| AT-019 | TC-WEB-014 | REQ-06 | – |
| AT-020 | TC-ACC-007 (part) | NFR-02 | DEF-010 |
| AT-021 | TC-ACC-001 (part) | NFR-02 | DEF-011 |
| AT-022 | TC-ACC-007 (part) | NFR-02 | DEF-014 |
| AT-023 | TC-CMP-005 / TC-GUI-010 (part) | NFR-03, NFR-02 | DEF-016 |

Each AT docstring carries the original TC ID and its frozen Expected Result, copied from the TestCases row by script.

## 4. Execution results

| Run | Scope | Pass | XFAIL | XPASS | Fail | Error | Wall time |
|---|---|---|---|---|---|---|---|
| full | 23 AT | 13 | 10 | 0 | 0 | 0 | 27.4 s |
| reg1 | 39 regression cases | 9 | 30 | 0 | 0 | 0 | 16.8 s |
| reg2 | 39 regression cases | 9 | 30 | 0 | 0 | 0 | 21.0 s |
| reg3 | 39 regression cases | 9 | 30 | 0 | 0 | 0 | 17.8 s |

**Every XFAIL was checked to fail for its own defect.** Full run: from the evidence logs (e.g. AT-016 labels Upcoming → Due Soon → **Overdue** → Overdue → Done, expected Due Today third; AT-017 Overdue **3** instead of 2; AT-018 only the 8-character password refused; AT-004 title rendered as bold "Test bold & co"). Regression runs: the plugin records each xfail's assertion text in `results/xfail_details_<run>.txt` (tooling change, 01_Change_Log.md) – all 30 match their defect in all 3 runs (e.g. TC-SEC-017 "B deletes A's task: expected status 403/404, actual 200"; TC-WB-028 "expected True, actual False").

No XPASS: none of the 30 known open defects has been fixed. No failure outside the known-defect map: no new regression.

Regression suite = 18 AT (regression value 3 or an open defect) + 21 referenced tests by node ID (TC-WEB-001 smoke, and one per open defect area: TC-API-011, 014, 015, 018, 021, 026, 027, 030, 032, 035, 036, 043, 045, TC-WEB-006, 023, TC-WB-028, 031, TC-SEC-002, 011, 017). It covers **25 of the 30 open defects** automatically (DEF-001–003, 005–008, 010, 011, 014, 016–030); manual only: DEF-004, 009, 012, 015, 031.

## 5. Flakiness

Three regression runs on three fresh copies: every one of the 39 cases had the **same outcome** in all runs and every xfail the **same assertion text** (dates and generated IDs normalised). Timing varied most for the Selenium tests (AT-018 5.6 / 7.9 / 6.1 s; AT-004 2.6 / 4.1 / 3.4 s); HTTP tests stayed within ±0.2 s. The first Selenium test of the full run took 13.6 s, which includes Selenium Manager resolving chromedriver and the first Chrome start.

## 6. Manual vs automated time

| | Manual (estimate) | Automated |
|---|---|---|
| 17 Stage 3 TCs (AT-001..017) | **55–67 min** – runbook target per session ÷ TCs in that session: S1 60–75 min/22 TCs (2 TCs), S2 50–60 min/14 (7), S3 50–60 min/16 (8) | 18.4 s |
| TC-WEB-002 (AT-018) | **13.4 min** – derived from the Stage 6 manual-session server log (first `GET /register` 15:04:12 → last request 15:17:34) | 5.6 s |
| TC-WEB-014 (AT-019) | **12.0 min** – derived from the same log (15:59:48 → 16:11:49) | 2.0 s |
| **19 TCs** | **≈ 81–92 min** | **≈ 26 s** |

Estimate method (decision Q9): Stage 3/5 screenshots carry no capture time (no PNG metadata, and file times were reset by later copies/checkouts), so Stage 3 uses runbook target times; the two Stage 6 TCs use the request times in the manual-session server log, which is a measurement. The automated time is the pytest duration of the full run. Build effort was not timed; with the recon estimate (~20 h) the automation pays back after roughly 14 full runs (estimate). The proxy checks AT-020..023 (0.7 s) replace only part of manual TCs and are not counted.

## 7. Benefits and limitations

**Benefits (STQA0910 s.5):** speed (~26 s instead of ~1.5 h); repeatability – three identical runs; known defects are separated from new regressions (strict xfail), and a fixed defect would show up as XPASS → failure ("update DEF-xxx to Retest"); one command runs the whole regression set; evidence per test and per run.

**Limitations:**
- **Things automation cannot judge here:** visual layout and contrast (DEF-004, 012, 015), whether a message is helpful, whether labels are clear, screen-reader announcements, usability – these stay manual (26 TCs). The proxy checks AT-020..023 confirm structure only, not the WCAG outcome.
- **Chrome auto-updates:** Stages 5–7 used Chrome 156; Stage 8 ran on **157.0.8103.51** (it updated again during the stage, from .39); Selenium Manager picked chromedriver 157.0.8103.50. Results are tied to that version; a later run may use another.
- **Development server** with debug on (README start), single machine, localhost; Selenium and the app share the CPU.
- **Selenium Manager needs network** on the first run (driver download); offline runs need a cached driver.
- **Strict xfail masks a second failure** inside a test that already fails for its defect; mitigated by `raises=AssertionError` and the recorded assertion text per run, not removed.
- **Date-dependent tests** compute dates from today at run time (urgency, dashboard); a run around midnight could straddle two dates.
- **Maintenance:** locators use `name` attributes because the forms have no `id`/`for` (DEF-010); the HTML parsers depend on the current table layout; referenced Stage 6/7 node IDs must be updated if those tests are renamed.
- **Coverage claims** for the 28 "covered" TCs rely on existing API/web tests checking the same server rule; the browser channel of those TCs is not exercised again.
- **Failure screenshots show the end state:** tests that collect several checks and assert at the end (e.g. AT-018) are captured after their last step (AT-018: the login page after the final logout); the failing step itself is in the test's step log (`EV_AT-018_<date>_a.log`). AT-004's screenshot shows the defect directly (title rendered bold).
- CI is out of scope (decision Q11, Week 9).

## 8. Regression suite usage

Start a fresh hash-checked copy in `tools_out/stage8_app` exactly as README.md documents (`python app.py`), then from the repository root:

```
.venv/bin/python 06_Automation_Regression/run_regression.py --mode regression --run <label>
```

(`--mode full` runs all 23 AT.) The runner sets the copy folder and import paths, removes `SEC_PAYLOADS_APPROVED`, loads `aut_plugin` (one-time guard, evidence redirection, manifest, known-defect map) and writes `results/junit_<label>.xml`, `results/pytest_<label>.txt`, `results/xfail_details_<label>.txt`, a line in `results/run_times.csv`, and evidence logs in `evidence/<label>/`. The guard needs a fresh database, so delete the copy's DB and restart it before each run.

## 9. Environment and evidence

macOS 26.5, Apple M1; Python 3.12.15, pytest 9.2.0, requests 2.34.2, **selenium 4.52.0**, Chrome 157.0.8103.51 headless, chromedriver 157.0.8103.50 (Selenium Manager); app copy: Flask 3.0.3 dev server (Werkzeug 3.1.9), debug on as supplied, started as `python app.py` under `caffeinate -dims` (keeps the Mac awake; lesson from Stage 7). Evidence: `evidence/full`, `evidence/reg1..3` (request/response logs with cookie values redacted; Selenium failure screenshots and page source for AT-004 and AT-018); results in `results/`. Raw Werkzeug debug pages and server consoles stay in `tools_out/stage8/`, outside the repository.
