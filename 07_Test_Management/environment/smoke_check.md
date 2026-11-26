# Smoke Check - PyTodo Pro (Stage 1)

| | |
|---|---|
| Run date/time | 2026-11-04 16:05:56 +08 (server started 16:05:47, stopped 16:06:20) |
| App version | folder fingerprint `c90370946c94...a3ab` (see `../app_baseline/source_fingerprint.md`) |
| Server | `python app.py` (Flask dev server, debug on) at http://127.0.0.1:5000 |
| Client | `curl` on the same machine, HTTP GET only, redirects **not** followed, 5 s timeout |
| Session | Not logged in (anonymous). Logging in needs a POST form submission, which is out of scope for Stage 1. |
| Scope | GET routes from the route inventory that change no data and need no URL parameters. Response time = curl `time_total`. |

| # | URL | Status | Title / first heading (or body) | Redirect to | Time (ms) |
|---|---|---|---|---|---|
| 1 | http://127.0.0.1:5000/ | 302 | "Redirecting..." | /login | 1.3 |
| 2 | http://127.0.0.1:5000/login | 200 | title "Log in — PyTodo Pro", h1 "Log in" | - | 1.0 |
| 3 | http://127.0.0.1:5000/register | 200 | title "Register — PyTodo Pro", h1 "Create an account" | - | 2.2 |
| 4 | http://127.0.0.1:5000/tasks/new | 302 | "Redirecting..." | /login | 0.9 |
| 5 | http://127.0.0.1:5000/dashboard | 302 | "Redirecting..." | /login | 0.9 |
| 6 | http://127.0.0.1:5000/logout | 302 | "Redirecting..." | /login | 1.0 |
| 7 | http://127.0.0.1:5000/api/categories | 200 | JSON `[{"id": 2, "name": "Personal"}, {"id": 3, "name": "Study"}, {"id": 4, "name": "Urgent"}, {"id": 1, "name": "Work"}]` | - | 1.2 |
| 8 | http://127.0.0.1:5000/api/tasks | 401 | JSON `{"error": "authentication required"}` | - | 0.9 |
| 9 | http://127.0.0.1:5000/api/dashboard | 401 | JSON `{"error": "authentication required"}` | - | 1.0 |
| 10 | http://127.0.0.1:5000/static/style.css | 200 | text/css (starts `* { box-sizing: border-box; }`) | - | 2.9 |

Readiness probe before the run: `GET /login` -> 200 at 16:05:47.

Result: the server started and answered every request. Pages that need login redirected to `/login` (web) or returned 401 (API) when not logged in. No 5xx errors.

Not covered by this smoke check: anything requiring login or a POST/PUT/DELETE request, and routes with URL parameters (`/tasks/<id>/edit`, `/api/tasks/<id>`).
