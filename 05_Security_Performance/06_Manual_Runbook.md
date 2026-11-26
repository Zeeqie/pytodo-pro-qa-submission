# Manual Runbook – Security (Stage 7)

Manual test cases TC-SEC-006, 014 and observation checks OC-007, 008, 009, 015, 016, 017, 018, plus browser confirmations of automated items. Status: design; not executed.

## Rules for every session (same as the Stage 6 runbook)

1. Only the disposable copy in `tools_out/stage7_app`, started as README.md documents (`python app.py` in the copy folder, console tee'd to `tools_out/stage7/server_<date>_manual.log`). Never the live app.
2. Chrome 156 desktop, 100 % zoom, DevTools open where a step says so; **address bar visible in every screenshot**.
3. Own test users only (`m7NN_*`, password Passw0rd123).
4. **Never** click, type into or open the Werkzeug debugger console; if a debug page appears, screenshot it with source lines/paths blacked out and close the tab.
5. **No secrets in screenshots:** black out session cookie values (Application → Cookies, Network → Cookie / Set-Cookie headers), the SECRET_KEY value and the debugger PIN before saving.
6. Evidence: `05_Security_Performance/evidence/EV_<TC-SEC-### or OC-0##>_<date>_a.png` (`_b`, `_c` …). Record Actual Result, Pass/Fail (TCs only), evidence names and date.
7. Payload-dependent steps (P6) run only after the SQA lead has supplied and approved the payloads (03_Change_Log.md).

## M1 – Headers on all HTML pages (DevTools confirmation of OC-011, OC-012)

Log in as m701_u; create one task. For /login, /register, /, /tasks/new, /tasks/<id>/edit, /dashboard: DevTools → Network → Doc → Headers. Screenshot response headers (Cache-Control, Pragma, Expires, Server) and, after login, the Set-Cookie attributes (value blacked out). Record per page. Evidence: EV_OC-012_<date>_a.png …; cookie attributes EV_OC-011_<date>_a.png.

## M2 – Session replay and multi-client logout

**TC-SEC-002 browser confirmation (supporting evidence, the TC itself is automated):** log in as m702_u; Application → Cookies: note that a session cookie exists (do not record the value); Log out; record that the cookie list is empty and that / redirects to /login. Re-sending a saved value is done only by the automated test.

**OC-008 – multi-client logout (S5, G11):** log in as m703_u in a normal window (client A) and in an Incognito window (client B). Log out in A. Reload / in B and open /api/tasks in B. Records: whether B still works. Screenshots of both windows.

## M3 – Cross-site request test (TC-SEC-006, P6)

**TC-SEC-006 (STRIDE-T, manual) – A form posted from another local origin cannot change the logged-in user's data.**
Preconditions: P6 test page supplied and approved by the SQA lead (04_Security_Test_Data.md); served from another port on 127.0.0.1 by the tester; m704_u logged in to the copy in the same browser, with one task "m704 keep".
Steps: 1. Note the task list. 2. Open the approved P6 page from the other port and let it submit as approved. 3. Return to the app tab and reload the list. 4. Screenshot the list and DevTools Network for the cross-site request (cookie value blacked out).
Expected: the user's tasks are unchanged (no task created, edited, toggled or deleted by the cross-site request) (NFR-01 'unauthorised access … session tampering'; STQA08 s.8 Tampering 'Unauthorized modification of data'). Recorded: whether the browser sent the session cookie with the cross-site request.

## M4 – Log review (OC-017, OC-018) and OC-007

Use the console log of the automated security run (`tools_out/stage7/server_<date>.log`). Create a redacted extract the same way as Stage 6 OC-006 (traceback frames removed, PIN redacted) into `evidence/EV_OC-017_<date>.log`.

**OC-017 (STRIDE-R, observation) – Whether refused logins and refused input are logged.** No documented logging requirement (A-7, like Stage 6 OC-006); records only.
Steps: find the lines for TC-SEC-001 (10 refused logins) and for refused inputs of TC-SEC-016. Records: whether each refused login (TC-SEC-001) and each refused input (TC-SEC-016) appears in a log record stating what was refused (reference: STQA08 s.8 Repudiation mitigation 'Logging and auditing'; STQA08 s.12 'Monitor security logs'). No pass/fail.

**OC-018 (STRIDE-R, observation) – Whether task changes and deletes are attributable to a user.** Records only (A-7).
Steps: log in as m705_u; create, edit, toggle and delete one task; find the matching log lines. Records: whether each change can be traced to the user who made it (reference: STQA08 s.8 Repudiation 'Denying actions performed', mitigations 'Transaction records', 'Logging and auditing'). No pass/fail.

**OC-007 (S1) – lockout or delay after 10 wrong passwords:** from `EV_TC-SEC-001_<date>_a.log`, record the status and time of each attempt and the status of the correct-password login afterwards. No source sets a threshold.

## M5 – Static review (TC-SEC-014) and console exposure (OC-015)

**TC-SEC-014 (STRIDE-I/S/E, static) – No secret is hard-coded and debug mode is not enabled in the start configuration.**
Steps: open the copy's source read-only; find where the session secret and the debug setting are defined; record **file and line only, never the value**. Expected: the secret is not stored in the source and debug mode is not enabled (STQA08 s.5 SAST 'hardcoded secrets'; STQA08 s.11 'Configuration errors – … debug mode enabled'; OWASP 'Security misconfiguration', STQA08 s.6). Covers threat rows S3, I9, E4 (no session forging, D3).

**OC-015 (E3) – debugger console exposure:** from the run's console log and any debug page screenshot, record whether a debugger PIN is printed in the server console (record "PIN printed: yes/no", never the PIN) and whether debug pages offer the console. Never open it.

## M6 – Session lifetime (OC-009)

Log in as m706_u; Application → Cookies: record Expires/Max-Age of `session` (value blacked out). Leave the tab idle 15 min (the only idle period in scope), reload /, record whether still logged in. Records only (G12).

## M7 – ZAP passive (OC-016, optional, last)

Only if the SQA lead confirms (D5). ZAP 2.17.0 desktop, **Safe mode**, active scan **off**, context/scope = http://127.0.0.1:5000 only. Proxy Chrome through ZAP, log in as m707_u and click through every page once (no spider beyond the scope, no fuzzer, no active scan, no attack mode). Export the passive alerts report (HTML) to `evidence/EV_OC-016_<date>_a.html` after removing any cookie values. Records: passive alerts and their risk level.

## M8 – Back/cache re-check (only if OC-012 or M1 shows a change from Stage 6)

Repeat Stage 6 TC-WEB-014 steps on the copy (log in, open list, log out, press Back); screenshot. Supports threat row I6.
