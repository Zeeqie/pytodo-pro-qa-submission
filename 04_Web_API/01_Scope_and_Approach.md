# Scope and Approach – Web and API Testing (Stage 6)

Stage 6 covers the brief's "Project Week 4 – Web and API Testing". This document fixes objectives, scope, oracle, assumptions, environment and evidence rules **before** execution. Recon: [00_Recon_Web_API.md](00_Recon_Web_API.md). Test data: [02_Request_Test_Data.md](02_Request_Test_Data.md). Manual checks and observation checks: [03_Manual_Runbook.md](03_Manual_Runbook.md). Change log: [04_Change_Log.md](04_Change_Log.md). Automated suite: [tests/](tests/) (pytest). Test cases: TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) (TC-WEB-001..025, TC-API-001..050, Status "Not Run").

## 1. Objectives

1. Check that the server enforces its own validation rules when the browser is bypassed (client-server validation, STQA07 s.7-10).
2. Check that the 9 JSON API endpoints work as the README describes: valid requests, invalid/missing/wrong-type/edge inputs, status codes and response content (brief Week 4; STQA07 s.11-13).
3. Check the web layer at HTTP level: session & cookie behaviour, navigation & redirects, error handling (STQA07 s.14-17).
4. Compare UI and API behaviour for the same input (brief: "Compare UI and server-side/API behaviour where relevant").
5. Produce an automated suite that Week 6 can reuse as a regression suite.

## 2. Scope

| STQA07 layer | In scope | Test cases |
|---|---|---|
| **Client-server validation** (s.7-10) | Browser half (manual) and server half (same rule sent directly) for the register, login and task forms; UI-vs-API comparisons | TC-WEB-002..011, TC-API-042..046 (15) |
| **API testing** (s.11-13) | All 9 endpoints: **contract** (README.md:29-38, 11 TCs), **functional** (valid + negative), **end-to-end** workflows | TC-API-001..041, 047..050 (45) |
| **Web application testing** (s.14-17) | A-5 smoke test; session & cookie (incl. logout, browser Back – L26, multiple login, cookie flags recorded); navigation & redirect (incl. link check, wrong method, missing ids); error handling (error page content); web workflows | TC-WEB-001, 012..025 (15) |

### Out of scope (and why)

| Item | Reason |
|---|---|
| Mobile app testing (STQA07 s.18-20) | PyTodo Pro has no native or hybrid client; its only mobile form is mobile web, already tested in Stage 5 (TC-CMP-005/006, DEF-016). Recon Section 2. |
| Security test types: injection payloads (L5), script in titles (DEF-005), CSRF (L8), secret key / debug analysis (L13), session replay (L39), TLS | Stage 7 (brief Week 5, STQA08, NFR-01). |
| Analysis of cookie flags and session timeout | Stage 7. Stage 6 records the values (TC-WEB-013). |
| Another user's tasks: read, update, delete (L36, L6; REQ-08) | Stage 7 STRIDE (decision Q6). No Stage 6 test uses another user's task id. |
| `/api/categories` without login (L4) | Stage 7 (categories are global, recon 7.3). |
| Performance (response time, load) | Stage 7 (NFR-04). |
| Visual GUI, compatibility, accessibility, usability (incl. pre-filled edit form, G10) | Done in Stage 5. |
| REQ-21 / DEF-007, DEF-008 boundaries (7-day counter) | Unit level only (Stage 4); not practical over HTTP. |
| `/static/<path>` | Framework feature, no app logic (stylesheet status is part of the link check TC-WEB-018). |
| Pagination parity web vs API (L35) | No oracle for the expected counts; recorded as lead only. |

**Boundary cases (Stage 6 / Stage 7):**
- TC-WEB-016 sends logged-out requests to protected web routes, including POSTs on an existing task id. This is the REQ-07 authentication check (as Stage 3 TC-BB-020), not a cross-user attack, so it stays in Stage 6.
- TC-WEB-015 switches a client from user A to user B. It only checks that the client then acts as B (an empty list); it never requests A's task ids.
- TC-WEB-012 checks the state after logout with a **normal client that applies the logout response**. Re-sending a cookie saved before logout is session replay: Stage 7, lead L39.
- TC-WEB-013/014 record cookie flags, Back-after-logout and Cache-Control; the security assessment is Stage 7 (L26, NFR-01).
- TC-WEB-023 fails if an error response exposes internals (STQA07 s.16). That failure is logged as a Stage 6 defect; its security rating is done in Stage 7 (L13).
- TC-API-044/045 use normal apostrophe text only (`Mum's`, `O'Brien`; decision Q7). Injection-style payloads are Stage 7.

## 3. Oracle and assumptions

**A-4 (decided 2026-11-08).** Expected results come from, in this order:

1. **App documentation:** README.md (routes, API bodies, data model, urgency), the spec docstrings in helpers.py (accepted as app documentation since Stage 2, e.g. REQ-02, REQ-03), and REQ-##/NFR-## in the workbook.
2. **STQA07** (lecturer slides "Web, API, and Mobile Testing"): status-code table s.13 (200, 201, 400, 401, 403, 404, 500), best practices s.10 ("Never trust client input", "Maintain consistent validation rules", "Return meaningful but safe error messages"), s.5 ("data integrity enforcement"), web-specific areas s.15-16.
3. **RFC 9110** (HTTP Semantics), only where 1 and 2 are silent (405 + Allow §15.5.6, 415 §15.5.16, 409 §15.5.10, idempotent DELETE §9.2.2).

**Classification rule (A-4):**
- A **5xx caused by client input** → **DEF**.
- Input accepted against a documented rule (README, spec, REQ, STQA07 rule) → **DEF**.
- An **unusual but valid** status (e.g. 200 when deleting a missing task, a redirect instead of 404, a lenient 200 for an odd page value) → **observation** (or IMP), unless a cited source says otherwise.
- Existing defects are **linked, not duplicated**: DEF-001, DEF-002, DEF-003, DEF-006.

Expected results are **never** taken from what the code does. The code (recon, leads L1-L39) was used only to decide *where* to test.

**Source abbreviations in Expected Results:** `README.md:N`; UI text (e.g. `/register UI hint`); `REQ-##`; `TC-BB-###` (earlier-stage test case with the same rule); `STQA07 s.N`; `RFC 9110 §N`; `A-4`; `G#` (oracle-gap decision, Section 4).

### Further assumptions

| ID | Assumption | Basis |
|---|---|---|
| A-5 | One session cookie authenticates both the web pages and the API of the same user, so a client logged in through the web form may call the API. Checked first by the smoke test **TC-WEB-001** (file `test_00_smoke.py`); if it does not pass, every test that logs in through the web form is reported Blocked. | README.md:29 (API is session-cookie authenticated); web and API are one app on one origin. |
| A-6 | A test whose **setup** step fails ("precondition failed") is reported **Blocked**, not Fail (pytest shows it as skipped with "BLOCKED (A-6)"). Steps that are part of what a TC checks never use the setup helper, so a defect there is always a Fail. | Workbook README: Blocked = could not run (state why). |
| A-7 | **Unfailable tests.** A TC needs at least one hard assertion with a cited source. A check without one is not a TC: it becomes an **observation check OC-###** in 03_Manual_Runbook.md (automated ones are pytest tests marked `observation` that only record and always end as skipped, so they never count as Pass or Fail in the console summary, the JUnit totals or the workbook metrics). | SQA-lead decision 2026-11-09. Moves listed in Section 5. |

(A-1: Stage 4; A-2, A-3: Stage 5.)

## 4. Oracle-gap decisions (SQA lead, 2026-11-09)

| Gap | What is not documented | Decision | Hard assertion (source) | Recorded only | TCs / OCs |
|---|---|---|---|---|---|
| G1 | Whether registration also logs the user in | → OC | – | Status of the next API call | OC-001; all fixtures log in explicitly |
| G2 | Redirect destination for logged-out access and after actions | Keep | Logged-out access shows no protected content: redirect or 401/403 (REQ-07; STQA07 s.16 "Navigation & Redirect Testing") | Destination | TC-WEB-012, 016, 017, 024 |
| G3 | API response fields beyond the README | Keep | Only what the README API section states (contract clauses) and the request-body field names read back | Other fields (`urgency` name, `category`, `user_id`, error key) | TC-API-001..011; OC-002 |
| G4 | Pagination defaults, first page number, order | Keep | No 5xx for odd page values (A-4; STQA07 s.13 500); pages do not exceed per_page and cover all tasks once | Defaults, numbering, order | TC-API-024, 025 |
| G5 | Status code of a refused web form | Keep | Data not saved **and** an error message shown (STQA07 s.16 "Form Validation Testing", "proper error messages") | 200 vs 400, redirect target | TC-WEB-004..011 |
| G6 | "Title is required" | Confirmed | API create refuses a blank title, so web create/edit and API update must too (STQA07 s.10 "Maintain consistent validation rules", primary); REQ-10 / DEF-003 secondary | – | TC-WEB-006, 010; TC-API-028, 036, 042 |
| G7 | JSON field types (`done`) | Keep | `"false"` or 0 stored as done = defect; pass = 400 or correct meaning (STQA07 s.10 "Never trust client input", s.5 "data integrity enforcement") | – | TC-API-035 (also 017, 029, 033) |
| G8 | Unknown filter values | Keep | No 5xx; `status=DONE` must not return a task that is not done | Result per value | TC-API-026, TC-WEB-021 |
| G9 | `completed_at` after reopening | → OC | – | Value after reopen | OC-003 |
| G10 | Edit form pre-filled | Dropped | – | – | Usability, Stage 5 (UO-014) |
| G11 | Effect of logout on another client of the same user | Keep (STQA07 s.16 "multiple login handling") | Logout on client A causes no 5xx for client B's own normal requests | Exact behaviour | TC-WEB-015 |
| G12 | Session timeout | Keep (STQA07 s.16 "session timeout") | – (TC-WEB-013 has its own hard assertion) | Expiry value; analysis Stage 7 | TC-WEB-013 |

**Remaining oracle gaps (recorded, not judged):** G2 destination; G3 undocumented response fields; G4 defaults/numbering/order; G5 status code; G8 result for unknown filter values; G11 exact behaviour; G12 timeout value; **G13: no documented maximum length** for title, description or password, so upper-boundary BVA is not possible (username has a documented 3-20 limit and is tested at 2/3/20/21).

## 5. Moved by A-7

| From | To | Why |
|---|---|---|
| TC-API-011 (task fields, user_id) | OC-002 | No README API clause for response fields (G3) |
| TC-WEB-022 (500 page screenshot in the browser) | OC-004 | Record only; the sourced hard check (no internals in error responses, STQA07 s.16) is automated in TC-WEB-023 |
| Recorded line in TC-API-002 (registration auto-login) | OC-001 | G1 |
| Recorded line in TC-API-034 (completed_at after reopen) | OC-003 | G9 |
| Lead L37 (API error message wording) | OC-005 | No sourced pass/fail threshold |
| Lead L38 (no logging of validation failures) | OC-006 (manual: server console captured during the run) | Record only (step 4) |
| Pre-filled edit form check in the edit workflow | dropped | G10, usability |

All other TCs were re-checked: each has at least one sourced hard assertion. IDs were renumbered without gaps; the old-to-new mapping is in [04_Change_Log.md](04_Change_Log.md).

## 6. Expected Results are frozen

**Expected Results are frozen at design. After execution, test CODE may be fixed (logged in a change log); any change to an Expected Result requires SQA-lead approval and a change-log entry.** The change log is [04_Change_Log.md](04_Change_Log.md).

## 7. Entry and exit criteria

**Entry:** branch `stage-06-web-api`; app integrity MODIFIED 0, DELETED 0; requirements-qa.txt installed in `.venv` (pytest 9.2.0, requests 2.34.2); disposable copy prepared and verified (Section 8); Stage 6 guard passes; 75 TCs in the workbook with frozen Expected Results.

**Exit:** all 75 TCs have a status (Pass / Fail / Blocked with reason); every Fail links a DEF (or, for an unusual-but-valid result, an observation per A-4); the 6 OCs have their records; evidence for every executed TC and OC; RTM updated; app integrity MODIFIED 0, DELETED 0 after the run; copy deleted.

## 8. Environment (mandatory procedure, decision Q3)

**Rule:** all Stage 6 requests go to a hash-checked **copy** of the app with a **fresh database per run**. Never send requests to the live `pytodo-pro/` app or its database. The pytest guard in [tests/conftest.py](tests/conftest.py) enforces this before the first request.

| Item | Value |
|---|---|
| Machine | macOS 26.5, Apple M1 (environment_record.md) |
| App under test | Copy of PyTodo Pro (fingerprint c9037094...a3ab) in `../tools_out/stage6_app/`, started with `python app.py` (Flask 3.0.3 dev server, debug on, Python 3.12.15), http://127.0.0.1:5000 |
| HTTP client | Python `requests` 2.34.2 (urllib3 2.8.0) in `.venv` |
| Test runner | pytest 9.2.0 |
| Manual | Chrome 156 (baseline A-3) with DevTools |
| Slides | STQA07, `00_References/slides/` (gitignored) |

**One run (from the workspace root `STQA_Project/`):**

```bash
# 0. Port 5000 must be free (the live app must NOT be running)
lsof -nP -iTCP:5000 -sTCP:LISTEN && echo "STOP: port 5000 in use" || echo "port 5000 free"
# 1. Original app unchanged
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify
# 2. Fresh copy (no database, no bytecode), outside the repo
rm -rf tools_out/stage6_app && rsync -a --exclude .DS_Store --exclude pytodo_pro.db --exclude __pycache__ pytodo-pro/ tools_out/stage6_app/
# 3. Copy equals the baseline (UNCHANGED 11, NEW 0)
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify --app tools_out/stage6_app
# 4. Start the copy in its own terminal EXACTLY as README.md documents (`python app.py` in the app folder; creates an empty DB
#    with the 4 categories). The console is captured for OC-006; the raw log stays outside the repo.
mkdir -p tools_out/stage6 && cd tools_out/stage6_app && ../../pytodo-pro-qa/.venv/bin/python app.py 2>&1 | tee ../stage6/server_<YYYY-MM-DD>.log
# 5. Automated tests (second terminal, from pytodo-pro-qa/); the guard checks port owner, copy hashes, fresh DB
cd pytodo-pro-qa
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest 04_Web_API/tests -v -rs \
  --junitxml=04_Web_API/results/junit_<YYYY-MM-DD>.xml 2>&1 | tee 04_Web_API/results/pytest_run_<YYYY-MM-DD>.txt
# 6. Manual sessions M1-M4 on the same copy (03_Manual_Runbook.md)
# 7. Stop the copy (Ctrl+C; or kill -TERM <both pids>), delete it, check the original again
rm -rf tools_out/stage6_app
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify
```

`-rs` prints the reason of every skipped test: "BLOCKED (A-6) …" (recorded as Blocked) or "OBSERVATION recorded (A-7)" (an OC, not a TC). A second run needs a new copy (step 2): the guard refuses a database that already has users or tasks. `PYTODO_BASE_URL` and `STAGE6_APP_DIR` override the defaults.

Design verification only: `.venv/bin/python -B -m pytest 04_Web_API/tests --collect-only -q` → 74 collected (70 TCs + 4 automated OCs); with `-m "not observation"` → 70.

Offline self-tests of the test helpers (no app, no requests; these check the test code, they are not test cases): `.venv/bin/python -B -m pytest 04_Web_API/tests_offline -q -p no:cacheprovider` → 15 passed (2026-11-09), including the G5 check that an echoed username alone is not counted as an error message.

**How the copy is started (fixed for every run).** The copy is started exactly as README.md documents: `python app.py` from inside the app folder (README.md:9-14; the interpreter is the project venv, which README.md:11-12 also prescribes). The app's own debug setting (`app.run(debug=True)`, unchanged copy of app.py) is used as supplied: it is **never changed between or during runs**, and no flag, environment variable or wrapper that alters it is used. Only the console output is copied with `tee` (it does not change the command). Earlier sessions used `-B` / `PYTHONDONTWRITEBYTECODE` for the live app; they are not used for the copy, which is deleted after each run.

## 9. Tools

pytest + `requests` (chosen; brief "approved tools such as PyTest"; the Python counterpart of STQA07 s.13 "REST Assured – automated testing"); Chrome DevTools for the manual checks; curl optional for demo requests. Postman/REST Assured/Karate not used (recon Section 9).

## 10. Test users and data

- Every test creates its own users through `POST /api/register` with fixed, unique names (`a###_…` for TC-API-###, `w###_…` for TC-WEB-###, `m###_…` for manual, `oc###_…` for OCs) and the password `Passw0rd123` (11 characters, valid under both readings of DEF-001). Manual users use `Manual12345`.
- Every test logs in explicitly (G1); no test depends on another test or on test order, except that the A-5 smoke test runs first.
- Dates are relative to the run date D (`d(n)` = D+n, YYYY-MM-DD). Only TC-API-011 uses a task due today (DEF-006 re-observed).
- Full list: [02_Request_Test_Data.md](02_Request_Test_Data.md).

## 11. BVA in Stage 6

| TC | Boundary | Values | Source |
|---|---|---|---|
| TC-WEB-002 (browser), TC-WEB-005 (web form route), TC-API-014 (API) | Password minimum 8 – client-server pair (DEF-001) | 7 / 8 / 9 characters | REQ-03 (Requirements sheet, 'Documented (spec)'); hint shown to users on /register '(min 8 characters)'; error message 'at least 8 characters'; Stage 3 TC-BB-010..012 |
| TC-API-012 | Username 3-20 | 2 / 3 / 20 / 21 characters | REQ-02 (Requirements sheet, 'Documented (spec)'); hint shown to users on /register '(3-20 chars, letters/numbers/underscore)'; Stage 3 TC-BB-002..007. README.md does not state the rule. |
| TC-API-011 | Urgency by due date | D-1, D, D+1, D+2, D+3, none, done | README.md:45-47 (labels, 'Due Soon (due within 2 days)', 'or Done'); REQ-19; Stage 3 TC-BB-043..047 |
| TC-API-031 | Calendar dates (month, leap year) | 2026-02-28 / 02-29, 2028-02-29, 2026-12-31 / 13-01 / 00-10 | README.md:34, REQ-11 |
| TC-API-025 | Page values | per_page 0, -1; page -1 | README.md:33, G4 |
| – | Title, description, password maximum | not tested: no documented maximum (G13) | – |

Username boundaries on the web form were tested through the browser in Stage 3 (TC-BB-002..007).

## 12. Traceability: risks and recon leads

**Top risks 1-5.** The recon does not keep a separate top-5 list; the ranking is the Stage 2 risk matrix sorted by score ([02_Scope_Risk_Matrix_and_Technique_Plan.md](../01_Black_Box/02_Scope_Risk_Matrix_and_Technique_Plan.md), Section 3; Risks sheet), whose first five rows are R-01..R-05.

| Rank | Risk (Risks sheet) | Score | R-ID | Stage 6 TCs | Stage 7 |
|---|---|---|---|---|---|
| 1 | Urgency labels are wrong (especially tasks due today), so users miss deadlines and dashboard counts are wrong | 9 | R-01 | TC-API-010, 011, 040, 046 | – |
| 2 | A user can delete another user's tasks through the API | 9 | R-02 | none | **Stage 7 – not tested** (L6, L36) |
| 3 | Injection through search (SQL) or task title (script/XSS) | 9 | R-03 | TC-API-044, 045 (normal apostrophe text only) | Injection payloads: **Stage 7 – not tested** |
| 4 | Duplicate usernames break login and account identity | 9 | R-04 | TC-API-015 | – |
| 5 | A valid 8-character password is rejected at registration | 6 | R-05 | TC-WEB-002, 004, 005; TC-API-014 | – |

**DELETE of a missing task returning 200** is covered by **TC-API-039**: its hard assertions are no 5xx (A-4; STQA07 s.13), first delete of an existing task 200/204, and the other task kept; the 200 for the missing id is recorded as an **observation only, not a defect** (A-4; RFC 9110 §9.2.2 idempotent DELETE; lead L32).


| Item | TC / OC | Note |
|---|---|---|
| R-01 Urgency/dashboard wrong | TC-API-010, 011, 040, 046 | |
| R-02 Cross-user delete through the API | **Stage 7 – not tested** | L6, L36 |
| R-03 Injection | TC-API-044, 045 (normal apostrophe text only) | Injection payloads: **Stage 7 – not tested** |
| R-04 Duplicate usernames | TC-API-015 | DEF-002 linked |
| R-05 8-character password refused | TC-WEB-002, 004, 005; TC-API-014 | DEF-001 linked |
| L4 `/api/categories` without login | **Stage 7 – not tested** | Auth impact; categories are global |
| L10 Title not checked (web, API PUT) | TC-WEB-003, 006, 010; TC-API-028, 036, 042 | G6 |
| L11 due_date not format-checked | TC-WEB-003, 007, 009; TC-API-030, 031, 037, 050 | TC-API-050 = end-to-end chain (web create, API create, API update, list after each) |
| L12 category_id not checked | TC-WEB-003, 008; TC-API-032, 033, 037 | |
| L13 Debug mode / error pages | TC-WEB-023; OC-004 | Security rating: Stage 7 |
| L14 Non-string username | TC-API-017, 021 | |
| L15 `done: "false"` | TC-API-035 | G7 |
| L26 Back after logout | TC-WEB-014 (and state after logout in TC-WEB-012) | Security impact: **Stage 7 – not tested** |
| L28 JSON not an object | TC-API-018; TC-WEB-023 | |
| L29 Non-string title | TC-API-029 | |
| L30 Bad date committed before crash | TC-API-030, 031, 050; TC-WEB-023 | |
| L31 `title: null` on PUT | TC-API-036; TC-WEB-023 | |
| L32 DELETE of a missing id → 200 | TC-API-039 | 200 recorded as observation only, not a defect (A-4); hard: no 5xx |
| L33 HTML errors under `/api` | TC-API-027, 041 (JSON expected, README.md:29-38); TC-WEB-022 (web pages) | |
| L34 Refused web forms return 200 | TC-WEB-004 (status recorded, G5) | |
| L35 Web list vs API page size | – | No oracle; lead only |
| L36 Another user's task | **Stage 7 – not tested** | Decision Q6 |
| L37 API error message wording | OC-005 | |
| L38 No logging of validation failures | OC-006 | Server console captured during the run; record only |
| L39 Session replay (cookie saved before logout) | **Stage 7 – not tested** | New lead (recon_report.md) |
| Cookie-flag analysis | **Stage 7 – not tested** | Values recorded in TC-WEB-012 (automated) and TC-WEB-013 (DevTools) |

## 13. Evidence

| Kind | Name | Where |
|---|---|---|
| Server console of the copy (OC-006) | `EV_OC-006_<YYYY-MM-DD>.log` (filtered: no indented traceback/source lines; debugger PIN redacted) | `04_Web_API/evidence/`; raw `server_<date>.log` only in `../tools_out/stage6/` |
| Request/response capture per automated TC or OC | `EV_TC-<ID>_<YYYY-MM-DD>.log`, `EV_OC-<ID>_<YYYY-MM-DD>.log` (written by the `log` fixture; session cookie values redacted, flags kept) | `04_Web_API/evidence/` |
| Screenshots (manual TCs, OC-004, every Fail) | `EV_TC-<ID>_<YYYY-MM-DD>_a.png`, `_b`, …; `EV_OC-004_<date>_a.png` | `04_Web_API/evidence/` |
| pytest results | `junit_<date>.xml` (observations as JUnit properties), `pytest_run_<date>.txt` (console with `-rs` reasons) | `04_Web_API/results/` |
| Werkzeug debug pages (raw HTML) | `<TC-ID>_<date>_<n>.html` | `../tools_out/stage6/` only, never committed (decision Q8) |

Debug-page screenshots: SECRET_KEY and debugger PIN blacked out; the interactive debugger console is never used (decision Q8). No HTML report (pytest-html not installed); the console log plus JUnit XML is the report.

## 14. Status rules

- Pass = all hard assertions hold; Fail = a hard assertion fails (link DEF, or observation for an unusual-but-valid result per A-4); Blocked = setup failed (A-6) or the A-5 smoke test did not pass; Not Run = designed.
- Recorded values (`*** OBSERVATION` lines in the logs, JUnit property `observation`) never change Pass to Fail; they are reviewed after the run and may become observations, IMPs or lead updates.
- Observation checks OC-### have no status and are not in the TestCases sheet or the metrics.

## 15. Limitations

- STQA07 was read as text extracted from the PDF (pypdf); slide diagrams were not reviewed visually.
- Single tester; macOS and Chrome only for the manual checks.
- The automated tests have not been run against any app yet: only `--collect-only`, pyflakes and the offline self-tests of the helper functions (04_Web_API/tests_offline, 15 passed). Test-code errors may show up in the first run; they are fixed in the code and logged (Section 6), never by changing an Expected Result.
- "Error message shown" (G5) is detected as words that appear after a refused submit but not on a fresh load of the same page; the message wording itself is not judged.
- The web dashboard counters and the presence of tasks on the web list are read from the visible page text.
- Session timeout and long-idle behaviour are not tested (G12); real HTTPS is not available (dev server).

## 16. Brief coverage (Week 4)

| Brief item | Where | Test cases |
|---|---|---|
| Activity: "Test major web workflows and client-server validation." | Layers 1 and 3 | TC-WEB-002..011, 017, 024, 025; TC-API-042..046, 049, 050 |
| Activity: "Identify important REST API endpoints." | 00_Recon_Web_API.md Section 3.2; contract | TC-API-001..011 |
| Activity: "Test valid requests and expected responses." | Contract + end-to-end | TC-API-002..011, 047..050 |
| Activity: "Test invalid inputs, missing data, incorrect data types and edge conditions." | Functional API, server halves | TC-API-012..041; TC-WEB-004..011, 019..021 |
| Activity: "Validate relevant HTTP status codes and response content." | Every automated TC asserts status and content | all TC-API; TC-WEB-001, 012..025 |
| Activity: "Compare UI and server-side/API behaviour where relevant." | UI-vs-API comparisons and client-server pairs | TC-API-042..046, 049, 050; TC-WEB-002/003 with their server halves |
| Deliverable: "Web test scenarios." | TestCases sheet, 03_Manual_Runbook.md | TC-WEB-001..025 |
| Deliverable: "API test suite." | tests/ (pytest) | TC-API-001..050 (+ automated TC-WEB) |
| Deliverable: "Request/test data." | 02_Request_Test_Data.md | all |
| Deliverable: "Expected versus actual status/response." | TestCases sheet (Expected now, Actual after execution); per-TC logs | all |
| Deliverable: "Execution evidence and defects." | evidence/, results/, Defects sheet | after execution |

## 17. Counts

75 test cases: 25 TC-WEB, 50 TC-API; 70 automated (pytest), 5 manual (TC-WEB-002, 003, 013, 014, 018). By layer: client-server validation 15, API 45, web 15. Plus 6 observation checks (OC-001..003 and OC-005 automated, OC-004 and OC-006 manual), which are not test cases.

| Technique (main) | TCs |
|---|---|
| Equivalence partitioning (EP) | 21 |
| Client-server validation (pairs, UI vs API) | 12 |
| Contract | 11 |
| Error guessing | 6 |
| End-to-end workflow | 6 |
| Boundary value analysis (BVA) | 5 (plus BVA inside TC-WEB-002 and TC-API-011) |
| Decision table | 4 |
| Session & cookie testing | 3 |
| State transition | 2 |
| Navigation & redirect testing | 2 |
| Error handling testing | 2 |
| Smoke test (A-5) | 1 |
