# Recon – Test Automation and Regression (Stage 8A)

| Item | Value |
|---|---|
| Stage | 8 = brief "Project Week 6 - Test Automation and Regression" |
| Branch | `stage-08-automation` (from main `e613af9`) |
| Status | Recon only (2026-11-11). No request to any app, nothing installed |
| Sources | Brief Week 6; STQA0910 slides s.4–s.9, s.16 (read as extracted text, quoted as `STQA0910 s.N`); TestCases and Defects sheets (all stages); suites in `02_White_Box_Coverage/tests`, `04_Web_API/tests`, `05_Security_Performance/tests`; runbooks of Stages 3, 5 and 6 |

**Brief Week 6 (required activities):** "Review manual tests completed in earlier weeks." "Select tests suitable for automation based on repetition, stability, criticality and regression value." "Map automated tests to the original manual tests/requirements." "Develop and execute automated tests using approved tools such as PyTest/Selenium where appropriate." "Create a focused regression suite." "Record pass/fail results and analyse automation benefits and limitations." Deliverables: automation candidate justification; automated scripts; manual-to-automated traceability; execution report/logs; regression suite and automation reflection.

---

## 1. Inventory (all stages, 2026-11-11)

| Stage (brief week) | Prefix | Total | Manual | Automated | Pass | Fail | Where automated |
|---|---|---|---|---|---|---|---|
| Stage 3 (Week 1, black-box) | TC-BB | 52 | 52 | 0 | 41 | 11 | – |
| Stage 4 (Week 2, white-box) | TC-WB | 32 | 0 | 32 | 28 | 4 | `02_White_Box_Coverage/tests/test_helpers.py` (unit level)¹ |
| Stage 5 (Week 3, GUI) | TC-GUI | 11 | 11 | 0 | 9 | 2 | – |
| Stage 5 (Week 3, accessibility) | TC-ACC | 9 | 9 | 0 | 5 | 4 | – |
| Stage 5 (Week 3, compatibility) | TC-CMP | 6 | 6 | 0 | 5 | 1 | – |
| Stage 6 (Week 4, web) | TC-WEB | 25 | 5 | 20 | 16 | 9 | `04_Web_API/tests` |
| Stage 6 (Week 4, API) | TC-API | 50 | 0 | 50 | 29 | 21 | `04_Web_API/tests` |
| Stage 7 (Week 5, security) | TC-SEC | 16 | 2 | 14 | 7 | 9 | `05_Security_Performance/tests` |
| Stage 7 (Week 5, performance) | TC-PERF | 6 | 0 | 6 | 6 | 0 | `05_Security_Performance/perf` (k6) |
| **Total** | | **207** | **85** | **122** | **146** | **61** | |

¹ The TC-WB technique text does not say "pytest", but all 32 are pytest unit tests (one `test_tc_wb_###` function each). They import `helpers.py` read-only from `../pytodo-pro`; the `__pycache__` entry in the live folder's integrity line (NEW 2) comes from that import, so new runs must use `python -B`.

Existing pytest functions: 32 (white-box) + 74 (Stage 6, incl. 4 OCs) + 19 (Stage 7, incl. 5 OCs) = 125. Manual tests to review: **85** (52 BB, 11 GUI, 9 ACC, 6 CMP, 5 WEB, 2 SEC).

## 2. Candidate selection

### Criteria (brief wording, defined with STQA0910)

| Criterion | 3 | 2 | 1 | STQA0910 basis |
|---|---|---|---|---|
| **Repetition** | Re-run on every build/regression (core workflow) | Per release | Rarely / once | s.7 'Regression suites are repeated many times and typically grow over time'; s.5 'triggered repeatedly without waiting for a tester to repeat the same steps' |
| **Stability** | Deterministic result, stable interface | Depends on date or browser | Subjective or 'rapidly changing' | s.6 'rapidly changing … may be better done manually'; s.5 'UI tests are especially sensitive to interface changes' |
| **Criticality** | Access control, data integrity, High risks (R-01..R-04) | Important feature | Cosmetic | s.7 'high-risk areas … critical business workflows' |
| **Regression value** | Open defect or high-risk/critical workflow | Moderate | Low | s.7 'emphasize high-risk areas, frequently changed features, critical business workflows, and interfaces with strong dependency chains' |
| **Feasibility** (gate) | Y = oracle checkable by code; P = only partly; N = needs human judgement | | | s.6 'highly exploratory, visually subjective, rapidly changing, or performed only once may be better done manually' |

**Decision rule:** Automate if Feasibility = Y **and** Repetition + Stability + Criticality + Regression value ≥ 8 (of 12). Otherwise keep manual. Stage 7 manual tests stay in Stage 7 (safety rule, Section 7).

**Tool rule (STQA0910 s.6 test pyramid, 'More unit tests, fewer UI tests'; s.8 Selenium 'realistic browser control' but 'slower and more fragile'):** pytest + requests at HTTP level whenever the check is on the response or the returned HTML; Selenium only when real browser behaviour is part of the check (the browser's own required-field blocking, the JavaScript confirm dialog, rendered text, Back/history, browser-side form rules, a full click-through flow).

### Result

| | Count |
|---|---|
| **Automate** | **59** (Stage 3: 51, Stage 5: 4, Stage 6: 4) |
| **Keep manual** | **26** (Stage 3: 1, Stage 5: 22, Stage 6: 1, Stage 7: 2) |
| Tool for the 59 | **pytest+requests 50**, **Selenium 9** |

Top candidates (score 12/12, all Automate): TC-BB-001, 013, 016, 020, 021, 023, 027, 029, 031, 032, 033, 052 – registration, login, access control, logout, create/edit, state transitions, own-data-only, and two open defects (DEF-002, DEF-005).

Selenium (9): TC-BB-014, 025 (browser required-field blocking), TC-BB-027 (rendered title, DEF-005), TC-BB-035, 036 (confirm dialog), TC-CMP-001 (Chrome end-to-end smoke), TC-WEB-002, 003 (browser-side form rules; DEF-001), TC-WEB-014 (Back after logout).

Kept manual – main reasons: visual or subjective judgement (TC-GUI-004, 006, 007, 008, 010; TC-ACC-004, 005, 009; TC-CMP-005, 006; TC-BB-026 layout), checklist walkthroughs whose functional parts are already covered by the BB automation (TC-GUI-001, 002, 003), tool output that needs WCAG confirmation (TC-ACC-001, 002, 007), extra browsers/drivers (TC-CMP-002..004), already automated hard part (TC-WEB-013 → TC-WEB-012), low value (TC-GUI-009, app has no images), Stage 7 security/static tests (TC-SEC-006, 014). Usability observations and the hallway test (Stage 5 UO-###, H1–H4) are not test cases and stay manual by nature (human participants).

### Scoring table (85 manual TCs)

| TC | Stage | Rep | Stab | Crit | Regr | Feasible | Total /12 | Decision | Tool | Reason |
|---|---|---|---|---|---|---|---|---|---|---|
| TC-BB-001 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Core registration; HTTP form route + page check |
| TC-BB-002 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Username BVA; one parametrised test for 002-007 |
| TC-BB-003 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Username BVA (parametrised) |
| TC-BB-004 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Username BVA (parametrised) |
| TC-BB-005 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Username BVA (parametrised) |
| TC-BB-006 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Username BVA (parametrised) |
| TC-BB-007 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Username BVA (parametrised) |
| TC-BB-008 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Invalid characters refused; message on page |
| TC-BB-009 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Surrounding spaces stripped; login with stripped name |
| TC-BB-010 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Password BVA 7 (DEF-001 boundary) |
| TC-BB-011 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Password 8 – open DEF-001 (known-defect handling) |
| TC-BB-012 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Password BVA 9 |
| TC-BB-013 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Duplicate username – open DEF-002 |
| TC-BB-014 | Stage 3 | 2 | 3 | 2 | 2 | Y | 9 | Automate | Selenium | Empty fields blocked by the browser's required check (needs a real browser) |
| TC-BB-015 | Stage 3 | 2 | 3 | 2 | 2 | Y | 9 | Automate | pytest+requests | Both invalid: username error text on page |
| TC-BB-016 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Login happy path (critical workflow) |
| TC-BB-017 | Stage 3 | 3 | 3 | 3 | 2 | Y | 11 | Automate | pytest+requests | Wrong password refused |
| TC-BB-018 | Stage 3 | 3 | 3 | 3 | 2 | Y | 11 | Automate | pytest+requests | Unknown user refused |
| TC-BB-019 | Stage 3 | 2 | 3 | 2 | 2 | Y | 9 | Automate | pytest+requests | Spaces around username at login |
| TC-BB-020 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Protected pages redirect when logged out (access control) |
| TC-BB-021 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Logout ends the session |
| TC-BB-022 | Stage 3 | 2 | 3 | 3 | 3 | Y | 11 | Automate | pytest+requests | Duplicate account usability – open DEF-002 |
| TC-BB-023 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Create task, all fields (critical workflow) |
| TC-BB-024 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Whitespace title on create – open DEF-003 |
| TC-BB-025 | Stage 3 | 2 | 3 | 2 | 2 | Y | 9 | Automate | Selenium | Empty title blocked by the browser's required check |
| TC-BB-026 | Stage 3 | 1 | 2 | 1 | 2 | P | 6 | Keep manual | – | Display/layout of a 300-char title (DEF-004) is visual; storage half already covered at API level |
| TC-BB-027 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | Selenium | Title shown literally in the rendered page – open DEF-005 (Stage 3 data, see Q4) |
| TC-BB-028 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Create with title only |
| TC-BB-029 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Edit title/category/due date (critical workflow) |
| TC-BB-030 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Whitespace title on edit – open DEF-003 |
| TC-BB-031 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Other user's task not editable (access control) |
| TC-BB-032 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Mark done (state transition) |
| TC-BB-033 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Reopen (state transition) |
| TC-BB-034 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Done label wins over Overdue |
| TC-BB-035 | Stage 3 | 3 | 3 | 3 | 2 | Y | 11 | Automate | Selenium | Delete after the JavaScript confirm dialog |
| TC-BB-036 | Stage 3 | 2 | 3 | 2 | 2 | Y | 9 | Automate | Selenium | Cancel in the confirm dialog keeps the task |
| TC-BB-037 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Filter by category (R-10) |
| TC-BB-038 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Filter open |
| TC-BB-039 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Filter done |
| TC-BB-040 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Search by title |
| TC-BB-041 | Stage 3 | 3 | 3 | 2 | 3 | Y | 11 | Automate | pytest+requests | Combined filters (decision table) – parametrised |
| TC-BB-042 | Stage 3 | 3 | 3 | 2 | 2 | Y | 10 | Automate | pytest+requests | Search with no match |
| TC-BB-043 | Stage 3 | 3 | 2 | 3 | 3 | Y | 11 | Automate | pytest+requests | Urgency D-1 (dates computed from today at run time) |
| TC-BB-044 | Stage 3 | 3 | 2 | 3 | 3 | Y | 11 | Automate | pytest+requests | Urgency D (today) – open DEF-006 |
| TC-BB-045 | Stage 3 | 3 | 2 | 3 | 3 | Y | 11 | Automate | pytest+requests | Urgency D+1 |
| TC-BB-046 | Stage 3 | 3 | 2 | 3 | 3 | Y | 11 | Automate | pytest+requests | Urgency D+2 |
| TC-BB-047 | Stage 3 | 3 | 2 | 3 | 3 | Y | 11 | Automate | pytest+requests | Urgency D+3 |
| TC-BB-048 | Stage 3 | 2 | 2 | 3 | 3 | Y | 10 | Automate | pytest+requests | Urgency life cycle via edits of the due date – open DEF-006 |
| TC-BB-049 | Stage 3 | 3 | 2 | 3 | 3 | Y | 11 | Automate | pytest+requests | Dashboard counters for a seeded dataset – open DEF-006 |
| TC-BB-050 | Stage 3 | 3 | 2 | 3 | 3 | Y | 11 | Automate | pytest+requests | Reopen updates dashboard – open DEF-006 |
| TC-BB-051 | Stage 3 | 2 | 3 | 1 | 2 | Y | 8 | Automate | pytest+requests | Category list on the new-task form |
| TC-BB-052 | Stage 3 | 3 | 3 | 3 | 3 | Y | 12 | Automate | pytest+requests | Own data only in the list (access control) |
| TC-GUI-001 | Stage 5 | 2 | 2 | 2 | 2 | P | 8 | Keep manual | – | Checklist walkthrough of every form; functional parts covered by the BB automation |
| TC-GUI-002 | Stage 5 | 2 | 2 | 2 | 2 | P | 8 | Keep manual | – | Checklist walkthrough of every button; functional parts covered by BB automation |
| TC-GUI-003 | Stage 5 | 2 | 2 | 2 | 2 | P | 8 | Keep manual | – | 'Opens the page its text names' needs judgement; link existence automated via TC-WEB-018 |
| TC-GUI-004 | Stage 5 | 1 | 2 | 2 | 2 | N | 7 | Keep manual | – | Visible, clear labels are a visual judgement (DEF-009) |
| TC-GUI-005 | Stage 5 | 2 | 3 | 2 | 2 | Y | 9 | Automate | pytest+requests | Reachability by link graph and Log out link on every logged-in page are DOM checks |
| TC-GUI-006 | Stage 5 | 1 | 2 | 2 | 2 | N | 7 | Keep manual | – | Whether a message says what went wrong and how to fix it is a judgement |
| TC-GUI-007 | Stage 5 | 1 | 1 | 1 | 1 | N | 4 | Keep manual | – | Visual consistency is subjective (STQA0910 s.6) |
| TC-GUI-008 | Stage 5 | 1 | 2 | 1 | 1 | N | 5 | Keep manual | – | Spelling review is a human judgement |
| TC-GUI-009 | Stage 5 | 1 | 3 | 1 | 1 | Y | 6 | Keep manual | – | App has no images (lead L25); too little value to automate |
| TC-GUI-010 | Stage 5 | 1 | 2 | 2 | 2 | N | 7 | Keep manual | – | Usability at 375/768 px is visual (DEF-016); see Q6 for a DOM proxy |
| TC-GUI-011 | Stage 5 | 1 | 2 | 2 | 1 | N | 6 | Keep manual | – | Keyboard checklist summary; judgement |
| TC-ACC-001 | Stage 5 | 1 | 2 | 2 | 2 | P | 7 | Keep manual | – | WAVE output must be confirmed against WCAG by a person; see Q6 for DOM proxies |
| TC-ACC-002 | Stage 5 | 1 | 2 | 2 | 2 | P | 7 | Keep manual | – | axe output needs WCAG confirmation; adding axe-core is an extra install |
| TC-ACC-003 | Stage 5 | 1 | 2 | 2 | 2 | P | 7 | Keep manual | – | Keyboard-only use of every function; judgement of 'usable' |
| TC-ACC-004 | Stage 5 | 1 | 2 | 2 | 1 | N | 6 | Keep manual | – | 'Meaningful' tab order is a judgement |
| TC-ACC-005 | Stage 5 | 1 | 2 | 2 | 1 | N | 6 | Keep manual | – | Visible focus is a visual judgement |
| TC-ACC-006 | Stage 5 | 2 | 3 | 1 | 2 | Y | 8 | Automate | pytest+requests | Every page has a non-empty <title> and <html lang> (descriptiveness stays a manual note) |
| TC-ACC-007 | Stage 5 | 1 | 2 | 2 | 2 | P | 7 | Keep manual | – | Accessible name/role needs the browser accessibility tree; see Q6 |
| TC-ACC-008 | Stage 5 | 2 | 3 | 2 | 2 | Y | 9 | Automate | pytest+requests | Refused submits show error text on the page |
| TC-ACC-009 | Stage 5 | 1 | 1 | 2 | 2 | N | 6 | Keep manual | – | Contrast, zoom and reflow are visual (DEF-012, DEF-015) |
| TC-CMP-001 | Stage 5 | 2 | 2 | 2 | 2 | Y | 8 | Automate | Selenium | Main flow in Chrome headless = the end-to-end UI smoke test |
| TC-CMP-002 | Stage 5 | 1 | 2 | 2 | 1 | P | 6 | Keep manual | – | Safari needs safaridriver remote automation setup; see Q3 |
| TC-CMP-003 | Stage 5 | 1 | 2 | 2 | 1 | P | 6 | Keep manual | – | Firefox needs geckodriver/Firefox; see Q3 |
| TC-CMP-004 | Stage 5 | 1 | 2 | 2 | 1 | P | 6 | Keep manual | – | Edge needs msedgedriver/Edge; see Q3 |
| TC-CMP-005 | Stage 5 | 1 | 2 | 2 | 2 | N | 7 | Keep manual | – | Usability at narrow widths is visual (DEF-016) |
| TC-CMP-006 | Stage 5 | 1 | 2 | 2 | 1 | N | 6 | Keep manual | – | Same, Safari |
| TC-WEB-002 | Stage 6 | 2 | 3 | 2 | 3 | Y | 10 | Automate | Selenium | Browser-enforced register rules + 7/8/9 boundary – open DEF-001 |
| TC-WEB-003 | Stage 6 | 2 | 3 | 2 | 2 | Y | 9 | Automate | Selenium | Browser-enforced task-form rules (required, date picker, categories) |
| TC-WEB-013 | Stage 6 | 1 | 3 | 2 | 2 | P | 8 | Keep manual | – | DevTools view; the hard part (cookie created/removed) is already automated in TC-WEB-012 |
| TC-WEB-014 | Stage 6 | 2 | 3 | 3 | 2 | Y | 10 | Automate | Selenium | Back after logout needs browser history; every action requires login |
| TC-WEB-018 | Stage 6 | 2 | 3 | 2 | 2 | Y | 9 | Automate | pytest+requests | Crawl every link on every page and assert no 404/5xx |
| TC-SEC-006 | Stage 7 | 1 | 2 | 3 | 2 | Y | 8 | Keep manual | – | Security payload test (P6): stays in Stage 7, referenced only (safety rule) |
| TC-SEC-014 | Stage 7 | 1 | 3 | 3 | 2 | N | 9 | Keep manual | – | Static source review (SAST); stays in Stage 7, referenced only |

Scale: Rep = repetition, Stab = stability, Crit = criticality, Regr = regression value (1–3 each). Overlaps with existing automation (e.g. TC-BB-002..012 vs TC-API-012..014, TC-WEB-004/005) are intended: the new tests check the **web form channel** the manual tests used; the API tests stay as they are.

## 3. Tools

| Tool | Use | Version / approach | Evidence |
|---|---|---|---|
| pytest + requests | 50 HTTP-level tests (form routes, pages, redirects, link crawl, page text) | pytest 9.2.0, requests 2.34.2 (already in `.venv`, `requirements-qa.txt`) | per-test request/response log (Stage 6 `ExchangeLog` style, cookies redacted), JUnit XML, console report |
| Selenium WebDriver | 9 browser-level tests | **selenium 4.52.0** (latest on PyPI 2026-11-11; not installed – install needs approval, Q2); **Selenium Manager** (built into Selenium 4.6+) resolves the chromedriver matching the installed Chrome; headless Chrome (`--headless=new`), fixed window 1280×900, implicit waits off, explicit waits only | screenshot + page source on failure, browser console log, step log per test; JUnit XML |
| (none) | 26 kept manual | – | runbook evidence as before |

Note: Chrome on this machine has auto-updated to **157.0.8103.39**; Stages 5–7 used 156. Selenium Manager will fetch driver 157 (network needed on first run). The version is recorded per run (Q2).

Pytest features used deliberately (STQA0910 s.9 'fixtures help organize setup and data dependencies, while pytest.mark.parametrize allows one test function to run over multiple input/output pairs'): fixtures from the Stage 6 harness (guard, client, users), `parametrize` for BVA/EP groups (e.g. TC-BB-002..007 as one function with one case per TC ID), markers for regression and known defects.

## 4. Regression suite proposal

STQA0910 s.7: regression 'confirms that no adverse consequences have been caused by a change'; 'A good regression set is not just a random collection of old tests. It should emphasize high-risk areas, frequently changed features, critical business workflows, and interfaces with strong dependency chains.'

**Content (≈ 55 cases):**
1. **New automated tests with regression value 3** – 33 cases: TC-BB-001, 010, 011, 012, 013, 016, 020, 021, 022, 023, 024, 027, 029, 030, 031, 032, 033, 034, 037, 038, 039, 040, 041, 043, 044, 045, 046, 047, 048, 049, 050, 052; TC-WEB-002.
2. **One existing automated test per open defect area** – 20 tests, referenced by node ID (files unchanged):

| Open defect | Referenced test |
|---|---|
| DEF-001 | `04_Web_API/tests/test_api_functional.py::test_tc_api_014_…` |
| DEF-002 | `…test_api_functional.py::test_tc_api_015_…` |
| DEF-003 | `…test_client_server.py::test_tc_web_006_…` |
| DEF-006 | `…test_api_contract.py::test_tc_api_011_…` |
| DEF-007, DEF-008 | `02_White_Box_Coverage/tests/test_helpers.py::test_tc_wb_028_…`, `::test_tc_wb_031_…` |
| DEF-017 | `…test_api_functional.py::test_tc_api_030_…` |
| DEF-018 | `…test_web.py::test_tc_web_023_…` |
| DEF-019 | `…test_api_functional.py::test_tc_api_036_…` |
| DEF-020 | `…test_api_functional.py::test_tc_api_032_…` |
| DEF-021 | `…test_api_functional.py::test_tc_api_018_…` |
| DEF-022 | `…test_client_server.py::test_tc_api_045_…` (apostrophe text, functional) |
| DEF-023 | `…test_api_functional.py::test_tc_api_035_…` |
| DEF-024 | `…test_api_functional.py::test_tc_api_027_…` |
| DEF-025 | `…test_api_functional.py::test_tc_api_026_…` |
| DEF-026 | `…test_api_functional.py::test_tc_api_021_…` |
| DEF-027 | `…test_client_server.py::test_tc_api_043_…` |
| DEF-028 | `05_Security_Performance/tests/test_security.py::test_tc_sec_017_…` (no payload; Q5) |
| DEF-029 | `…test_security.py::test_tc_sec_002_…` (own-cookie replay, P5; Q5) |
| DEF-030 | `…test_security.py::test_tc_sec_011_…` (no payload; Q5) |

DEF-005 is covered by the new Selenium test for TC-BB-027. All 20 referenced tests currently fail with exactly that defect (TestCases sheet). Open defects with **no** automated regression check (manual only): DEF-004, 009, 010, 011, 012, 014, 015, 016, 031 (visual, accessibility or static review; see Q6).

3. **Smoke:** TC-WEB-001 (A-5 smoke) and the Selenium end-to-end flow (TC-CMP-001).

**Selection mechanism:** new tests carry `@pytest.mark.regression`; referenced Stage 6/7/white-box tests are listed by node ID in `06_Automation_Regression/regression_manifest.txt` (no edits to their files). One command runs both (`pytest -m regression` for the new tests plus the manifest node IDs).

**Target runtime:** < 3 minutes per run (HTTP tests ~30 s, Selenium headless ~1–2 min, referenced tests ~10 s, white-box ~1 s).

**Handling known open defects – options:**

| # | Option | Effect | Assessment |
|---|---|---|---|
| 1 | **`xfail(strict=True, reason="DEF-xxx")`**, applied at collection from a known-defects map (`known_defects.json`: test → DEF), only for defects whose status is Open in the Defects sheet | Known failures show as XFAIL; a new failure elsewhere fails the run; if a defect gets fixed the test XPASSes and **strict** turns that into a failure, flagging "update DEF-xxx to Retest" | **Recommended.** Separates known defects from new regressions and detects fixes; Stage 6/7 files stay unchanged |
| 2 | Non-strict `xfail` | Same, but a fixed defect passes silently (XPASS) | Weaker – fixes go unnoticed |
| 3 | `skip` known-defect tests | Neither regressions nor fixes are seen in those tests | Not recommended |
| 4 | Run normally and diff the failures against a stored baseline list (JUnit) | New failures = regressions, missing failures = fixes | Works, but needs a custom diff step and the console shows red for known defects |
| 5 | Separate marker (`-m known_defect`) run and report | Clear separation | Two runs; easy to ignore the second report |

Risk of option 1: a test that already xfails for DEF-xxx could also fail for a **new** reason and still show as XFAIL. Mitigation: `raises=AssertionError` (so crashes/errors still fail) and a check that the failure message contains the expected defect signature recorded in the map.

## 5. Traceability design

The master workbook already defines the ID scheme "**AT-### automated test**" (README sheet). Proposal: one **AT-###** per automated manual test case (59), so every automated check traces to exactly one original TC.

```
AT-### ──automates──▶ original TC (TC-BB/GUI/ACC/CMP/WEB-###) ──▶ REQ/NFR ──▶ DEF (if open: xfail reason)
   │                                                                           ▲
   └── test node: 06_Automation_Regression/tests/test_*.py::test_at_###_<name>[case]   │
                                        regression? (Y/N) · tool (pytest/Selenium) · last run result
```

Storage (Q10): a new **Automation** sheet in the workbook (AT ID, original TC, test node, tool, REQ, DEF, regression Y/N, known-defect xfail, run results) plus the AT IDs appended to the RTM; the original TC rows stay as they are. Alternative: reuse the original IDs in test names only (`test_tc_bb_011_…`) – simpler, but then the workbook has no row for the automated version.

## 6. Measurement plan (benefits and limitations)

| Measure | Source / method |
|---|---|
| Manual time per TC | Runbook **targets** (not measured actuals): Stage 3 S1 60–75 min (TC-BB-001..022), S2 50–60 min (023..036), S3 50–60 min (037..052) → 160–195 min for 52 BB (≈ 3.1–3.8 min/TC); Stage 5 S1 GUI 50 min, S2 ACC 60 min, S3 CMP 50 min; Stage 6 M1 20 min (WEB-002/003), M2 15 min (013/014), M3 20 min (018). Q9: accept targets or re-time a sample |
| Automated runtime | wall time per suite run + `pytest --durations=0` per test |
| Flakiness | **3 consecutive runs**, each on a fresh hash-checked copy (the guard requires a fresh DB); a test is flaky if its outcome differs between runs; Selenium timing variance recorded |
| Benefit | manual minutes vs automated seconds per TC; break-even runs = build effort ÷ (manual time − automated time) per run |
| Maintenance notes | locators (forms have no `id`/`for` – DEF-010 – so locators use `name` attributes), date-dependent tests (dates computed from today at run time), Chrome auto-updates (157 now), Selenium Manager network dependency, test-data uniqueness per run |

## 7. Environment and safety

- Disposable hash-checked copy (`tools_out/stage8_app`), fresh DB, README-exact start, console tee'd to `tools_out/stage8/`; the **Stage 6 guard reused by import** (as `05_Security_Performance/stage7_harness.py` does) – no request ever goes to the live app.
- Evidence for new tests in `06_Automation_Regression/evidence/` (cookie values redacted as in Stage 6). Referenced Stage 6/7 tests currently write their logs to their own stage folders – a regression run must not add files there (Q8).
- Selenium: `127.0.0.1` only, headless; a failure screenshot that shows a Werkzeug debug page is saved outside the repo (`tools_out/stage8/`), never committed; the debugger console is never touched.
- **No security payload tests in the new suite.** Stage 7 suites (`05_Security_Performance/tests`, `perf/`) stay as they are and are only referenced (Q4, Q5).
- White-box tests run with `python -B` so nothing is written into the live app folder.

## 8. Estimates and open questions

**Estimates**

| Item | Estimate |
|---|---|
| New automated tests | 59 AT-### (50 pytest+requests, 9 Selenium), ≈ 35–40 test functions using `parametrize` |
| Regression suite | ≈ 55 cases (33 new + 20 referenced + 2 smoke); < 3 min per run |
| Effort | harness + Selenium setup 2–3 h; HTTP tests ~10 min each (≈ 8 h); Selenium tests ~30 min each (≈ 4.5 h); regression runner + known-defect map 1.5 h; 3 measured runs 1.5 h; documents 2 h → **≈ 20 h** |
| Manual effort replaced per full run | ≈ 3.5 h of the 85 manual TCs' runbook time maps to the 59 automated ones (Stage 3 S1–S3 + parts of Stage 5/6 sessions) |

**Open questions**

- **Q1** ID scheme: use the workbook's existing **AT-###** (recommended), the proposed TC-AUT-###, or the original TC IDs?
- **Q2** Install **selenium 4.52.0** into `.venv` (pinned in `requirements-qa.txt`) and allow Selenium Manager to download chromedriver 157 on first run? Record Chrome 157 (not 156) as the Stage 8 browser?
- **Q3** Cross-browser TC-CMP-002..004: keep manual (recommended) or automate later (Safari needs `safaridriver --enable`, Firefox/Edge need their browsers and drivers)?
- **Q4** TC-BB-027 uses the Stage 3 HTML special-character title (functional data, not a Stage 7 payload class) but overlaps TC-SEC-007 (P4). Allowed in the new suite, or keep DEF-005's regression check as a reference to TC-SEC-007?
- **Q5** May the regression run reference Stage 7 tests TC-SEC-002 (own-cookie replay, P5), TC-SEC-011 and TC-SEC-017 by node ID (files unchanged, no payload strings involved)?
- **Q6** Add deterministic DOM "proxy" checks for manual-only defects (DEF-010 label association, DEF-011 empty table headers, DEF-014 toggle button name, DEF-016 viewport meta tag) as extra AT tests, or keep those defects manual-only?
- **Q7** Approve known-defect handling option 1 (strict xfail from a map file, synced with Open defects; Stage 6/7 files unchanged)?
- **Q8** Evidence of referenced Stage 6/7 tests during regression runs: redirect to `06_Automation_Regression/evidence` by a harness that patches the evidence folder (no file change), or add an environment override to the Stage 6 conftest (infrastructure change)?
- **Q9** Manual baseline: use the runbook target times (not measured), or re-time a sample of ~5 manual TCs in Stage 8?
- **Q10** Workbook: new "Automation" sheet for AT-### rows (recommended) or AT rows in TestCases?
- **Q11** CI (STQA0910 s.9/s.16 GitHub Actions): out of scope (the app is a sibling folder, not in the repo) – confirm?

---

## 9. Decisions (Stage 8B, SQA lead, 2026-11-11)

| Q | Decision |
|---|---|
| Q1 | IDs **AT-###** (workbook convention). Automate only manual TCs scoring **≥ 10/12** that are **not** already covered by an existing automated Stage 6/7 test; covered ones are mapped "Covered by <test ID>"; others "Suitable, deferred" or "Keep manual". Target 20–30 AT |
| Q2 | selenium **4.52.0** + Selenium Manager, headless Chrome **157** (version change from 156 recorded as a limitation) |
| Q3 | TC-CMP-002..004 stay manual |
| Q4 | TC-BB-027 automated **only with the exact Stage 3 test data** (`Test <b>bold</b> & co`) |
| Q5 | Regression may reference TC-SEC-002, 011, 017 by node ID; nothing in the regression run is gated by `SEC_PAYLOADS_APPROVED` |
| Q6 | Add HTTP-level HTML checks for DEF-010, DEF-011, DEF-014, DEF-016 (AT-020..023, proxies of manual TCs) |
| Q7 | Strict xfail from a map file of **Open** defects, `raises=AssertionError`; preconditions are set up in fixtures (setup problems show as errors, never as xfail) |
| Q8 | Evidence of referenced Stage 6/7 tests redirected by a pytest plugin in `06_Automation_Regression` – no Stage 6/7 file is changed |
| Q9 | Manual baseline = runbook target times + durations derived from Stage 3/5 evidence file timestamps where possible, labelled **estimate** |
| Q10 | New workbook sheet **Automation** |
| Q11 | CI out of scope (Week 9) |

## 10. Final AT list (23) and mapping

| AT | Automates | Tool | Known defect (strict xfail) | In regression |
|---|---|---|---|---|
| AT-001 | TC-BB-009 surrounding spaces stripped at registration | pytest+requests | – | – |
| AT-002 | TC-BB-022 duplicate account can log in | pytest+requests | DEF-002 | yes |
| AT-003 | TC-BB-023 create task with all fields (Study, Upcoming) | pytest+requests | – | yes |
| AT-004 | TC-BB-027 title with HTML special characters shown literally | Selenium | DEF-005 | yes |
| AT-005 | TC-BB-028 create with title only | pytest+requests | – | – |
| AT-006 | TC-BB-030 edit title to spaces is rejected | pytest+requests | DEF-003 | yes |
| AT-007 | TC-BB-033 reopen a done task | pytest+requests | – | yes |
| AT-008 | TC-BB-034 Done wins over Overdue | pytest+requests | – | yes |
| AT-009 | TC-BB-035 delete after the confirm dialog | Selenium | – | – |
| AT-010..015 | TC-BB-037..042 web filters and search (qa_filter dataset) | pytest+requests | – | 010–014 yes, 015 – |
| AT-016 | TC-BB-048 urgency life cycle | pytest+requests | DEF-006 | yes |
| AT-017 | TC-BB-050 reopen updates the dashboard | pytest+requests | DEF-006 | yes |
| AT-018 | TC-WEB-002 browser register rules and password boundary | Selenium | DEF-001 | yes |
| AT-019 | TC-WEB-014 Back after logout | Selenium | – | – |
| AT-020 | TC-ACC-007 proxy: labels programmatically linked | pytest+requests | DEF-010 | yes |
| AT-021 | TC-ACC-001 proxy: no empty table header | pytest+requests | DEF-011 | yes |
| AT-022 | TC-ACC-007 proxy: toggle button name describes its action | pytest+requests | DEF-014 | yes |
| AT-023 | TC-CMP-005 / TC-GUI-010 proxy: viewport meta tag present | pytest+requests | DEF-016 | yes |

19 manual TCs automated (AT-001..019) + 4 proxy checks (AT-020..023) = **23 AT**: 19 pytest+requests, 4 Selenium. Regression = AT with regression value 3 or an open defect (18) + 20 referenced tests (one per open defect area, Section 4) + smoke TC-WEB-001 = **39 cases**.

Coverage review changed two recon assumptions: TC-BB-023 is **not** covered by TC-WEB-024 (that test checks neither category nor urgency) and TC-BB-033 is **not** covered (no automated test reopens a task through the web toggle), so both are automated.

**Mapping of all 85 manual TCs: 19 automated · 28 covered by an existing automated test · 12 suitable, deferred · 26 keep manual.**

| TC | Score /12 | Stage 8B mapping | Note |
|---|---|---|---|
| TC-BB-001 | 12 | Covered by TC-WEB-024 | Existing automated test checks the same rule |
| TC-BB-002 | 10 | Covered by TC-API-012 | Existing automated test checks the same rule |
| TC-BB-003 | 10 | Covered by TC-API-012 | Existing automated test checks the same rule |
| TC-BB-004 | 10 | Covered by TC-API-012 | Existing automated test checks the same rule |
| TC-BB-005 | 10 | Covered by TC-API-012 | Existing automated test checks the same rule |
| TC-BB-006 | 10 | Covered by TC-API-012 | Existing automated test checks the same rule |
| TC-BB-007 | 10 | Covered by TC-API-012 | Existing automated test checks the same rule |
| TC-BB-008 | 10 | Covered by TC-API-013 | Existing automated test checks the same rule |
| TC-BB-009 | 10 | **Automated – AT-001** | Surrounding spaces stripped; login with stripped name |
| TC-BB-010 | 11 | Covered by TC-WEB-005 | Existing automated test checks the same rule |
| TC-BB-011 | 11 | Covered by TC-WEB-005 | Existing automated test checks the same rule |
| TC-BB-012 | 11 | Covered by TC-WEB-005 | Existing automated test checks the same rule |
| TC-BB-013 | 12 | Covered by TC-API-015 | Existing automated test checks the same rule |
| TC-BB-014 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-BB-015 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-BB-016 | 12 | Covered by TC-WEB-012 | Existing automated test checks the same rule |
| TC-BB-017 | 11 | Covered by TC-API-020 | Existing automated test checks the same rule |
| TC-BB-018 | 11 | Covered by TC-API-019 | Existing automated test checks the same rule |
| TC-BB-019 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-BB-020 | 12 | Covered by TC-WEB-016 | Existing automated test checks the same rule |
| TC-BB-021 | 12 | Covered by TC-WEB-012 | Existing automated test checks the same rule |
| TC-BB-022 | 11 | **Automated – AT-002** | Duplicate account usability – open DEF-002 |
| TC-BB-023 | 12 | **Automated – AT-003** | Create task, all fields (critical workflow) |
| TC-BB-024 | 11 | Covered by TC-API-042 | Existing automated test checks the same rule |
| TC-BB-025 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-BB-026 | 6 | Keep manual | Display/layout of a 300-char title (DEF-004) is visual; storage half already covered at API level |
| TC-BB-027 | 12 | **Automated – AT-004** | Title shown literally in the rendered page – open DEF-005 (Stage 3 data, see Q4) |
| TC-BB-028 | 10 | **Automated – AT-005** | Create with title only |
| TC-BB-029 | 12 | Covered by TC-WEB-025 | Existing automated test checks the same rule |
| TC-BB-030 | 11 | **Automated – AT-006** | Whitespace title on edit – open DEF-003 |
| TC-BB-031 | 12 | Covered by TC-SEC-012 | Existing automated test checks the same rule |
| TC-BB-032 | 12 | Covered by TC-API-049 | Existing automated test checks the same rule |
| TC-BB-033 | 12 | **Automated – AT-007** | Reopen (state transition) |
| TC-BB-034 | 11 | **Automated – AT-008** | Done label wins over Overdue |
| TC-BB-035 | 11 | **Automated – AT-009** | Delete after the JavaScript confirm dialog |
| TC-BB-036 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-BB-037 | 11 | **Automated – AT-010** | Filter by category (R-10) |
| TC-BB-038 | 11 | **Automated – AT-011** | Filter open |
| TC-BB-039 | 11 | **Automated – AT-012** | Filter done |
| TC-BB-040 | 11 | **Automated – AT-013** | Search by title |
| TC-BB-041 | 11 | **Automated – AT-014** | Combined filters (decision table) – parametrised |
| TC-BB-042 | 10 | **Automated – AT-015** | Search with no match |
| TC-BB-043 | 11 | Covered by TC-API-011 | Existing automated test checks the same rule |
| TC-BB-044 | 11 | Covered by TC-API-011 | Existing automated test checks the same rule |
| TC-BB-045 | 11 | Covered by TC-API-011 | Existing automated test checks the same rule |
| TC-BB-046 | 11 | Covered by TC-API-011 | Existing automated test checks the same rule |
| TC-BB-047 | 11 | Covered by TC-API-011 | Existing automated test checks the same rule |
| TC-BB-048 | 10 | **Automated – AT-016** | Urgency life cycle via edits of the due date – open DEF-006 |
| TC-BB-049 | 11 | Covered by TC-API-046 | Existing automated test checks the same rule |
| TC-BB-050 | 11 | **Automated – AT-017** | Reopen updates dashboard – open DEF-006 |
| TC-BB-051 | 8 | Suitable, deferred | Feasible, score 8 < 10 |
| TC-BB-052 | 12 | Covered by TC-SEC-012 | Existing automated test checks the same rule |
| TC-GUI-001 | 8 | Keep manual | Checklist walkthrough of every form; functional parts covered by the BB automation |
| TC-GUI-002 | 8 | Keep manual | Checklist walkthrough of every button; functional parts covered by BB automation |
| TC-GUI-003 | 8 | Keep manual | 'Opens the page its text names' needs judgement; link existence automated via TC-WEB-018 |
| TC-GUI-004 | 7 | Keep manual | Visible, clear labels are a visual judgement (DEF-009) |
| TC-GUI-005 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-GUI-006 | 7 | Keep manual | Whether a message says what went wrong and how to fix it is a judgement |
| TC-GUI-007 | 4 | Keep manual | Visual consistency is subjective (STQA0910 s.6) |
| TC-GUI-008 | 5 | Keep manual | Spelling review is a human judgement |
| TC-GUI-009 | 6 | Keep manual | App has no images (lead L25); too little value to automate |
| TC-GUI-010 | 7 | Keep manual | Usability at 375/768 px is visual (DEF-016); see Q6 for a DOM proxy; proxy AT-023 (DEF-016) |
| TC-GUI-011 | 6 | Keep manual | Keyboard checklist summary; judgement |
| TC-ACC-001 | 7 | Keep manual | WAVE output must be confirmed against WCAG by a person; see Q6 for DOM proxies; proxy AT-021 (DEF-011) |
| TC-ACC-002 | 7 | Keep manual | axe output needs WCAG confirmation; adding axe-core is an extra install |
| TC-ACC-003 | 7 | Keep manual | Keyboard-only use of every function; judgement of 'usable' |
| TC-ACC-004 | 6 | Keep manual | 'Meaningful' tab order is a judgement |
| TC-ACC-005 | 6 | Keep manual | Visible focus is a visual judgement |
| TC-ACC-006 | 8 | Suitable, deferred | Feasible, score 8 < 10 |
| TC-ACC-007 | 7 | Keep manual | Accessible name/role needs the browser accessibility tree; see Q6; proxies AT-020 (DEF-010), AT-022 (DEF-014) |
| TC-ACC-008 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-ACC-009 | 6 | Keep manual | Contrast, zoom and reflow are visual (DEF-012, DEF-015) |
| TC-CMP-001 | 8 | Suitable, deferred | Feasible, score 8 < 10 |
| TC-CMP-002 | 6 | Keep manual | Safari needs safaridriver remote automation setup; see Q3 |
| TC-CMP-003 | 6 | Keep manual | Firefox needs geckodriver/Firefox; see Q3 |
| TC-CMP-004 | 6 | Keep manual | Edge needs msedgedriver/Edge; see Q3 |
| TC-CMP-005 | 7 | Keep manual | Usability at narrow widths is visual (DEF-016); proxy AT-023 (DEF-016) |
| TC-CMP-006 | 6 | Keep manual | Same, Safari |
| TC-WEB-002 | 10 | **Automated – AT-018** | Browser-enforced register rules + 7/8/9 boundary – open DEF-001 |
| TC-WEB-003 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-WEB-013 | 8 | Keep manual | DevTools view; the hard part (cookie created/removed) is already automated in TC-WEB-012 |
| TC-WEB-014 | 10 | **Automated – AT-019** | Back after logout needs browser history; every action requires login |
| TC-WEB-018 | 9 | Suitable, deferred | Feasible, score 9 < 10 |
| TC-SEC-006 | 8 | Keep manual | Security payload test (P6): stays in Stage 7, referenced only (safety rule) |
| TC-SEC-014 | 9 | Keep manual | Static source review (SAST); stays in Stage 7, referenced only |
