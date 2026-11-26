# Leads from Stage 6 for Stage 7 (Security & Performance)

Input for the Stage 7 STRIDE table and security tests. Each lead is a starting point, **not a finding**: Stage 7 decides the test, the oracle and the rating. Lead IDs (L#) are from the recon register in [../07_Test_Management/recon/recon_report.md](../07_Test_Management/recon/recon_report.md); defect IDs are in the Defects sheet of `07_Test_Management/PyTodo_QA_Master.xlsx`; observations (OB-##, OC-###) are in [../04_Web_API/05_Observation_Log.md](../04_Web_API/05_Observation_Log.md).

Rules carried over from Stage 6: requests go only to a disposable, hash-checked copy of the app with a fresh database; the app is started exactly as README.md documents; the interactive debugger console is never used; debug-page screenshots are redacted (SECRET_KEY, debugger PIN, and app source lines/paths); raw HTML stays outside the repo.

| # | Lead | What Stage 6 saw | Stage 6 status | Source / evidence |
|---|---|---|---|---|
| S7-01 | **L4** – GET /api/categories answers without login, although the README says the API is session-authenticated except register/login | Not tested over HTTP in Stage 6 (contract test TC-API-001 covers the 6 task/dashboard endpoints only) | Open | README.md:29; recon L4 |
| S7-02 | **L36** – access to another user's task (IDOR): web edit/toggle/delete and API GET/PUT/DELETE with another user's task id | Not tested in Stage 6 (decision Q6: Stage 7 only). The app never returns 403 | Open | REQ-08; recon L36 (and L6, API DELETE) |
| S7-03 | **L39** – session replay: a session cookie copied before logout may still be accepted after logout (client-side signed cookie, no server-side session store) | Not tested (TC-WEB-014 excluded it on purpose) | Open | REQ-06; recon L39 |
| S7-04 | Cookie flags: `session` cookie has HttpOnly, Path=/, but **no Secure, no SameSite, no expiry** | Recorded (OB-07) | Recorded, not rated | TC-WEB-012, TC-WEB-013, TC-API-003 |
| S7-05 | No session timeout: the cookie lives for the browser session; no idle or absolute timeout seen (G12) | Recorded (OB-07); long-idle behaviour not tested | Recorded, not rated | TC-WEB-013; 01_Scope_and_Approach.md G12 |
| S7-06 | Multi-client logout: logging out on client A leaves client B's session working (G11) | Recorded (OB-08) | Recorded, not rated | TC-WEB-015 |
| S7-07 | **L26** – after logout, browser Back shows the cached task list with task titles; HTML pages send **no Cache-Control** header | Recorded (OB-10); TC-WEB-014 passed its hard check (every action and reload after logout requires login) | Recorded, security impact open | TC-WEB-014; NFR-01 |
| S7-08 | Server header discloses versions: `Server: Werkzeug/3.1.9 Python/3.12.15` | Recorded (OB-11) | Recorded, not rated | every EV_TC-*.log |
| S7-09 | **L13 / DEF-018** – 500 responses show the Werkzeug debugger page (traceback, absolute paths, source lines); the page offers the **interactive console** (PIN-protected; PIN printed in the server console) | Defect DEF-018 (Major/High, functional rating); console not touched | Re-rate security impact in Stage 7 (information disclosure; console exposure if the dev server is reachable) | TC-WEB-023; OC-004 |
| S7-10 | **L5 / DEF-022** – the API search turns an apostrophe into an SQL syntax error (`near "s": syntax error`): the search text becomes part of the SQL statement | Defect DEF-022 (functional: normal text breaks search) | Injection analysis open (starting point for SQL injection tests in Stage 7) | TC-API-045; OC-004 |
| S7-11 | **L38 / OC-006** – refused input is not logged: 400 responses appear only in the access log; no validation-failure log lines | Recorded (OC-006) | Recorded; repudiation/monitoring angle open | EV_OC-006_2026-11-09.log; STQA07 s.10 'Log validation failures' |

Related functional defects with a possible security angle (already logged, rating stays functional unless Stage 7 changes it): DEF-017 (one bad due date locks a user out of their own data = availability of one account), DEF-021 (type errors → 500 + debugger page), DEF-005 (HTML in a task title is rendered, Stage 3).
