# Stage 6A – Web and API Reconnaissance (read-only)

| | |
|---|---|
| Date | 2026-11-08 |
| Stage | 6 = brief "Project Week 4 – Web and API Testing" (folder `04_Web_API/`) |
| Branch | `stage-06-web-api` (from `main` at 8f0cfe6) |
| Prepared by | QA team |
| Method | Reading source code, the brief, lecturer slides STQA07 and earlier QA artefacts. **No request was sent to the app, no test was executed, no app file was changed.** |
| Status | Recon, revised after the team's decisions and STQA07 (Section 11). Not a test design: no test case IDs are assigned here. |

All `file:line` references to the app are relative to `pytodo-pro/` (the read-only app folder, sibling of this repo). References to the framework are relative to `pytodo-pro-qa/.venv/lib/python3.12/site-packages/` (Flask 3.0.3, Werkzeug 3.1.9, as installed for the app). STQA07 is cited by slide number (`STQA07 s.N`).

---

## 0. Sources, oracle order and assumption A-4

| Rank | Source | Use in Stage 6 |
|---|---|---|
| 1 | Brief, Project Week 4 (`07_Test_Management/reference/Group_Project_Brief.pdf`) – confirmed by the team as the Week 4 section | Activities: "Test major web workflows and client-server validation. Identify important REST API endpoints. Test valid requests and expected responses. Test invalid inputs, missing data, incorrect data types and edge conditions. Validate relevant HTTP status codes and response content. Compare UI and server-side/API behaviour where relevant." Deliverables: "Web test scenarios. API test suite. Request/test data. Expected versus actual status/response. Execution evidence and defects." |
| 2 | Lecturer slides **STQA07 "Web, API, and Mobile Testing"** (`00_References/slides/`, gitignored – copyright, never committed) | Structure (three layers), API test types, status-code table, validation best practices, web-specific test areas, tool tables. Authoritative over general practice. |
| 3 | Our earlier oracle | REQ-01..21, NFR-01..04 (workbook, Requirements sheet), risks R-01..R-14, recon leads L1..L27 (`07_Test_Management/recon/recon_report.md`), Stage 1 route inventory (`routes_inventory.csv`), DEF-001..016. |
| 4 | RFC 9110 (HTTP Semantics) | Only where 1–3 are silent. |

Later slides (STQA08 security/performance, STQA0910 automation/test planning/test management, STQA1112 metrics/standards) are for Stages 7-10 and were not used here.

**Assumption A-4 (Stage 6 oracle)** – decided by the team on 2026-11-08:
1. **Oracle order for expected status and response:** the app's documentation (README.md:22-38, app.py docstrings and messages) → STQA07 (status-code table 200/201/400/401/403/404/500, s.13; best practices "Never trust client input", "Maintain consistent validation rules", "Return meaningful but safe error messages", s.10) → RFC 9110.
2. **Classification rule:**
   - A **5xx response caused by client input** is a **defect (DEF)**: STQA07 s.13 lists 500 as "Internal Server Error", and "Never trust client input" (s.10) means bad input must be refused, not crash the server.
   - An **unusual but valid status** (e.g. 200 on deleting a task that does not exist – DELETE is idempotent in RFC 9110) is an **observation or IMP**, unless a cited source says otherwise.
   - Input accepted against a documented rule (README, spec docstring, app message) is a DEF as in earlier stages.

---

## 1. Plain-language glossary

| Term | One-sentence meaning |
|---|---|
| HTTP | The language a browser (or test tool) and a web server use to talk: the client sends a *request*, the server sends back a *response*. |
| Route (URL pattern) | A web address pattern the app answers, e.g. `/tasks/<id>/edit`, where `<id>` is filled in with a number. |
| HTTP method | The verb of a request: GET = read, POST = send/create, PUT = update, DELETE = remove. |
| View function | The Python function in `app.py` that runs when a route is requested. |
| Status code | A three-digit number in every response that says how it went; STQA07 s.13 lists 200 OK, 201 Created, 400 Bad Request, 401 Unauthorized (not logged in), 403 Forbidden (logged in but not allowed), 404 Not Found, 500 Internal Server Error (the server crashed). This app also uses 302 (redirect) and the framework produces 405 (method not allowed). |
| Redirect (302) | A response that says "go to this other address instead"; the new address is in the `Location` header. |
| Header | A labelled line of extra information sent with a request or response, e.g. `Content-Type: application/json`, `Location: /login`, `Set-Cookie: …`. |
| Form data | The fields of an HTML form, sent in the request body as `name=value&name=value`. |
| Query parameter | A value added to the address after `?`, e.g. `/?status=done&q=milk`. |
| URL parameter | A value that is part of the path itself, e.g. the `5` in `/tasks/5/edit`. |
| JSON | A text format for structured data, e.g. `{"title": "Buy milk", "done": false}`; APIs send and receive it instead of HTML pages. |
| API (REST API) | "A set of rules that allows different software systems to communicate with each other" (STQA07 s.11); here: addresses under `/api` that take and return JSON. |
| Endpoint | One API route plus method, e.g. `POST /api/tasks`. |
| Contract testing | Checking that the API behaves exactly as its published description says (STQA07 s.12); this app has no OpenAPI/Swagger file, so the README API section is the contract. |
| End-to-end (E2E) test | One test that follows a complete real-world workflow through several requests (STQA07 s.12), e.g. register → create → complete → dashboard → delete. |
| Template | An HTML file with placeholders (`templates/*.html`) that the server fills in to make the page. |
| Session cookie | A small signed piece of data the server stores in your browser after login; the browser sends it back with every request so the server knows who you are. |
| Cookie flags | Options on a cookie that limit it: HttpOnly (page scripts cannot read it), Secure (only sent over https), SameSite (not sent with requests started by other sites). |
| CSRF (Cross-Site Request Forgery) | An attack where another website makes your browser send a request to this app using your login cookie; apps defend with a secret token in every form. |
| Flash message | A one-time message a Flask app can show on the next page (e.g. "Task saved"); this app does not use them. |
| Client-side validation | Checks done by the browser before sending (e.g. `required`); "can be bypassed" (STQA07 s.8). |
| Server-side validation | Checks done by the app's Python code after receiving the request; "authoritative, secure, and mandatory" (STQA07 s.9). |
| Database constraint | A rule the database itself enforces (e.g. `NOT NULL`, `UNIQUE`); STQA07 s.7 names it as the third place validation can occur. |
| Traceback / debug page | The detailed crash report Flask shows in debug mode, including source code lines; STQA07 s.16 asks that errors expose "no sensitive data". |
| Idempotent | Sending the same request twice has the same effect as sending it once (RFC 9110); DELETE is defined that way. |
| HTTP client | A program (curl, Python `requests`, Postman) that sends requests directly, without a browser. |

---

## 2. Stage 6 structure (STQA07 layers) and mobile scope

STQA07 s.4 and s.21 split the topic into four techniques. Stage 6 is organised around the first three:

| STQA07 layer | Main question (STQA07 s.21) | Stage 6 content | Section |
|---|---|---|---|
| **Client-server validation** (s.7-10) | "Is input securely validated?" | Compare browser, server and database rules for every input; send what the browser would block | 4 |
| **API testing** (s.11-13) | "Do endpoints work correctly?" | Functional, contract and end-to-end tests of the 9 `/api` endpoints | 5 |
| **Web application testing** (s.14-17) | "Does the web system function & perform correctly?" | Web-specific areas of s.16: session & cookie, form validation (= layer 1), navigation/redirect, error handling; HTTP-level web workflows | 6 |
| Mobile application testing (s.18-20) | "Does the app work across devices & networks?" | **Out of scope** – see below | – |

**Why mobile app testing is out of scope.** STQA07 s.18 names three mobile app types: native ("built specifically for Android or iOS … installed via app stores"), web ("run in mobile browsers, no installation required") and hybrid ("React Native or Flutter"). PyTodo Pro is a server-rendered web app with no native or hybrid client (app.py serves only HTML templates and JSON; the package has no mobile project files – recon_report.md:42-60). Its only mobile form is the **mobile web** case, already tested in Stage 5: TC-CMP-005/006 at 375 and 768 px in Chrome and Safari responsive modes, which found DEF-016 (no viewport meta tag, recon lead L17). Real devices were not tested (Stage 5 limitation, 07_Results_and_Defect_Reports.md). The mobile tools of s.20 (Appium, Espresso, XCUITest) need a native app and do not apply.

**API test types in Stage 6** (STQA07 s.12): **functional**, **contract** (README API section as the contract), **end-to-end workflows**. **Security** and **performance** testing go to Stage 7 (brief Week 5, STQA08). **Integration testing** in the s.12 sense ("different APIs and components … databases or third-party services") is limited here: there are no third-party services, and the API ↔ SQLite path is exercised by every functional and E2E test.

---

## 3. Route inventory (static, from code)

**Count:** 22 route/method combinations on 15 URL patterns, handled by 18 view functions (9 web, 9 API), plus Flask's built-in `/static/<path>`. Matches the Stage 1 inventory (recon_report.md:90, routes_inventory.csv).

**Common facts used in the tables**
- Web login check `login_required_web`: no `user_id` in the session → **302 → /login** (app.py:116-122).
- API login check `login_required_api`: no `user_id` → **401** `{"error": "authentication required"}` (app.py:125-131).
- The app uses **no flash messages** (`flash` is not imported, app.py:22). Web form errors are passed as a template variable `error` and shown in a paragraph (register.html:6, login.html:6). Such a page gets the default status **200** (`default_status = 200`, werkzeug/sansio/response.py:93).
- JSON bodies are read with `request.get_json(silent=True) or {}` (app.py:317, 335, 404, 433): a missing body, a wrong `Content-Type` or broken JSON becomes `None` (werkzeug/wrappers/request.py:614-618, 621-626), then `{}`.
- There is no `@app.errorhandler` and no `abort()` in app.py (grep: none), so router errors (404, 405) and crashes (500) return Werkzeug's default **HTML** pages, also under `/api/...`. The app never returns **403** (grep: none).
- A task object in JSON has `id, title, description, category_id, category, due_date, done, urgency, completed_at, created_at` (app.py:85-97).

### 3.1 Web (HTML) routes

| # | Route | Method | View function | Login required? | Inputs | Server-side validation | Success response | Error responses |
|---|---|---|---|---|---|---|---|---|
| W1 | `/register` | GET | `register_page` app.py:138-139 | No | – | – | 200, register.html (app.py:160) | – |
| W2 | `/register` | POST | `register_page` app.py:138-139 | No | Form: `username` (stripped, app.py:142), `password` (app.py:143) | Username 3-20 chars, letters/digits/underscore (app.py:144 → helpers.py:52-58). Password `len > 8` (app.py:146 → helpers.py:49; spec ≥ 8, DEF-001). **No duplicate check** (comment app.py:150; DEF-002) | User inserted, session set, **302 → /** (app.py:152-159) | 200, register.html with "Username must be 3-20 characters (letters, numbers, underscore)." (app.py:145) or "Password must be at least 8 characters." (app.py:147); shown at register.html:6 |
| W3 | `/login` | GET | `login_page` app.py:163-164 | No | – | – | 200, login.html (app.py:176) | – |
| W4 | `/login` | POST | `login_page` app.py:163-164 | No | Form: `username` (stripped, app.py:167), `password` (app.py:168) | None on format; first user with that name (app.py:170), password hash check (app.py:171) | Session set, **302 → /** (app.py:172-174) | 200, login.html with "Invalid username or password." (app.py:175; login.html:6) |
| W5 | `/logout` | GET | `logout` app.py:179-180 | No (works logged out too) | – | – | `session.clear()`, **302 → /login** (app.py:181-182) | – |
| W6 | `/` | GET | `index` app.py:189-191 | Yes, app.py:190 → 302 /login | Query: `category` (name), `status`, `q` (app.py:193-195) | Unknown category ignored (app.py:200-201); status other than `done`/`open` ignored (app.py:205-208); `q` bound parameter in `LIKE` (app.py:210-212). No pagination (app.py:214-215) | 200, index.html (app.py:219-222) | None coded. A stored badly formatted `due_date` makes `compute_urgency` raise (app.py:216 → 94 → helpers.py:31) → 500 (L11) |
| W7 | `/tasks/new` | GET | `new_task` app.py:225-227 | Yes, app.py:226 | – | – | 200, task_form.html (app.py:242) | – |
| W8 | `/tasks/new` | POST | `new_task` app.py:225-227 | Yes, app.py:226 | Form: `title` (stripped), `description` (stripped), `category_id`, `due_date` (app.py:231-234) | **None.** Empty/space title saved (DEF-003); category_id and due_date stored as sent (app.py:233-234; L11, L12) | Task inserted, **302 → /** (app.py:235-241) | None coded |
| W9 | `/tasks/<int:task_id>/edit` | GET | `edit_task` app.py:245-247 | Yes, app.py:246 | URL: `task_id` | Task must belong to the session user (app.py:250-252) | 200, task_form.html pre-filled (app.py:266) | Not found or not owned: **302 → /**, no message (app.py:253-254) |
| W10 | `/tasks/<int:task_id>/edit` | POST | `edit_task` app.py:245-247 | Yes, app.py:246 | URL `task_id`; form as W8 (app.py:256-259) | Ownership as W9; values **not validated** (DEF-003, L11, L12) | Task updated, **302 → /** (app.py:260-265) | Not found or not owned: 302 → / (app.py:253-254) |
| W11 | `/tasks/<int:task_id>/toggle` | POST | `toggle_task` app.py:269-271 | Yes, app.py:270 | URL `task_id` | Ownership (app.py:273-275) | done flipped, `completed_at` set/cleared (app.py:276-280); **302 → /** (app.py:281) | Not found or not owned: nothing changes, same 302 → / (app.py:276, 281) |
| W12 | `/tasks/<int:task_id>/delete` | POST | `delete_task_web` app.py:284-286 | Yes, app.py:285 | URL `task_id` | Delete scoped to session user (app.py:288) | **302 → /** (app.py:290) | Not found or not owned: nothing deleted, same 302 → / |
| W13 | `/dashboard` | GET | `dashboard` app.py:293-295 | Yes, app.py:294 | – | – | 200, dashboard.html with 5 counters (app.py:296-308) | Bad stored `due_date` → 500 (app.py:301-302 → helpers.py:31) |

### 3.2 JSON API routes

| # | Route | Method | View function | Login required? | Inputs | Server-side validation | Success response | Error responses |
|---|---|---|---|---|---|---|---|---|
| A1 | `/api/register` | POST | `api_register` app.py:315-316 | No | JSON: `username`, `password` (app.py:317-319) | Same helpers as W2 (app.py:320, 322). No duplicate check (app.py:326) | **201** `{"id", "username"}`, session set (app.py:328-330) | 400 `{"error": "invalid username"}` (app.py:321); 400 `{"error": "invalid password"}` (app.py:323). Non-string username → `.strip()` fails → 500 (app.py:318; L14) |
| A2 | `/api/login` | POST | `api_login` app.py:333-334 | No | JSON: `username`, `password` (app.py:335-337) | As W4 | 200 `{"id", "username"}`, session set (app.py:340-343) | 401 `{"error": "invalid credentials"}` (app.py:344) |
| A3 | `/api/categories` | GET | `api_categories` app.py:347-348 | **No** (no decorator; README.md:29 says only register/login are open – L4, Stage 7) | – | – | 200 `[{"id", "name"}, …]` sorted by name (app.py:349-351) | – |
| A4 | `/api/tasks` | GET | `api_list_tasks` app.py:354-356 | Yes, app.py:355 → 401 | Query: `page` (int, default 0), `per_page` (int, default 10), `category`, `status`, `q` (app.py:358-362) | Non-integer page/per_page silently fall back to the default (werkzeug/datastructures/structures.py:113-116). **No range check** (L16). `q` pasted into the SQL text (app.py:379; L5) | 200, list of task objects, newest first, `LIMIT per_page OFFSET page*per_page` (app.py:381-386) | 401. A quote character in `q` (e.g. `Mum's`) will likely break the SQL → 500 (app.py:379) |
| A5 | `/api/tasks/<int:task_id>` | GET | `api_get_task` app.py:389-391 | Yes, app.py:390 | URL `task_id` | Ownership (app.py:393-395) | 200, task object (app.py:398) | 404 `{"error": "not found"}` (app.py:396-397); 401 |
| A6 | `/api/tasks` | POST | `api_create_task` app.py:401-403 | Yes, app.py:402 | JSON: `title`, `description`, `category_id`, `due_date` (app.py:404-410) | Only: title non-empty after strip (app.py:405-407) | **201**, created task object (app.py:418-420) | 400 `{"error": "title is required"}` (app.py:407); 401. Non-string title → 500 (app.py:405). Bad `due_date`: row committed (app.py:418), then `compute_urgency` raises (app.py:420 → 94 → helpers.py:31) → 500 although the task exists |
| A7 | `/api/tasks/<int:task_id>` | PUT | `api_update_task` app.py:423-425 | Yes, app.py:424 | URL `task_id`; JSON, all optional: `title`, `description`, `category_id`, `due_date`, `done` (app.py:433-438) | Ownership (app.py:426-431). **No field validation**: title not stripped or checked (L10); `done` = `bool()` of any value, `"false"` counts as done (app.py:438-447; L15) | 200, updated task object (app.py:450-451); `completed_at` set when done becomes true, cleared when false (app.py:439-443) | 404 `{"error": "not found"}` (app.py:430-431); 401. `"title": null` → NULL into a `NOT NULL` column (app.py:70) → likely 500 |
| A8 | `/api/tasks/<int:task_id>` | DELETE | `api_delete_task` app.py:454-456 | Yes, app.py:455 | URL `task_id` | **None**: deletes by id only, not by owner (comment app.py:458; app.py:459; L6, Stage 7) | 200 `{"result": "ok"}` (app.py:461) | 401 only. A non-existent id **also** returns 200 `{"result": "ok"}` (app.py:459-461) |
| A9 | `/api/dashboard` | GET | `api_dashboard` app.py:464-466 | Yes, app.py:465 | – | – | 200 `{"total", "open", "overdue", "due_soon", "completed_this_week"}` (app.py:467-477) | 401; bad stored `due_date` → 500 (app.py:471-472) |
| – | `/static/<path:filename>` | GET | Flask built-in | No | path | – | style.css (base.html:6) | 404 if missing |

### 3.3 Answers to the recon questions

**Q1. JSON API or only HTML forms?** **Both.** 9 JSON endpoints under `/api` (app.py:311-477, header "JSON REST API" at app.py:312), documented in README.md:29-38 ("JSON REST API (all under `/api`, session-cookie authenticated except register/login)"). Evidence: `jsonify(...)` with explicit status codes, e.g. `return jsonify({"error": "invalid username"}), 400` (app.py:321), `return jsonify(row_to_task(...)), 201` (app.py:420). Mapping of the brief bullets:

| Brief bullet | What it means here | STQA07 layer |
|---|---|---|
| Test major web workflows and client-server validation | HTTP-level web workflows; send what the browser would block | Client-server validation, Web |
| Identify important REST API endpoints | A1-A9, ranked by risk in Section 8 | API |
| Test valid requests and expected responses | e.g. `POST /api/tasks` valid → 201 and a task object matching the input | API (functional) |
| Test invalid inputs, missing data, incorrect data types and edge conditions | Missing/empty fields, wrong JSON types, `"false"` for `done`, bad dates, unknown category ids, page/per_page 0/-1/huge, non-existent ids | API (functional), Client-server validation |
| Validate relevant HTTP status codes and response content | Status (STQA07 s.13 table) **and** body/headers | API (functional, contract) |
| Compare UI and server-side/API behaviour where relevant | Same input via form POST and via API | Client-server validation |

**Q2. CSRF protection?** **None found.** No form has a token field (register.html:7-13, login.html:7-13, task_form.html:5-25, index.html:40-42, 50-52); requirements.txt lists only Flask==3.0.3; `grep -i csrf` returns nothing (lead L8). Stage 7.

**Q3. How is the user identified?** Flask's built-in **session cookie**; no Flask-Login (app.py:22 imports only Flask; requirements.txt:1). Login stores `user_id` and `username` (app.py:157-158, 172-173, 328-329, 341-342). The cookie is signed with `SECRET_KEY` (app.py:28; `SecureCookieSessionInterface`, flask/sessions.py:288). Framework defaults in effect, none overridden by the app: name `session`, **HttpOnly on, Secure off, SameSite not set** (flask/app.py:186-191). The session is **never made permanent** (no `session.permanent` in app.py, grep), so the cookie has no expiry date and lasts until the browser closes (flask/sessions.py:227-233); there is **no server-side session timeout**. Web and API share the same cookie. There is no API logout; `/logout` (GET) clears the session (app.py:179-182).

When **not logged in**: W1-W5 work normally; W6-W13 → 302 /login (app.py:119-120); A1, A2, A3 work normally (A3 contrary to README – L4, Stage 7); A4-A9 → 401 JSON (app.py:128-129).

**Q4. Wrong HTTP method?** The router answers before app code runs: **405 Method Not Allowed** with an `Allow` header (werkzeug/routing/map.py:624; werkzeug/exceptions.py:364-375, 396), as an HTML page. Examples: `GET /tasks/5/toggle`, `GET /tasks/5/delete`, `POST /logout`, `POST /dashboard`, `PATCH /api/tasks/5`, `POST /api/tasks/5`. Routing comes first, so a logged-out `GET /tasks/5/toggle` also gets 405, not a redirect. GET routes also answer HEAD (werkzeug/routing/rules.py:496-497); every route answers OPTIONS (flask/sansio/app.py:640-643).

**Q5. Task id that does not exist / belongs to someone else?**

| Route | Non-existent id (Stage 6) | Another user's id (**Stage 7, lead N9 – not tested in Stage 6**) |
|---|---|---|
| W9/W10 edit | 302 → / (app.py:253-254) | Code: same 302 (scoped query app.py:250-252) |
| W11 toggle | 302 → /, nothing changes (app.py:276, 281) | Code: same, nothing changes |
| W12 delete | 302 → /, nothing deleted (app.py:288-290) | Code: same (scoped delete app.py:288) |
| A5 GET, A7 PUT | 404 `{"error": "not found"}` (app.py:396-397, 430-431) | Code: same 404 (scoped query); STQA07 s.13 lists 403 for "not allowed" – which status is right is a Stage 7 question |
| A8 DELETE | **200 `{"result": "ok"}`**, nothing deleted (app.py:459-461) – observation under A-4 (idempotent DELETE) | Code: deletes the other user's task (app.py:458-459; L6, R-02) |

Ids that are not plain positive integers (`/tasks/abc/edit`, `/api/tasks/-1`) never reach the app: the `int` converter accepts unsigned integers only (werkzeug/routing/converters.py:142, 178-186), so the router returns an **HTML 404** (werkzeug/routing/map.py:629), also under `/api/...`.

---

## 4. Layer 1 – Client-server validation (STQA07 s.7-10)

STQA07 s.7: validation "can occur at: Client before sending request; Server before processing data; Database during constraint enforcement". The table therefore has a database column. Database facts: `users.username` has **no UNIQUE** constraint (app.py:60; `categories.name` has one, app.py:65); `tasks.title` is `NOT NULL` (app.py:70); no foreign keys (app.py:67-77); `due_date` is plain `TEXT` (app.py:73).

"Match?" = does the server (or database) enforce at least what the browser and the spec promise? **Bold = mismatch.** STQA07 s.8 says client validation "can be bypassed … modify http requests, use api tools (e.g., postman), manipulate form data"; that is how each test idea is sent.

| Form / field | Browser rule (file:line) | Server rule (file:line) | Database rule | Match? | Test idea |
|---|---|---|---|---|---|
| Register – username | `type="text" required`; hint "(3-20 chars, letters/numbers/underscore)" is text only, no `minlength`/`maxlength`/`pattern` (register.html:8-9) | strip, 3-20, `isalnum()` or `_` (app.py:142-145; helpers.py:52-58). `isalnum()` also accepts non-ASCII letters (revision_log 2026-11-06) | `NOT NULL` only (app.py:60) | **Partly**: browser checks only "not empty"; server is stricter (safe) | POST `/register` with `username` missing → 200 + username error, no user created |
| Register – password | `type="password" required`; hint "(min 8 characters)" (register.html:10-11); no `minlength` | `len(password) > 8` (helpers.py:49, via app.py:146); message "at least 8" (app.py:147) | – | **No – DEF-001**: hint, message and spec (helpers.py:44) say ≥ 8, code needs ≥ 9. STQA07 s.8 names "password length requirement" as a typical client check; the form has none | `POST /api/register` with an 8-char password: same helper (app.py:322), so the defect is server-side and affects both channels – link, do not re-log |
| Register – duplicate username | – | None (app.py:150; app.py:326) | **No UNIQUE** (app.py:60) | **No – DEF-002**. STQA07 s.9 lists "duplicate data detection" and "checking if a username is already taken" as server-side validation; none of the three layers checks | `POST /api/register` with an existing name → link DEF-002 |
| Login – username, password | `required` on both (login.html:9, 11) | No format rule; failed lookup → generic error (app.py:170-175) | – | Yes | POST `/login` with both fields missing → 200 + "Invalid username or password.", no session cookie |
| Task – title | `type="text" required`, no `maxlength` (task_form.html:7) | Web create/edit: strip only, **no check** (app.py:231, 256). API create: non-empty after strip (app.py:405-407). API PUT: no strip, no check (app.py:434) | `NOT NULL` (app.py:70): blocks only `null`, not `""` | **No – DEF-003**, and against STQA07 s.10 "Maintain consistent validation rules": three different server rules for one field | Title `"   "` via web POST, API POST and API PUT – one comparison |
| Task – title with apostrophe | (normal text) | Stored via bound parameters (app.py:235-239, 413-417) | – | Expected to work | Create `Mum's` via web and API; shown correctly (Stage 6, Q7) |
| Task – description | `<textarea>`, no rules (task_form.html:10) | Web strips (app.py:232, 257); API stores as sent, any JSON type (app.py:408, 435) | `DEFAULT ''` (app.py:71) | No rule anywhere; **handling differs** (web trims, API does not) | `"  x  "` via web vs API → stored values differ |
| Task – category_id | `<select>` limited to "None" + existing ids (task_form.html:13-18) | **None** (app.py:233, 258, 409, 436) | **No foreign key** (app.py:72) | **No – L12** | POST `category_id=999` and `abc` (web and API) |
| Task – due_date | `type="date"` sends only `YYYY-MM-DD`, no `min`/`max` (task_form.html:21) | **None** on save (app.py:234, 259, 410, 437); parsed later (helpers.py:31) | `TEXT`, no check (app.py:73) | **No – L11**: highest impact; a bad value is saved and later crashes reads | POST `due_date=31/12/2026`, then GET `/`, `/dashboard`, `/api/tasks` |
| Task list – category filter | `<select>` of names (index.html:10-15) | Unknown name ignored (app.py:200-201) | – | Yes (lenient) | `GET /?category=Nope` → all tasks, silently unfiltered |
| Task list – status filter | `<select>` "", open, done (index.html:16-20) | Other values ignored (app.py:205-208) | – | Yes (lenient) | `GET /?status=DONE` → all tasks |
| Task list – search `q` | `type="text"`, no limits (index.html:21) | Web: bound parameter (app.py:210-212). API: f-string (app.py:379) | – | **UI vs API differ** | Search `Mum's` via web (expect normal) and via API (likely 500 → DEF under A-4). Injection payloads → Stage 7 |
| Delete button | JavaScript `confirm('Delete this task?')` (index.html:50) | No confirmation (app.py:284-290) | – | Expected (UI aid) | Direct POST deletes without prompt – note only |
| API only – `done` | No field; UI uses the toggle (index.html:40-42) | `bool()` of any value (app.py:438, 447) | `INTEGER NOT NULL` (app.py:74) | **No – L15** | PUT `{"done": "false"}` |
| API only – `page`, `per_page` | No UI pagination (web list shows all, app.py:214-215) | Integer, no range check (app.py:358-359, 382; L16) | – | **No** range rule anywhere | per_page 0, 1, -1, 1000; page -1, `abc` |

**DEF-001 in this comparison:** the one field where the browser-visible promise (hint "min 8", register.html:10) and the server rule (`> 8`, helpers.py:49) contradict each other. The browser has no `minlength`, so it blocks nothing; the server refuses 8 characters with a message that repeats the wrong promise (app.py:147). API register uses the same helper (app.py:322), so Stage 6 can show the defect is server-side in both channels.

**STQA07 s.10 best practices against the app (static check, to be confirmed by execution):**

| Best practice | What the code shows | Stage 6 handling |
|---|---|---|
| Implement validation on both client and server | Task fields: client only (title, date, category); register: both | Covered by the table above |
| Never trust client input / Validate at server level | Web task routes trust the form completely (app.py:231-234, 256-259) | Bypass tests above |
| Use centralized validation logic | Register uses shared helpers for web and API (helpers.py:42-58) – good; task title has no shared rule | Comparison tests |
| Maintain consistent validation rules | Title: three different rules (above); description trimmed only on web | Comparison tests |
| Return meaningful but safe error messages | Web register errors state the rule (app.py:145, 147); API errors only say `"invalid username"` / `"invalid password"` (app.py:321, 323), so the API caller is not told the rule (N10). A 500 in debug mode shows a traceback (Section 6.4) | Record in results; "safe" part = error-handling check |
| Log validation failures | No logging in app.py (grep `logging`/`logger`: none) | Not observable over HTTP; static observation N11 |
| Include validation tests in CI/CD | – | Week 6 (automation/regression) |

---

## 5. Layer 2 – API testing (STQA07 s.11-13)

### 5.1 Functional testing (STQA07 s.12: "correct data and status codes for a wide range of requests, including error handling")

Per endpoint: valid request(s) with full response-body check, then negative and edge cases from Section 4 and leads L10-L16, N1-N8. Expected status from the README where stated, else STQA07 s.13, else RFC 9110 (A-4).

### 5.2 Contract testing (README API section as the contract)

The app has no OpenAPI/Swagger file (recon_report.md:127), so the contract is README.md:29-38 plus the data model README.md:40-43. Clauses to check:

| Contract clause (README) | Source | Code (to confirm by test) |
|---|---|---|
| All `/api` endpoints session-cookie authenticated except register/login | README.md:29 | A4-A9 decorated; A3 not (L4 → Stage 7) |
| `POST /api/register` takes `{"username", "password"}` | README.md:30 | app.py:317-319 |
| `POST /api/login` takes `{"username", "password"}` | README.md:31 | app.py:335-337 |
| `GET /api/categories` | README.md:32 | app.py:347-351; content = seeded Work, Personal, Study, Urgent (README.md:42) |
| `GET /api/tasks?category=&status=&q=&page=&per_page=` | README.md:33 | app.py:358-362 |
| `POST /api/tasks` takes `title, description, category_id, due_date "YYYY-MM-DD"` | README.md:34 | app.py:404-410; date format not enforced (L11) |
| `GET /api/tasks/<id>` | README.md:35 | app.py:389-398 |
| `PUT /api/tasks/<id>` — partial updates accepted | README.md:36 | app.py:433-438 |
| `DELETE /api/tasks/<id>` | README.md:37 | app.py:454-461 |
| `GET /api/dashboard` | README.md:38 | app.py:464-477; counters as README.md:27 |
| Task fields as the data model (id, user_id, title, …) | README.md:43 | Response omits `user_id`, adds `category` and `urgency` (app.py:85-97) – check and record |
| Urgency values `No due date`, `Overdue`, `Due Today`, `Due Soon`, `Upcoming`, `Done` | README.md:45-47 | `Due Today` never produced (DEF-006) – link |

The README states no status codes and no error-body format, so status/error expectations come from STQA07 s.13 and RFC 9110 (A-4).

### 5.3 End-to-end workflows (STQA07 s.12: "complete, real-world workflows that involve multiple API calls")

Candidates: (1) register → login → create → list → get → update → mark done → dashboard → delete → get 404; (2) create with filters and pagination, then filter/search/page through; (3) web + API mixed: log in via API, create via API, see it on the web list and dashboard (shared session cookie).

### 5.4 STQA07 API challenges and best practices that shape the plan

STQA07 s.13: challenge "Data environment setup" → disposable app copy (Section 10); best practices "Use test environments" (Section 10), "Automate regression suites" (pytest, reused in Week 6), "Validate contracts" (5.2), "Test negative scenarios" (5.1), "Include security validation" (Stage 7).

---

## 6. Layer 3 – Web application testing (STQA07 s.14-17)

STQA07 s.15 types: functional (in scope), UI/UX and compatibility (done in Stage 5), security (Stage 7). Web-specific areas from s.16:

### 6.1 Session & cookie testing ("session timeout, logout behavior, cookie security flags, multiple login handling")

| Area | What the code shows | Stage 6 check |
|---|---|---|
| Cookie created/deleted (s.15: "cookies are created, deleted … correctly (e.g., staying logged in after refreshing the page)") | Set on register/login, cleared on logout (app.py:157-158, 172-173, 181) | `Set-Cookie` after login; still logged in on the next request; cookie emptied after `/logout` |
| Cookie security flags | HttpOnly on, Secure off, SameSite not set (flask/app.py:186-191) | **Record** the flags from the real `Set-Cookie` header; deeper analysis Stage 7 |
| Session timeout | No permanent session, no lifetime set; cookie lasts until browser closes (flask/sessions.py:227-233; no `permanent` in app.py) | Record: no expiry attribute on the cookie; no server timeout. Long-idle test not practical – note as limitation |
| Logout behaviour, incl. browser Back (**L26 / UO-012, moved to Stage 6**) | `session.clear()` then redirect (app.py:181-182); no `Cache-Control` header anywhere in app.py (grep) | After logout: protected routes → 302 /login (HTTP); response headers on `/` recorded (no `Cache-Control`); **browser Back re-check** in Chrome (manual, one scenario, since the cached page is browser behaviour). STQA07 s.17 also lists "caching behavior validation". Whether showing cached data is a security risk stays Stage 7 (NFR-01) |
| Multiple login handling | No restriction; the cookie holds one user; logging in again replaces it (app.py:172-173) | Same user logged in from two clients at once (both work?); user B logs in on a client where A is logged in (A's data no longer visible) |

### 6.2 Form validation testing ("required fields, boundary values, invalid inputs, server-side validation")

= Layer 1 (Section 4). The browser's own checks were tested in Stage 3 (TC-BB-014, 025); Stage 6 adds the server side only.

### 6.3 Navigation & redirect testing ("menu links, breadcrumb navigation, redirect behavior, back/forward browser functionality")

| Area | Code | Stage 6 check |
|---|---|---|
| Redirect behaviour | Login/register → `/` (app.py:159, 174); logout → `/login` (app.py:182); task actions → `/` (app.py:241, 265, 281, 290); protected routes logged out → `/login` (app.py:120) | Status 302 and exact `Location` for each |
| Links have no 404 (s.15) | 10 `href`s in templates (base.html:10, 13-14, 16; index.html:6, 49; login.html:14; register.html:14; task_form.html:24; style link base.html:6) | Fetch every link target found in the served pages → no 404 |
| Menu links | Nav links (base.html:10-17) | Clicked in Stage 5 (TC-GUI); Stage 6 checks targets at HTTP level only |
| Breadcrumbs | None in any template | N/A |
| Back/forward | Browser behaviour | Only the logout case (6.1); general back/forward was walked in Stage 5 |
| Wrong method | 405 (Section 3.3 Q4) | Sample on web and API routes |

### 6.4 Error handling testing ("proper error messages, no sensitive data exposed, graceful failure handling")

| Area | Code | Stage 6 check (report only) |
|---|---|---|
| Error message quality | Web: rule stated (app.py:145, 147, 175); API: short codes (app.py:321, 323, 344, 397, 407) | Record message per negative test |
| No sensitive data exposed | App runs with `debug=True` (app.py:482): an unhandled error shows the Werkzeug debugger page with traceback and source lines; no error handlers (grep) | For each 500 found: record whether the debug page/traceback is shown (STQA07 s.16 "no sensitive data exposed"); redact the secret key in evidence. Analysis → Stage 7 (L13) |
| Graceful failure | No custom 404/405/500 pages; `/api` errors from the router are HTML | Record content type and body of 404/405/500 under `/api` (N6) |

### 6.5 Web workflows at HTTP level (brief: "major web workflows")

(1) register → create → toggle → dashboard → delete → logout via form POSTs; (2) filter/search via query parameters; (3) edit flow including a missing id.

---

## 7. Link to existing work

### 7.1 Requirements

| ID | Relevance | Stage |
|---|---|---|
| REQ-01..05 | API register/login, form POSTs bypassing the browser | 6 |
| REQ-06 | Logout, cookie cleared, Back after logout (L26) | 6 (security view 7) |
| REQ-07 | 302 / 401 on every protected route | 6, except `/api/categories` without login (L4) → 7 |
| REQ-08 | Own tasks only | **7** (Q6) – no Stage 6 test |
| REQ-09..14 | Create/edit/toggle/delete through API and form POST | 6 |
| REQ-15..17 | Filters, search (incl. `Mum's`), pagination, get-by-id | 6 |
| REQ-18 | `/api/categories` content (4 seeded names) | 6 (content); access without login → 7 |
| REQ-19, 20 | API `urgency` and `/api/dashboard` vs web dashboard | 6 |
| REQ-21 | Unit level only (TC-WB-028) | Out |
| NFR-01, NFR-04 | Security, performance | 7 |
| NFR-02, NFR-03 | GUI, accessibility, compatibility (incl. mobile web) | Done (Stage 5) |

### 7.2 Defects

| Defect | Relation to Stage 6 |
|---|---|
| DEF-001 | Re-observe via API register – link |
| DEF-002 | Re-observe via API register – link (STQA07 s.9 "duplicate data detection") |
| DEF-003 | Web confirmed; API PUT part (L10) open for Stage 6 |
| DEF-005 | API stores the raw title; script execution → Stage 7 |
| DEF-006 | Visible in API `urgency` and `/api/dashboard` – link |
| DEF-007, 008 | Feed `/api/dashboard` (app.py:473); not practical over HTTP |
| DEF-004, 009..016 | UI/accessibility/mobile web – Stage 5 (DEF-016 is the mobile-web reference) |

### 7.3 Recon leads – Stage 6 / Stage 7 boundary

| Lead | Topic | Stage |
|---|---|---|
| L10 (API PUT) | Title not checked on PUT | **6** |
| L11 | due_date not format-checked | **6** |
| L12 | category_id not checked | **6** |
| L14 | Non-string username → crash | **6** |
| L15 | `done: "false"` counts as done | **6** |
| L16 | page/per_page no range check | **6** |
| **L26** | Back after logout shows cached page | **Moved to 6** (STQA07 s.16 logout behaviour, s.17 caching); security impact still assessed in 7. recon_report.md row L26 updated 2026-11-08 (Q11) |
| L5 | f-string SQL in API search | **Split** (Q7): normal apostrophe text (`Mum's`) = 6; injection-style payloads = 7 |
| L4 | `/api/categories` open without login | **7**. Note for Stage 7: categories are **global**, not per-user – the table has no `user_id` (app.py:63-66), is seeded once with 4 names (app.py:31, 80-81) and no route creates categories, so the open endpoint exposes only those 4 fixed names |
| L6 | API DELETE not scoped to owner | **7** |
| L7 → DEF-005 (script), L8 (CSRF), L13 (secret key, debug mode) | – | **7** (Stage 6 only *records* whether a 500 shows the debug page, 6.4) |
| L1, L2, L3, L9 | Already DEF-006, 001, 007, 002 | Link only |
| L17-L25, L27 | UI/accessibility | Stage 5, done |

### 7.4 New observations from this recon (unverified until execution)

| # | Observation | Source | Stage |
|---|---|---|---|
| N1 | Valid JSON that is not an object (`[1]`, `"x"`) makes `data.get` fail → likely 500 on A1, A2, A6, A7 | app.py:317-318, 335-336, 404-405, 433-434 | 6 |
| N2 | Non-string `title` on API create → `.strip()` fails → likely 500 | app.py:405 | 6 |
| N3 | API create with a bad `due_date` commits the row before the response crashes; later reads for that user also crash (extends L11) | app.py:418-420 → 94 → helpers.py:31 | 6 |
| N4 | PUT `"title": null` → NULL into `NOT NULL` column → likely 500 | app.py:434, 445-447; app.py:70 | 6 |
| N5 | DELETE of a non-existent id returns 200 `{"result":"ok"}`; GET/PUT return 404 – observation under A-4 | app.py:459-461 vs 396-397, 430-431 | 6 |
| N6 | Router 404/405 and crashes return HTML, not JSON, under `/api` | no error handlers in app.py; werkzeug/routing/map.py:624, 629 | 6 |
| N7 | Refused web forms return 200 (not 4xx) | app.py:160, 176; werkzeug/sansio/response.py:93 | 6 (oracle note) |
| N8 | Web list has no pagination; API defaults to 10 per page | app.py:214-215 vs 358-359, 381-382 | 6 (comparison) |
| N9 | Access to / update of another user's task: GET/PUT/edit/toggle are scoped by `user_id`; API DELETE is not (L6). The app never returns 403 (STQA07 s.13) | app.py:250-252, 273-275, 288, 393-395, 426-428, 458-459 | **7** (recon lead only, Q6) |
| N10 | API register errors do not state the rule (`"invalid username"`), unlike the web messages (STQA07 s.10 "meaningful … error messages") | app.py:321, 323 vs 145, 147 | 6 |
| N11 | No logging of validation failures (STQA07 s.10 "Log validation failures") | app.py (no `logging` import, grep) | 6, static only |

N1-N11 were added to the lead register as **L28-L38** (same order, N1 = L28 … N11 = L38), all unverified (decision Q9).

### 7.5 Earlier manual tests that already cover web workflows (do not repeat in the browser)

| Earlier TCs (Stage 3, browser) | Already covered | Stage 6 adds at HTTP level |
|---|---|---|
| TC-BB-001..015 (register) | All username/password boundaries through the form | API register: representative boundaries, wrong types, missing fields; form POST with fields the browser would block |
| TC-BB-016..019 (login) | Correct/wrong/unknown credentials | API login 200/401; cookie set or not |
| TC-BB-020, 021 (access, logout) | Redirect to login; logout ends session | Status + `Location` for every protected route; 401 for every protected API route; cookie flags; Back after logout (L26) |
| TC-BB-023..030 (create/edit) | Valid create/edit; empty/space/long/HTML titles | API create/PUT validation, bad dates, unknown categories, wrong types, `Mum's` |
| TC-BB-031, 052 (own data) | Web ownership | Not repeated – Stage 7 (Q6) |
| TC-BB-032..036 (toggle, delete) | Buttons | PUT `done` values, `completed_at` in JSON; missing ids |
| TC-BB-037..042 (filters, search) | UI filters | API filters, pagination, odd parameter values, apostrophe search |
| TC-BB-043..050 (urgency, dashboard) | UI labels/counters | One API-vs-web dashboard comparison |
| TC-BB-051 (categories) | Form list | `/api/categories` content (contract) |
| TC-CMP-005/006 (Stage 5) | Mobile web layout | Not repeated; mobile out of scope (Section 2) |

---

## 8. Proposed scope and scenario count (proposal only)

**Out of scope (and why):** `/static/<path>` (framework, no app logic); security and performance test types (Stage 7: injection payloads L5, script in titles DEF-005, cross-user access N9/L6, `/api/categories` without login L4, CSRF L8, secret key/debug analysis L13, TLS – the dev server runs plain http (README.md:17), STQA07 s.15); visual GUI, compatibility, accessibility (Stage 5); mobile app testing (Section 2); REQ-21 boundaries (unit level, Stage 4).

| STQA07 layer | Group | Scenarios (approx.) | Main risks |
|---|---|---|---|
| Client-server validation | Register/login form POST bypass + API comparison (DEF-001, DEF-002) | 4 | R-04, R-05 |
| | Task title / description / apostrophe across web, API create, API PUT | 4 | R-07 |
| | due_date and category_id bypass (web + API) | 4 | R-07 |
| | Filter/search unusual values (web vs API, `Mum's`) | 3 | R-10 |
| API | Functional A1 register, A2 login | 8 | R-04, R-05 |
| | Functional A3 categories (content), A4 list/filter/pagination | 8 | R-10 |
| | Functional A5 get, A6 create, A7 update, A8 delete (own data, missing ids, wrong types) | 22 | R-07, R-09 |
| | Functional A9 dashboard vs web dashboard | 2 | R-01 |
| | Contract checks (Section 5.2) | 6 | – |
| | End-to-end workflows | 3 | – |
| Web application | Session & cookie | 5 | R-08 (recorded only) |
| | Navigation & redirect (incl. link check, 405) | 4 | – |
| | Error handling (404/405/500 content, debug page) | 3 | R-08 (recorded only) |
| | HTTP-level web workflows | 3 | – |
| **Total** | | **≈ 79** (to be trimmed by risk in test design) | |

---

## 9. Tools

STQA07 lists API tools (s.13: Postman – manual testing; Swagger – API documentation; REST Assured – automated testing; JMeter – load testing; Karate – BDD API testing) and web tools (s.17: Selenium, Cypress, Playwright, JMeter). The brief allows "approved tools such as PyTest/Selenium".

| Tool | STQA07 role | Fit for this project |
|---|---|---|
| **pytest + `requests`** (chosen; `requests==2.34.2` pinned in `requirements-qa.txt`, 2026-11-08) | The Python counterpart of "REST Assured – automated testing" | Named in the brief; same language and runner as Stage 4; tests the real running server over real HTTP; the same files become the Week 6 regression suite (STQA07 s.13 "Automate regression suites") |
| REST Assured, Karate | Automated / BDD API testing | Java/JVM tools: a second language and build stack for no extra coverage |
| Postman | Manual testing | Good for exploring and for the live demo; a few manual requests may be captured as evidence. Not used for the suite |
| curl | (not in STQA07) | Already installed; a few hand-made requests for the report and demo |
| Swagger/OpenAPI | Documentation | The app has none (recon_report.md:127); the README is the contract (5.2) |
| JMeter | Load testing | Stage 7 (performance) |
| Selenium / Playwright / Cypress | Web automation | Week 6 UI automation; Stage 6 needs a browser only for the Back-after-logout check (6.1), done manually |

In plain words: `requests` is a Python library that behaves like a browser without a screen; it sends the same HTTP requests and returns the status code, headers and body, which pytest then checks automatically and logs as expected versus actual.

---

## 10. Test environment: setup and reset procedure (mandatory, decision Q3)

**Rule: every Stage 6 request goes to a hash-checked copy of the app with a fresh database. Never send requests to the live `pytodo-pro/` app or its `pytodo_pro.db`** (it holds the Stage 3/5 accounts and tasks that earlier evidence refers to). This follows STQA07 s.13 "Use test environments" and s.17 "Use staging environments".

From the workspace root (folder containing `pytodo-pro/` and `pytodo-pro-qa/`), once per run:

```bash
# 0. The live app must NOT be running (both would use port 5000)
lsof -nP -iTCP:5000 -sTCP:LISTEN && echo "STOP: something is on port 5000" || echo "port 5000 free"

# 1. Integrity of the original app (must be MODIFIED: 0, DELETED: 0)
python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify

# 2. Fresh copy, without database and bytecode, outside the repo
rm -rf tools_out/stage6_app
rsync -a --exclude .DS_Store --exclude pytodo_pro.db --exclude __pycache__ pytodo-pro/ tools_out/stage6_app/

# 3. The copy must match the baseline exactly (UNCHANGED: 11, NEW: 0)
python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify --app tools_out/stage6_app

# 4. Start the copy as documented (python app.py); init_db() creates an empty DB with the 4 categories (app.py:53-82, 480-482)
cd tools_out/stage6_app && ../../pytodo-pro-qa/.venv/bin/python app.py     # leave running in its own terminal

# 5. Guard: the process on port 5000 must run from the copy, not from pytodo-pro/
lsof -nP -iTCP:5000 -sTCP:LISTEN            # note the PIDs
lsof -a -p <pid> -d cwd                      # must show .../tools_out/stage6_app

# 6. Run the Stage 6 tests (base URL http://127.0.0.1:5000)

# 7. Stop the copy (Ctrl+C, or kill -TERM <pids> – debug mode runs 2 processes), then delete it
rm -rf tools_out/stage6_app

# 8. Integrity of the original app again
python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify
```

Steps 2-3 were dry-run on 2026-11-08 (copy made, hash check UNCHANGED 11 / NEW 0, copy deleted; the app was not started).

**Test data:**
1. Users created by the tests through `/api/register`, with a run stamp (e.g. `s6_<run>_alice`), passwords of 10+ characters (DEF-001).
2. Tasks created through the API in each test's setup; no reliance on test order.
3. Time-dependent expectations (urgency, dashboard) use due dates relative to the run date.
4. Evidence in `04_Web_API/evidence/` (`EV_<TC-ID>_<date>`): request/response logs, pytest console and JUnit XML. Debug pages from 500 errors saved with the secret key redacted (pending Q8).
5. `tools_out/` is outside the repo; nothing from the copy is committed.

---

## 11. Decisions, limitations and open questions

### 11.1 Team decisions (2026-11-08)

| # | Decision |
|---|---|
| Q1 | Lecturer slides are in `00_References/slides/` (gitignored, never committed). **STQA07** is the Stage 6 source and overrides general practice; STQA08, STQA0910, STQA1112 are for later stages. |
| Q2 | Add `requests`, pinned, to `requirements-qa.txt` only → done (`requests==2.34.2`). |
| Q3 | Mandatory disposable, hash-checked app copy with a fresh DB per run (Section 10). |
| Q4 | Assumption A-4 (Section 0). |
| Q6 | Another user's task (read/update/delete) = Stage 7 (STRIDE); recon lead N9 only. |
| Q7 | Apostrophe text (`Mum's`) = Stage 6 functional; injection payloads = Stage 7. |
| Q10 | The Week 4 bullets used are confirmed. |
| Q11 | recon_report.md L26 row updated now: Stage 6 session & cookie testing; security impact assessed in Stage 7. |
| Q5 | TC-WEB-### and TC-API-###. Client-server validation tests use the prefix of their channel, with "Client-server validation" in the Technique/Test Type column. |
| Q8 | Werkzeug debug pages may be evidence as screenshots with SECRET_KEY and the debugger PIN redacted. Never type into or use the interactive debugger console (it would execute code on the server – out of scope). Raw HTML only in `../tools_out/stage6/`, never committed. |
| Q9 | N1-N11 added now to recon_report.md as L28-L38, status Unverified. |
| – | N1-N11 stay unverified until execution. `/api/categories` without login → Stage 7 lead (categories are global, 7.3). L26 moved to Stage 6 (6.1). Mobile app testing out of scope (Section 2). |

### 11.2 Changes made because of STQA07

1. Recon restructured into STQA07's three layers (Sections 4-6); mobile layer explicitly out of scope with justification.
2. Client-server validation gained a **database** column (STQA07 s.7); DEF-002 now framed as a failure of "duplicate data detection" (s.9).
3. A-4 oracle includes the STQA07 status-code table (incl. **403**, which the app never returns) and s.10 best practices; new static check of the app against those practices (Section 4), giving observations N10 (API error messages do not state the rule) and N11 (no logging).
4. API work split into **functional / contract / end-to-end** (s.12); a contract clause table from the README added (5.2).
5. New web-specific areas from s.16: session & cookie (flags recorded, no session timeout, multiple login), navigation/redirect incl. a link check (s.15 "no 404"), error handling incl. debug-page check (report only).
6. **L26 moved to Stage 6** (logout behaviour, back button, caching – s.16, s.17).
7. Tool choice justified against STQA07's tool tables (Section 9).
8. Scenario estimate rose from ≈ 70 to ≈ 79 (session/cookie, navigation, error handling, contract), while other-user checks left Stage 6.

### 11.3 Limitations

- STQA07 wording was taken from the PDF's extracted text (`pypdf`); slide layout and diagrams were not reviewed visually.
- Session timeout cannot be tested meaningfully: the app sets none, and the browser-close expiry depends on the browser.
- The Back-after-logout check depends on browser caching; it will be run in Chrome 156 only (Stage 5 baseline A-3).

### 11.4 Still open

None (Q5, Q8, Q9 answered 2026-11-08, see 11.1).

---

## 12. Integrity check

Run at the end of this recon (2026-11-08) from the workspace root: `python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify` → baseline files 11, UNCHANGED 11, **MODIFIED 0, DELETED 0**, NEW 2 (`__pycache__/helpers.cpython-312.pyc`, `pytodo_pro.db`, both expected runtime files). Exit code 0.
