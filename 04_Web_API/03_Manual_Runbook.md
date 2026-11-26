# Manual Runbook – Web and API Testing (Stage 6)

Step-by-step instructions for the 5 Stage 6 test cases that stay manual – TC-WEB-002, 003 (browser half of client-server pairs), TC-WEB-013, 014 (session cookie, Back after logout – L26) and TC-WEB-018 (link check) – and for the observation checks OC-001..006 (assumption A-7). The other 70 test cases are automated ([tests/](tests/)). Expected Results were written in Stage 6A, before execution, from the oracle A-4 in [01_Scope_and_Approach.md](01_Scope_and_Approach.md). The same test cases are in the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) (Status "Not Run").

## Sessions and timing

| Session | Content | Target time |
|---|---|---|
| M0 | Setup: disposable copy, automated run (pytest) | 15 min |
| M1 | Client-side halves: TC-WEB-002, TC-WEB-003 | 20 min |
| M2 | Session & cookie: TC-WEB-013, TC-WEB-014 | 15 min |
| M3 | Link check: TC-WEB-018 | 20 min |
| M4 | 500 page record: OC-004 (observation check) | 10 min |

Total about 80 min in one sitting, on the **same disposable copy** as the automated run of that day (OC-004 needs a 500 found by that run).

## Rules for every session

1. **Never use the live app.** Only http://127.0.0.1:5000 served by the copy in `../tools_out/stage6_app/` (M0 check). The live `pytodo-pro/` must not be running.
2. **Address bar visible** in every screenshot.
3. **No refresh after a submit**; take the screenshot right after one submit.
4. **Browser bubbles are not app messages** ("Please fill in this field." comes from the browser's built-in validation); record them as such.
5. **Confirm before writing.** Only write in Actual Result what you actually saw; otherwise "not observed".
6. **Cookie values are never copied or shown.** Screenshots of the cookie table show name and flags; blur or crop the Value column.
7. **Debug pages (decision Q8):** black out any SECRET_KEY value and the debugger PIN before saving; never click, type into or open the interactive debugger console (that would execute code on the server – out of scope). Raw HTML stays in `../tools_out/stage6/`, never in the repo.
8. **Observation checks (OC-###, A-7)** record behaviour only; they have no Pass/Fail and are not in the TestCases sheet. Write what you saw in the OC table at the end of this runbook.
9. **Existing defects:** an 8-character password refused is DEF-001; duplicate usernames DEF-002; a blank title saved DEF-003. Link them; do not log them again.
10. **Manual users** are `m###_…` with password `Manual12345`; each is registered once, in the browser, in its own TC.

## Evidence naming

- Screenshots: `EV_TC-WEB-0##_<YYYY-MM-DD>_a.png` (or `EV_OC-0##_…`), then `_b`, `_c`, ... into `04_Web_API/evidence/`.
- `<date>` is the date of the session.

---

## M0 – Setup and automated run (15 min)

1. From the workspace root, do steps 0-5 of [01_Scope_and_Approach.md](01_Scope_and_Approach.md), Section 8 (port check, integrity, fresh copy, copy check, start the copy, run pytest). Start the copy **exactly as README.md documents** (`python app.py` in the app folder, debug setting unchanged) and capture its console for OC-006: `mkdir -p ../stage6 && ../../pytodo-pro-qa/.venv/bin/python app.py 2>&1 | tee ../stage6/server_<date>.log` (the raw log stays outside the repo). Keep the copy running.
2. Note the date, the pytest summary line and the integrity output.
3. In the run's logs (`04_Web_API/evidence/EV_TC-*_<date>.log`) note any GET request that returned 500 and its test user (needed for M4).
4. Note the pytest summary: the 4 automated observation checks always show as *skipped* ("OBSERVATION recorded"); tests reported as *skipped* with "BLOCKED (A-6)" are recorded as Blocked.
5. Open Chrome 156, 100% zoom, a new window with no other tabs on 127.0.0.1:5000.

**Evidence to send (M0):** pytest summary line, integrity output before the run, list of GET-reproducible 500s (URL + test user), confirmation that the start command and debug setting were exactly as README.md documents.

---

## M1 – Client-side halves (20 min)

#### TC-WEB-002 – Record which register-form rules the browser enforces and check that browser hint and server agree at the password boundary 7/8/9

- **Technique:** Client-server validation (browser half; BVA password 7/8/9)
- **Preconditions:** Manual session on the disposable app copy of the current run (03_Manual_Runbook.md, M0); Chrome 156 desktop, 100% zoom (A-3); DevTools open; address bar visible; logged out; on /register
- **Test data:** Both fields empty; username cd / Manual12345; m002_pw7 / Abcdefg (7); m002_pw8 / Abcdefgh (8); m002_pw9 / Abcdefghi (9)

Steps:

1. Click Register with both fields empty; screenshot the browser message.
2. Enter cd / Manual12345, click Register; screenshot.
3. Enter m002_pw7 / Abcdefg, click Register; screenshot.
4. Enter m002_pw8 / Abcdefgh, click Register; screenshot; log out if logged in.
5. Enter m002_pw9 / Abcdefghi, click Register; screenshot; log out.
6. DevTools Elements: note the attributes of the username and password inputs.

**Expected (with source):** Hard: an empty form creates no account (STQA07 s.8 'Required field check'); the 2-character username is refused with an error message (REQ-02, /register UI hint '(3-20 chars, letters/numbers/underscore)', Stage 3 TC-BB-002..008); the 7-character password is refused, the 8- and 9-character passwords are accepted, so the hint '(min 8 characters)' and the server rule agree (REQ-03, /register UI hint '(min 8 characters)', Stage 3 TC-BB-010..012; STQA07 s.10 'Maintain consistent validation rules'). Recorded only: which of these checks the browser itself performs (STQA07 s.10: client-side validation is optional).

**Evidence:** EV_TC-WEB-002_<date>_a.png (empty), _b (cd), _c (7), _d (8), _e (9), _f (attributes). Every Fail gets its own shot (`_a`, `_b`, ...).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: REQ-02, REQ-03; Risk: R-05; Leads: L2.

#### TC-WEB-003 – Record which task-form rules the browser enforces (title required, date format, category choice)

- **Technique:** Client-server validation (browser half)
- **Preconditions:** Manual session on the disposable app copy of the current run (03_Manual_Runbook.md, M0); Chrome 156 desktop, 100% zoom (A-3); DevTools open; address bar visible; logged in as m003_u (registered in the browser with Manual12345); on /tasks/new
- **Test data:** Title empty; title 'M002 date'; date field: try typing 31/02/2026; category list

Steps:

1. Leave Title empty and click Create Task; screenshot.
2. Open the task list; screenshot (no new task).
3. Back on /tasks/new type Title 'M002 date', click into Due Date and try to type 31/02/2026; screenshot what the field shows.
4. Open the Category list; screenshot the options.
5. DevTools Elements: note the attributes of title, due_date and category_id.

**Expected (with source):** Hard: submitting the form with an empty title creates no task (REQ-10; STQA07 s.8 'Required field check'), and the category list offers only None and Work, Personal, Study, Urgent (README.md:42; REQ-18). Recorded only: whether the browser or the server blocks the empty title, and how the date field handles 31/02/2026 (STQA07 s.10: client-side validation is optional; the server half is tested in TC-WEB-006..010).

**Evidence:** EV_TC-WEB-003_<date>_a.png (empty title), _b (list), _c (date), _d (categories), _e (attributes). Every Fail gets its own shot (`_a`, `_b`, ...).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: REQ-10, REQ-11, REQ-18; Risk: R-07; Leads: L10, L11, L12.

**Evidence to send (M1):** screenshots `_a`..`_f` of TC-WEB-002 and `_a`..`_e` of TC-WEB-003; what each browser message said, word for word.

---

## M2 – Session & cookie (15 min)

#### TC-WEB-013 – Record the session cookie and its flags in the browser after login and after logout

- **Technique:** Session & cookie testing (record)
- **Preconditions:** Manual session on the disposable app copy of the current run (03_Manual_Runbook.md, M0); Chrome 156 desktop, 100% zoom (A-3); DevTools open; address bar visible; user m013_u registered in the browser (password Manual12345); logged out
- **Test data:** Login m013_u / Manual12345

Steps:

1. Log in.
2. DevTools > Application > Cookies > http://127.0.0.1:5000: screenshot the session cookie row (Name, Expires/Max-Age, HttpOnly, Secure, SameSite); do not copy the value.
3. Log out.
4. Screenshot the cookie list again.

**Expected (with source):** Hard: after login a session cookie exists; after logout it is removed or emptied (STQA07 s.15 'verifying that cookies are created, deleted … correctly'; REQ-06). Recorded only: HttpOnly, Secure, SameSite (STQA07 s.16 'cookie security flags'; analysis Stage 7) and the expiry, which is the session-timeout value (STQA07 s.16 'session timeout'; decision G12: value recorded, analysis Stage 7).

**Evidence:** EV_TC-WEB-013_<date>_a.png (after login), _b (after logout). Every Fail gets its own shot (`_a`, `_b`, ...).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: REQ-06; Risk: R-08; Leads: –.

#### TC-WEB-014 – After logout, the browser Back button does not give access to the app again

- **Technique:** Session & cookie testing (logout behaviour, browser Back)
- **Preconditions:** Manual session on the disposable app copy of the current run (03_Manual_Runbook.md, M0); Chrome 156 desktop, 100% zoom (A-3); DevTools open; address bar visible; user m014_u registered in the browser with one task 'M013 private'; logged in on the task list
- **Test data:** Task 'M013 private'

Steps:

1. On the task list open DevTools > Network, reload, select the document request and screenshot its response headers (look for Cache-Control).
2. Click Log out.
3. Press the browser Back button; screenshot.
4. Click Dashboard (or any link/button); screenshot.
5. Reload the page; screenshot.

**Expected (with source):** Hard: after logout every action and reload requires login (REQ-06 'log out … ends the session'; STQA07 s.16 'logout behavior', 'back/forward browser functionality'). Recorded only: whether Back shows the cached task list with data, and the Cache-Control header (STQA07 s.17 'caching behavior validation'); security impact in Stage 7 (NFR-01, lead L26). Re-sending a saved pre-logout cookie (session replay) is not done here (Stage 7, lead L39).

**Evidence:** EV_TC-WEB-014_<date>_a.png (headers), _b (Back), _c (click), _d (reload). Every Fail gets its own shot (`_a`, `_b`, ...).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: REQ-06; Risk: R-08; Leads: L26, L39.

**Evidence to send (M2):** screenshots of TC-WEB-013 and TC-WEB-014; the flags as shown (HttpOnly, Secure, SameSite, Expires); the Cache-Control value or "none".

---

## M3 – Link check (20 min)

#### TC-WEB-018 – Every link on every screen leads to a page that exists

- **Technique:** Navigation & redirect testing (link check)
- **Preconditions:** Manual session on the disposable app copy of the current run (03_Manual_Runbook.md, M0); Chrome 156 desktop, 100% zoom (A-3); DevTools open; address bar visible; user m018_u registered in the browser with one task 'M017 task'
- **Test data:** Screens: Login, Register (logged out); Task list, New task, Edit task, Dashboard (logged in)

Steps:

1. On each screen run in the DevTools Console: [...document.links].map(a => a.href) and screenshot the list.
2. Open each listed address once (new tab) and note the status in DevTools > Network.
3. Include the stylesheet link (Network: style.css).

**Expected (with source):** No link and no stylesheet returns 404 or 5xx (STQA07 s.15 'no "404 Not Found" errors on internal, external, or anchor links'). Menu, link targets and Back/Forward were already walked in Stage 5 (TC-GUI-003, TC-GUI-005); this check adds the status of every target.

**Evidence:** EV_TC-WEB-018_<date>_a.png .. one per screen. Every Fail gets its own shot (`_a`, `_b`, ...).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: –; Leads: –.

**Evidence to send (M3):** one screenshot per screen with the link list; any link with a status other than 200/302.

---

## M4 – 500 page record (10 min)

#### OC-004 – Record a 500 error page in the browser (screenshot) when the automated run found a GET-reproducible 500

- **Technique:** Observation check (A-7) - records only, no pass/fail
- **Preconditions:** Manual session on the disposable app copy of the current run (03_Manual_Runbook.md, M0); Chrome 156 desktop, 100% zoom (A-3); DevTools open; address bar visible; the automated run of the same copy produced at least one 500 that can be reproduced with a GET (for example the task list of a user whose stored due date breaks it; see the run's EV_TC-*.log files)
- **Test data:** Credentials and URL of the 500 case from the automated run (all test users have the password Passw0rd123)

Steps:

1. Log in in the browser as the test user of that case.
2. Open the URL once.
3. Screenshot the page; before saving, black out any SECRET_KEY value and the debugger PIN.
4. Do NOT click, type into or open the interactive debugger console.
5. Close the tab. If no GET-reproducible 500 exists, record "not possible" with the reason.

**Expected (with source):** Records: Redacted screenshot of the page, URL, test user; whether a Werkzeug debugger/traceback is shown. Source: former TC-WEB-022 (debug-page screenshot; the hard check is in the error-handling TC).

**Evidence:** EV_OC-004_<date>_a.png (redacted); raw HTML only in ../tools_out/stage6/. 

Record in the OC table below (no Pass/Fail). Req: –; Risk: –; Leads: L13.

**Evidence to send (M4):** the redacted screenshot, the URL and test user used, or "not possible: no GET-reproducible 500 in this run".

---

## Observation checks (A-7)

Observation checks record behaviour for which no source gives a pass/fail rule. They are **not test cases**: they are not in the TestCases sheet, have no Pass/Fail, and are not counted in the metrics. The automated ones run with pytest (`tests/test_observations.py`, marker `observation`) and always end as *skipped* with "OBSERVATION recorded"; what they saw is in `evidence/EV_OC-0##_<date>.log` and in the JUnit property `observation`.

| OC | Records | Source of the check | How | Result (fill after the run) |
|---|---|---|---|---|
| OC-001 | Status of GET /api/tasks on the registering client right after POST /api/register (200 = logged in automatically). | G1 (was a recorded line in TC-API-002) | automated (pytest) || 2026-11-09 run: registration logs the user in automatically (same client GET /api/tasks → 200). EV_OC-001_2026-11-09_a.log |
| OC-002 | Field names of the create response and the GET response; presence of user_id; fields beyond the README data model (e.g. category, urgency). | former TC-API-011 (task fields; no README API clause, decision G3) | automated (pytest) || 2026-11-09 run: create and GET responses carry id, title, description, category_id, category, due_date, done, urgency, completed_at, created_at; user_id absent; category and urgency are extra to README.md:43. EV_OC-002_2026-11-09_a.log |
| OC-003 | completed_at after done=true and after done=false. | G9 (was a recorded line in TC-API-034) | automated (pytest) || 2026-11-09 run: completed_at set when done ('2026-11-09 02:49:17'), cleared to null when reopened. EV_OC-003_2026-11-09_a.log |
| OC-004 | Redacted screenshot of the page, URL, test user; whether a Werkzeug debugger/traceback is shown. | former TC-WEB-022 (debug-page screenshot; the hard check is in the error-handling TC) | manual, M4 | 2026-11-09: Logged in as a manual test user, opened GET /api/tasks?q=Mum%27s in Chrome 156. Response: Werkzeug interactive debugger page (HTML, not JSON) titled "sqlite3.OperationalError: near "s": syntax error". Page shows the full traceback: absolute file paths of the app copy and the QA venv (site-packages/flask/app.py), function names (wrapper, api_list_tasks), line numbers and source lines including the database call (app source lines redacted in the evidence). Debugger console not opened; no SECRET_KEY or PIN visible in the capture. Confirms TC-WEB-023 / TC-API-045 finding (DEF-018 debug page, DEF-022 apostrophe search). Security impact (information disclosure, SQL error on a quote character) rated in Stage 7. EV_OC-004_2026-11-09_a.png |
| OC-005 | JSON error body of POST /api/register for username 'ab' and for password 'Abcdefg'; visible error text of POST /register for the same data. | lead L37 (STQA07 s.10 'meaningful but safe error messages'; no sourced pass/fail threshold) | automated (pytest) || 2026-11-09 run: API gives only {"error": "invalid username"} / {"error": "invalid password"} (400); the web form states the rule ("…must be 3-20 characters (letters, numbers, underscore).", "…must be at least 8 characters."). EV_OC-005_2026-11-09_a.log |
| OC-006 | The copy's console output during the run, filtered and redacted into EV_OC-006_<date>.log; whether any line other than the access log reports a refused input; number of tracebacks. | lead L38 (STQA07 s.10 'Log validation failures'; no sourced pass/fail threshold) | manual, end of the sitting | 2026-11-09: Copy console from the automated run (server_2026-11-09_run-a.log) filtered (app source lines removed, debugger PIN redacted) into the evidence log. Log contains 88 Traceback entries (counted with: `grep -c '^Traceback' 04_Web_API/evidence/EV_OC-006_2026-11-09.log`, run from the repo root; the 500 responses of run a). Refused inputs (validation failures) appear only as standard access-log lines with status 400; the app writes no message stating what was refused or why. Recorded only (L38); logging/monitoring assessment in Stage 7. EV_OC-006_2026-11-09.log |

---

## End of the sitting

1. Stop the copy (Ctrl+C in its terminal; or `lsof -nP -iTCP:5000 -sTCP:LISTEN`, then `kill -TERM <both pids>`).
2. **OC-006 (server log, record only):** from the workspace root create the evidence file without app source lines and without the debugger PIN:
   `grep -v '^  ' tools_out/stage6/server_<date>.log | sed -E 's/(Debugger PIN:).*/\1 <redacted>/' > pytodo-pro-qa/04_Web_API/evidence/EV_OC-006_<date>.log`
   (indented lines are traceback frames and app code; they are dropped so no app source enters the repo). Count the `Traceback` lines and note whether any line other than the access log (`127.0.0.1 - - [...] "POST ... HTTP/1.1" 400 -`) mentions a refused input. Write the result in the OC table.
3. `rm -rf tools_out/stage6_app` (from the workspace root).
4. `python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify` – must show MODIFIED 0, DELETED 0.

**Evidence to send (end):** EV_OC-006_<date>.log and its result line; integrity output.
