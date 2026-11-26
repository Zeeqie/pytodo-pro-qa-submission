# Observation Log – Web and API Testing (Stage 6)

Behaviour seen during Stage 6 that is **not judged** as Pass/Fail. Each entry has no sourced pass/fail rule, or its rule was met and only the detail is recorded (oracle A-4: an unusual but valid status is an observation, not a defect). Observations are not test cases and are not counted in the metrics. Items with a security angle are carried to Stage 7 in [../05_Security_Performance/00_Leads_from_Stage6.md](../05_Security_Performance/00_Leads_from_Stage6.md).

Run: _a, 2026-11-09 (automated, pytest + requests) and the manual session of 2026-11-09 (Chrome 156), both on a disposable, hash-checked copy of the app with a fresh database.

## Run observations

| ID | Observation | Seen in (TC, result) | Oracle gap / lead | Evidence |
|---|---|---|---|---|
| OB-01 | DELETE of a task id that does not exist, and a second DELETE of the same task, return 200 `{"result": "ok"}` (not 404). | TC-API-039 (Pass; no 5xx is the hard check) | L32; RFC 9110 allows either | EV_TC-API-039_2026-11-09_a.log |
| OB-02 | Web routes with a numeric task id that does not exist (/tasks/999999/edit, toggle, delete) redirect to / (302) instead of answering 404; a non-numeric id (/tasks/abc/edit) gives 404. | TC-WEB-020 (Pass; no 5xx is the hard check) | G2 (destination not documented) | EV_TC-WEB-020_2026-11-09_a.log |
| OB-03 | Odd pagination values are accepted with 200: per_page=0 → empty list; per_page=-1 or abc → all tasks; page=-1 or abc → first page. | TC-API-025 (Pass; no 5xx is the hard check) | L16; G4 (defaults not documented) | EV_TC-API-025_2026-11-09_a.log |
| OB-04 | Page numbering starts at 0 (page=0 is the first page). | TC-API-024 (Pass) | G4 | EV_TC-API-024_2026-11-09_a.log |
| OB-05 | A refused web form (register, create, edit) is answered 200 with the form shown again and an inline error message, not 400 and not a redirect. | TC-WEB-004 (Pass) and the other form TCs | L34; G5 (status not judged) | EV_TC-WEB-004_2026-11-09_a.log |
| OB-06 | Redirect targets: logged-out requests to protected pages → 302 /login; logged-out actions (create, edit, toggle, delete) → 302 /login with no task data; successful register, login, logout, create, edit, toggle and delete redirect, and every chain ends on a 200 page that shows the result. | TC-WEB-012, TC-WEB-016, TC-WEB-017 (Pass) | G2 | EV_TC-WEB-012/016/017_2026-11-09_a.log |
| OB-07 | Session cookie `session`: HttpOnly, Path=/; no Secure, no SameSite, no Expires/Max-Age (browser-session cookie, size 86). Logout expires it (removed in the browser). | TC-WEB-012, TC-API-003 (Pass); TC-WEB-013 (Pass, manual) | G12; Stage 7 | EV_TC-WEB-012_2026-11-09_a.log; EV_TC-WEB-013_2026-11-09_a.png, _b.png |
| OB-08 | Two clients of the same user: after client A logs out, client B's session still works (/ and /api/tasks 200). | TC-WEB-015 (Pass; no 5xx is the hard check) | G11; Stage 7 | EV_TC-WEB-015_2026-11-09_a.log |
| OB-09 | A numeric description (123) is accepted by API create (201) and stored as the text "123". | TC-API-033 (Fail on other values, DEF-021) | – (allowed by the TC's Expected Result) | EV_TC-API-033_2026-11-09_a.log |
| OB-10 | After logout, browser Back shows the cached task list with task titles; any click or reload goes to /login. HTML responses have no Cache-Control header. | TC-WEB-014 (Pass, manual) | L26; NFR-01; Stage 7 | EV_TC-WEB-014_2026-11-09_a.png (cookie value blacked out) to _d.png |
| OB-11 | Every response carries `Server: Werkzeug/3.1.9 Python/3.12.15`. | All logs; TC-WEB-014 (manual) | Stage 7 | any EV_TC-*.log |
| OB-12 | The browser enforces only `required` on the register and task forms (and the date picker on Due Date); length and character rules are checked by the server only. | TC-WEB-002 (Fail, DEF-001), TC-WEB-003 (Pass) | STQA07 s.10 (client-side validation optional) | EV_TC-WEB-002/003_2026-11-09_*.png |

## Observation checks OC-001..006 (A-7)

Full rows (what is recorded, source, how) are in the OC table of [03_Manual_Runbook.md](03_Manual_Runbook.md#observation-checks-a-7). Results:

| OC | Result (2026-11-09) | Evidence |
|---|---|---|
| OC-001 | Registration logs the user in automatically: the registering client gets 200 on GET /api/tasks straight after POST /api/register. | EV_OC-001_2026-11-09_a.log |
| OC-002 | Create and GET responses carry id, title, description, category_id, category, due_date, done, urgency, completed_at, created_at. No user_id. category and urgency are extra to the README data model (README.md:43). | EV_OC-002_2026-11-09_a.log |
| OC-003 | completed_at is set when a task is marked done and cleared to null when it is reopened. | EV_OC-003_2026-11-09_a.log |
| OC-004 | Logged in as a manual test user, opened GET /api/tasks?q=Mum%27s in Chrome 156. Response: Werkzeug interactive debugger page (HTML, not JSON) titled "sqlite3.OperationalError: near "s": syntax error". Page shows the full traceback: absolute file paths of the app copy and the QA venv (site-packages/flask/app.py), function names (wrapper, api_list_tasks), line numbers and source lines including the database call (app source lines redacted in the evidence). Debugger console not opened; no SECRET_KEY or PIN visible in the capture. Confirms TC-WEB-023 / TC-API-045 finding (DEF-018 debug page, DEF-022 apostrophe search). Security impact (information disclosure, SQL error on a quote character) rated in Stage 7. | EV_OC-004_2026-11-09_a.png |
| OC-005 | API errors name only the field ({"error": "invalid username"} / {"error": "invalid password"}, 400); the web form states the rule. | EV_OC-005_2026-11-09_a.log |
| OC-006 | Copy console from the automated run (server_2026-11-09_run-a.log) filtered (app source lines removed, debugger PIN redacted) into the evidence log. Log contains 88 Traceback entries (counted with: `grep -c '^Traceback' 04_Web_API/evidence/EV_OC-006_2026-11-09.log`, run from the repo root; the 500 responses of run a). Refused inputs (validation failures) appear only as standard access-log lines with status 400; the app writes no message stating what was refused or why. Recorded only (L38); logging/monitoring assessment in Stage 7. | EV_OC-006_2026-11-09.log |
