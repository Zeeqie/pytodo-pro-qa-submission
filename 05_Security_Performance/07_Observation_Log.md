# Observation Log – Security and Performance Testing (Stage 7)

Behaviour recorded but **not judged** Pass/Fail (assumption A-7: no sourced pass/fail rule). Observation checks are not test cases and are not counted in the metrics. Automated OCs run with the security suite and always end as *skipped* ("OBSERVATION recorded"); manual OCs are in [06_Manual_Runbook.md](06_Manual_Runbook.md).

Run: security suite run _a and the manual session, both 2026-11-09, on a fresh hash-checked disposable copy (fresh DB), guard passed.

## Automated observation checks (run _a)

| OC | Records | Result (2026-11-09) | Evidence |
|---|---|---|---|
| OC-010 | Server/version headers | Every response carries `Server: Werkzeug/3.1.9 Python/3.12.15`; no `X-Powered-By`. On HTML (`/login`) and API (`/api/tasks`). | EV_OC-010_2026-11-09_a.log |
| OC-011 | Session cookie attributes / transport | `session` cookie on web (302) and API (200) login is **HttpOnly, Path=/; no Secure, no SameSite, no Expires/Max-Age**. App served over plain HTTP, so HTTPS mitigation (s.8 'Encryption (HTTPS)') cannot be exercised. | EV_OC-011_2026-11-09_a.log |
| OC-012 | Cache headers on HTML pages | **No `Cache-Control`, `Pragma` or `Expires`** on any page: `/`, `/tasks/new`, `/tasks/<id>/edit`, `/dashboard`, `/login`, `/register` (all 200). Supports threat row I6 / lead L26. | EV_OC-012_2026-11-09_a.log |
| OC-013 | Login error for unknown user vs wrong password | API returns the same generic `{"error": "invalid credentials"}` (401) for a wrong password and for an unknown username; the web form shows the same generic message. **No account enumeration via the error text.** | EV_OC-013_2026-11-09_a.log |
| OC-014 | Response size/time of per_page=-1 | Default page returned 10 tasks (2,683 bytes, ~1 ms); `per_page=-1` returned all 200 tasks (53,497 bytes, ~3 ms). No limit (lead L16, OB-03). | EV_OC-014_2026-11-09_a.log |

## Manual-session observation results (2026-11-09)

| OC | Observation | Evidence |
|---|---|---|
| OC-007 | No lockout or delay: 10 consecutive wrong-password logins within ~2 s, then the correct password logged in immediately (server log + TC-SEC-001). STQA08 s.8 mitigations 'Rate limiting' / 'Secure authentication protocols' absent → recommendation. | EV_OC-017_2026-11-09.log; EV_TC-SEC-001_2026-11-09_a.log |
| OC-008 | Multi-client logout: same account logged in on Chrome (A) and Chrome Incognito (B). After A logged out (A shows /login), B's GET /api/tasks still returned 200 ([]). Logout ends only the client that clicked it. | EV_OC-008_2026-11-09_a.png; EV_OC-008_2026-11-09_b.png |
| OC-009 | Session lifetime: cookie "session" Expires/Max-Age = "Session" (ends only when browser closes); user m706_u still logged in and active after 15 min idle. No idle timeout. | EV_OC-009_2026-11-09_a.png |
| OC-015 | Debugger PIN printed to the server console at every start (shown redacted in log); interactive debugger reachable on every 500 page (OC-004, DEF-018). Console never opened. | EV_OC-017_2026-11-09.log; EV_OC-004_2026-11-09_a.png |
| OC-016 | Not executed – out of time; optional per D5. | – |
| OC-017 | Refused logins and bad input appear only as access-log lines with status (400/401/500); no message stating what was refused or why; bad input often produces 500 + traceback instead. STQA08 s.8 'Logging and auditing' absent → recommendation. | EV_OC-017_2026-11-09.log |
| OC-018 | Task changes/deletes logged only as anonymous request lines (e.g. DELETE /api/tasks/<id> 200); no user ID or name, so changes cannot be attributed to a user. | EV_OC-017_2026-11-09.log |
