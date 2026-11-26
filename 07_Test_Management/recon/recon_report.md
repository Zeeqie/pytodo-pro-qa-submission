# PyTodo Pro - Read-only Reconnaissance Report (Stage 1)

| | |
|---|---|
| Date | 2026-11-04 |
| Prepared by | QA team |
| Application folder | `../pytodo-pro` (not in this repository) |
| Version identifier | Folder fingerprint SHA-256 `c90370946c94ce8a901913d1ad90c1315165b08dd2face4739e653075ba1a3ab`, 11 files (`../app_baseline/source_fingerprint.md`) |
| Method | Reading source files and command output only. No app file was modified (see `../app_baseline/integrity_after_setup.txt`). |

All `file:line` references are relative to `pytodo-pro/`. This report describes facts; it does not make quality judgements or raise defects. Where code and the app's own documentation differ, both are quoted for follow-up in later stages.

Companion files:
- `app_documentation_summary.md` - B0 in full
- `routes_inventory.csv` - B6 route table
- `data_model_and_rules.md` - B8 and B9 in full
- `../../02_White_Box_Coverage/code_inventory.csv` - B13 output

---

## B0 Documentation inside the package

Only two non-code files exist: `README.md` (requirements source: **Y**) and `requirements.txt` (N). No licence, spec, manual, screenshots or API docs. Requirement-like wording also appears in docstrings in `helpers.py` (lines 13-25, 43-46, 53, 62-68). Full summary and quoted rule wording: `app_documentation_summary.md`.

## B1 Licence

No licence file and no licence/copyright text anywhere in the package (`grep -rnE "LICEN|licen|copyright"` returned nothing). Licence type: **none stated**. Redistribution terms: **UNKNOWN** - treated as course material supplied by the lecturer; source is not copied into this repository.

## B2 Language, framework, dependencies

| Item | Value | Source |
|---|---|---|
| Language | Python | app.py, helpers.py |
| Web framework | Flask 3.0.3 (pinned) | requirements.txt:1 |
| Installed transitive deps | Werkzeug 3.1.9, Jinja2 3.1.6, MarkupSafe 3.0.4, itsdangerous 2.2.0, click 8.5.0, blinker 1.9.0 | `../environment/pip_freeze_app.txt` |
| Required Python version | Not stated by the app (**UNKNOWN**). Flask 3.0.3 package metadata: `Requires-Python: >=3.8` | flask-3.0.3.dist-info/METADATA |
| Database driver | `sqlite3` (standard library) | app.py:18 |
| Password hashing | `werkzeug.security.generate_password_hash / check_password_hash` | app.py:23 |
| Templating | Jinja2 via `render_template` | app.py:22 |
| Front-end JS/CSS frameworks | None (one hand-written stylesheet, inline `onchange`/`onsubmit` attributes only) | static/style.css; templates/index.html:10,16,50 |

## B3 Directory tree (as supplied)

```
pytodo-pro/
├── README.md           (57 lines)
├── app.py              (482 lines)
├── helpers.py          (75 lines)
├── requirements.txt    (1 line)
├── static/
│   └── style.css       (79 lines)
└── templates/
    ├── base.html       (24 lines)
    ├── dashboard.html  (27 lines)
    ├── index.html      (60 lines)
    ├── login.html      (16 lines)
    ├── register.html   (16 lines)
    └── task_form.html  (26 lines)
```
Created at runtime (not part of the supplied package): `pytodo_pro.db`, `__pycache__/helpers.cpython-312.pyc`.

## B4 How to run (per the app's own docs)

| Item | Value | Source |
|---|---|---|
| Documented steps | `python -m venv venv`; `source venv/bin/activate`; `pip install -r requirements.txt`; `python app.py` | README.md:9-14; app.py:9-11 |
| Entry point | `app.py` -> `if __name__ == "__main__": init_db(); app.run(debug=True)` | app.py:480-482 |
| Host / port | `http://127.0.0.1:5000/` (Flask defaults; not set in code) | README.md:17; app.py:13-14 |
| Debug mode | on (`debug=True`) - starts Werkzeug reloader and debugger | app.py:482 |
| Config values | `SECRET_KEY` = [present, value redacted], hard-coded | app.py:28 |
| DB path | `DATABASE = os.path.join(os.path.dirname(__file__), "pytodo_pro.db")` | app.py:30 |
| Environment variables read | **None** (`grep environ\|getenv` found nothing; no `.env`/`.env.example` file) | app.py, helpers.py |

Commands that worked in this environment: see `../environment/environment_record.md`.

## B5 Database

| Item | Value | Source |
|---|---|---|
| Type | SQLite 3 file | app.py:18, 41 |
| Location | `pytodo-pro/pytodo_pro.db` (next to app.py) | app.py:30 |
| Creation | `init_db()` runs `CREATE TABLE IF NOT EXISTS` for users, categories, tasks | app.py:53-79 |
| When created | Only when started via `python app.py` (`init_db()` is called only in the `__main__` block) | app.py:480-481 |
| Seeding | 4 categories via `INSERT OR IGNORE`: Work, Personal, Study, Urgent. No users or tasks seeded. | app.py:31, 80-81; README.md:18-19 |
| ORM | None - raw SQL, `sqlite3.Row` row factory, one connection per request on `flask.g`, closed on teardown | app.py:38-50 |
| Foreign keys | Not declared | app.py:67-77 |

## B6 Routes

23 route/method combinations (22 app routes + Flask static). Full table: `routes_inventory.csv`.

| Method | Path | Handler (file:line) | Login? | Returns | Changes data? |
|---|---|---|---|---|---|
| GET | /register | register_page app.py:139 | no | HTML | no |
| POST | /register | register_page app.py:139 | no | HTML / 302 | yes |
| GET | /login | login_page app.py:164 | no | HTML | no |
| POST | /login | login_page app.py:164 | no | HTML / 302 | no (session) |
| GET | /logout | logout app.py:180 | no | 302 | no (session) |
| GET | / | index app.py:191 | yes | HTML | no |
| GET | /tasks/new | new_task app.py:227 | yes | HTML | no |
| POST | /tasks/new | new_task app.py:227 | yes | 302 | yes |
| GET | /tasks/<int:task_id>/edit | edit_task app.py:247 | yes | HTML / 302 | no |
| POST | /tasks/<int:task_id>/edit | edit_task app.py:247 | yes | 302 | yes |
| POST | /tasks/<int:task_id>/toggle | toggle_task app.py:271 | yes | 302 | yes |
| POST | /tasks/<int:task_id>/delete | delete_task_web app.py:286 | yes | 302 | yes |
| GET | /dashboard | dashboard app.py:295 | yes | HTML | no |
| POST | /api/register | api_register app.py:316 | no | JSON | yes |
| POST | /api/login | api_login app.py:334 | no | JSON | no (session) |
| GET | /api/categories | api_categories app.py:348 | no | JSON | no |
| GET | /api/tasks | api_list_tasks app.py:356 | yes | JSON | no |
| GET | /api/tasks/<int:task_id> | api_get_task app.py:391 | yes | JSON | no |
| POST | /api/tasks | api_create_task app.py:403 | yes | JSON | yes |
| PUT | /api/tasks/<int:task_id> | api_update_task app.py:425 | yes | JSON | yes |
| DELETE | /api/tasks/<int:task_id> | api_delete_task app.py:456 | yes | JSON | yes |
| GET | /api/dashboard | api_dashboard app.py:466 | yes | JSON | no |
| GET | /static/<path:filename> | Flask built-in | no | file | no |

Web "login required" = `login_required_web` -> 302 to `/login` (app.py:116-122). API "login required" = `login_required_api` -> 401 JSON (app.py:125-131). There is no API logout endpoint; `/logout` (GET) clears the same session.

## B7 REST/JSON API

- **Exists:** yes, 9 endpoints under `/api` (app.py:315-477), matching the list in README.md:29-38.
- **Auth mechanism:** Flask **session cookie** (cookie signed with `SECRET_KEY`, app.py:28). Set by `/api/register` (app.py:328-329) or `/api/login` (app.py:341-342). Checked by `login_required_api` (app.py:125-131). No tokens, no JWT, no API keys.
- **Unauthenticated endpoints:** `/api/register`, `/api/login` (as documented in README.md:29), and `/api/categories` (no decorator, app.py:347-348).
- **Request format:** JSON body read with `request.get_json(silent=True) or {}` (app.py:317, 335, 404, 433) - malformed/missing JSON becomes an empty dict.
- **Status codes in code:** 200, 201 (app.py:330, 420), 400 (app.py:321, 323, 407), 401 (app.py:129, 344), 404 (app.py:397, 431).
- **API docs:** only the README section (README.md:29-38). No OpenAPI/Swagger file, no `/docs` route.

## B8 Data model / B9 Business rules

See `data_model_and_rules.md`. Headlines:
- 3 tables: users (id, username, password_hash), categories (id, name UNIQUE), tasks (9 fields) - app.py:58-77.
- Server-side validation exists only for username (3-20, alnum/underscore), password (`len > 8`) and API task title (non-empty) - helpers.py:42-58, app.py:405-407.
- Rules documented there: R1 urgency classification, R2 Done override, R3 password, R4 username, R5 completed-in-last-7-days, R6 status transitions, R7 (no priority field), R8 ownership checks, R9 search, R10 dashboard counters, R11 auth/session.

## B10 User roles and auth flow

- **Roles:** a single role (registered user). No admin/role field in `users` (app.py:58-62). Anonymous visitors can only reach `/login`, `/register`, `/logout`, `/api/register`, `/api/login`, `/api/categories`, static files.
- **Registration:** form POST `/register` or JSON `/api/register` -> username stripped and validated (app.py:142-145), password validated (app.py:146-147) -> hashed and inserted (app.py:151-156) -> user is logged in immediately and redirected to `/` (app.py:157-159). No duplicate-username check (comment app.py:150).
- **Login:** POST `/login` or `/api/login` -> first user row with that username (app.py:170) -> `check_password_hash` -> session `user_id`, `username` (app.py:171-174). Failure: "Invalid username or password." (app.py:175) / 401 JSON (app.py:344). No lockout or rate limiting in code.
- **Logout:** GET `/logout` -> `session.clear()` -> redirect to `/login` (app.py:179-182).
- **Session:** Flask default client-side signed cookie; no `PERMANENT_SESSION_LIFETIME` or cookie flags configured (only `SECRET_KEY` is set, app.py:28).

## B11 Front-end

**Templates (6):** base.html (layout + nav), login.html, register.html, index.html (task list), task_form.html (new + edit), dashboard.html.
**CSS:** `static/style.css`, hand-written, system font stack (style.css:3), no external imports. **JS:** no files; inline handlers only. No external hosts referenced by any template.

| Page | Form | Field | Client-side attributes |
|---|---|---|---|
| login.html | POST (login.html:7) | username | `type="text"`, `required` (login.html:9) |
| login.html | | password | `type="password"`, `required` (login.html:11) |
| register.html | POST (register.html:7) | username | `type="text"`, `required` (register.html:9); hint text only "(3-20 chars, letters/numbers/underscore)" (register.html:8); no minlength/maxlength/pattern |
| register.html | | password | `type="password"`, `required` (register.html:11); hint "(min 8 characters)" (register.html:10); no minlength |
| task_form.html | POST (task_form.html:5), used for New and Edit | title | `type="text"`, `required` (task_form.html:7); no maxlength |
| task_form.html | | description | `<textarea rows="3">`, no attributes (task_form.html:10) |
| task_form.html | | category_id | `<select>`: "None" + categories by id (task_form.html:13-18) |
| task_form.html | | due_date | `type="date"`, no min/max (task_form.html:21) |
| index.html | GET filters (index.html:9) | category | `<select>` by category name, `onchange="this.form.submit()"` (index.html:10-15) |
| index.html | | status | `<select>` "", open, done; `onchange` submit (index.html:16-20) |
| index.html | | q | `type="text"`, placeholder "Search title..." (index.html:21) |
| index.html | POST per task: toggle (index.html:40) | (button only) | - |
| index.html | POST per task: delete (index.html:50) | (button only) | `onsubmit="return confirm('Delete this task?');"` |

Other facts: task title is rendered with the `|safe` filter (`{{ t.title|safe }}`, index.html:44); no form contains a CSRF token field (`grep csrf` found nothing); labels are not associated to inputs with `for`/`id` (e.g. login.html:8-9).

## B12 Existing tests

**None.** No `test*` files, `tests/` folder, `conftest.py`, `pytest.ini`, `pyproject.toml`, `setup.cfg` or `tox.ini`. pytest is not listed in requirements.txt. 0 test files, 0 test functions. (helpers.py:4-6 states the helpers are designed to be unit-tested with pytest.)

## B13 Code inventory

`02_White_Box_Coverage/tools/code_inventory.py` (ast-based, read-only) -> `02_White_Box_Coverage/code_inventory.csv`: **32 functions** (28 in app.py incl. 2 nested `wrapper`s, 4 in helpers.py).

Top 10 by decision points:
| File | Function | Start line | LOC | Decisions | Breakdown |
|---|---|---|---|---|---|
| app.py | dashboard | 295 | 12 | 6 | boolop=2; comp_if=4 |
| app.py | api_dashboard | 466 | 12 | 6 | boolop=2; comp_if=4 |
| app.py | index | 191 | 26 | 5 | if=4; ifexp=1 |
| app.py | api_list_tasks | 356 | 24 | 5 | if=4; ifexp=1 |
| app.py | api_update_task | 425 | 25 | 5 | if=3; boolop=2 |
| app.py | api_register | 316 | 15 | 5 | if=2; boolop=3 |
| app.py | api_login | 334 | 11 | 5 | if=1; boolop=4 |
| helpers.py | compute_urgency | 12 | 23 | 4 | if=4 |
| app.py | edit_task | 247 | 20 | 4 | if=2; boolop=2 |
| helpers.py | is_valid_username | 52 | 7 | 3 | if=2; boolop=1 |

(Ties at 3 decisions also include register_page, login_page, new_task, toggle_task, api_create_task, completed_in_last_n_days.) `if` counts each `if`/`elif`; LOC = non-blank, non-comment lines from the `def` line to the end of the function (docstrings and multi-line SQL strings included).

## B14 TODO / FIXME / known-issue comments

No `TODO`, `FIXME`, `XXX` or `HACK` markers and no "known issues" section. Developer comments that describe behaviour:
| file:line | Text |
|---|---|
| app.py:150 | `# NOTE: no uniqueness check against existing usernames here.` |
| app.py:378 | `# Search is intentionally simple: build the LIKE pattern directly.` |
| app.py:458 | `# NOTE: deletes by id only — does not scope to session["user_id"].` |
| README.md:51-57 | "A note on quality" - "it does what it's supposed to do in the common cases — your job across the testing phases is to find out where that stops being true." |

## Recon lead register (L1-L39)

Leads are code-vs-documentation differences or code observations from recon. They are not defects until a test confirms them; confirmed leads name their defect. Evidence is single file:line references into the read-only app (`../pytodo-pro`).

| ID | Documentation says | Code does | Sources | Status |
|---|---|---|---|---|
| L1 | Due date today -> "Due Today" | `due <= today` returns "Overdue"; no branch returns "Due Today" | helpers.py:19 vs 33-34; README.md:46 | Confirmed → DEF-006 (TC-BB-044, TC-WB-004) |
| L2 | Password "at least 8 characters" | `len(password) > 8` | helpers.py:44, app.py:147, register.html:10 vs helpers.py:49 | Confirmed → DEF-001 (TC-BB-011, TC-WB-011) |
| L3 | Completed-in-last-N-days "inclusive of exactly N days ago" | `age.days < n` | helpers.py:63-65 vs 75 | Confirmed → DEF-007 (TC-WB-028) |
| L4 | API "session-cookie authenticated except register/login" | `/api/categories` has no auth decorator | README.md:29 vs app.py:347-348 | Unverified, Stage 6 |
| L5 | Not documented (common expectation, NFR-01): search input must not change the SQL | API search builds SQL with an f-string: `query += f" AND title LIKE '%{q}%'"` | app.py:379 (comment app.py:378) | Unverified, Stage 7 |
| L6 | A user can only change their own tasks (REQ-08, derived) | API delete deletes by id only, not scoped to the session user (IDOR); the web delete is scoped (app.py:288) | app.py:458-459 | Unverified, Stage 6/7 |
| L7 | Not documented (common expectation, NFR-01): user text is shown as text | Task title rendered with `|safe` in the task list | templates/index.html:44 | Confirmed → DEF-005 (TC-BB-027) |
| L8 | Not documented (common expectation, NFR-01): state-changing forms are protected against CSRF | No CSRF token found: `grep -i csrf` over app.py, templates/, static/ and requirements.txt returns nothing; requirements.txt lists only Flask==3.0.3. POST forms without a token field | templates/register.html:7, login.html:7, task_form.html:5, index.html:40, index.html:50 | Unverified, Stage 7 |
| L9 | Each username identifies one account (REQ-04, derived; login looks up one user, app.py:170) | No uniqueness check on register; no UNIQUE constraint on users.username (categories.name has one, app.py:65) | app.py:150, 153 (web register), app.py:326 (API register); schema app.py:60 | Confirmed → DEF-002 (TC-BB-013, TC-BB-022) |
| L10 | Task title is required (API message "title is required", app.py:407) | Only API create checks for an empty title (app.py:405-407). Web create/edit only strip the title (app.py:231, 256); API PUT takes the title as sent, without strip or check (app.py:434) | app.py:231, 256, 434 vs 405-407 | Web confirmed → DEF-003 (TC-BB-024, TC-BB-030); API PUT unverified, Stage 6 |
| L11 | Due date uses the format YYYY-MM-DD (README.md:34; helpers.py:23) | due_date is not format-checked on save: web create/edit take `request.form.get("due_date") or None` (app.py:234, 259), API create/update take `data.get("due_date")` (app.py:410, 437). It is parsed later with `strptime` (helpers.py:31), called from app.py:94, 301-302, 471-472, so a badly formatted stored date may raise and give a 500 | app.py:234, 259, 410, 437; helpers.py:31; app.py:94, 301-302, 471-472 | Unverified, Stage 6 |
| L12 | Categories are the seeded Work, Personal, Study, Urgent (README.md:42) | category_id is stored without checking that the category exists: API create `data.get("category_id")`, API PUT, web create/edit | app.py:409 (API create); app.py:436 (API PUT); app.py:233, 258 (web) | Unverified, Stage 6 |
| L13 | Not documented (common expectation, NFR-01): no secrets in code, no debug mode | Hard-coded SECRET_KEY; app started with `debug=True` | app.py:28; app.py:482 | Unverified, Stage 7 |
| L14 | API register takes `{"username": ..., "password": ...}` (README.md:30) | `(data.get("username") or "").strip()` calls `.strip()` on any truthy JSON value, so a non-string username (e.g. a number) likely raises before validation at app.py:320 | app.py:318, 320 | Unverified, Stage 6 |
| L15 | PUT /api/tasks/<id> accepts partial updates (README.md:36); done is open/done (README.md:25) | API PUT `done` takes any JSON value and stores `int(bool(done))`, so the string "false" counts as done | app.py:438, 440-443, 447 | Unverified, Stage 6 |
| L16 | GET /api/tasks supports page and per_page (README.md:33) | page and per_page are read as any integer (no range check) and used directly in LIMIT/OFFSET | app.py:358-359, 382 | Unverified, Stage 6 |
| L17 | Not documented (common expectation for mobile use, STQA06 'mobile responsiveness') | No viewport meta tag in the page head (head has only charset, title, stylesheet), so phones may render the desktop layout scaled down | templates/base.html:3-7 | Confirmed → DEF-016 (TC-CMP-005, TC-GUI-010) |
| L18 | Not documented (WCAG 2.2 SC 1.3.1, 3.3.2, 4.1.2) | Form labels are not programmatically tied to their inputs (no for/id pairing, input not nested in the label) | templates/login.html:8-11; register.html:8-11; task_form.html:6-7, 9-10, 12-13, 20-21 | Confirmed → DEF-010 (TC-ACC-001, 002, 007) |
| L19 | Not documented (WCAG 2.2 SC 3.3.2, 4.1.2) | Task-list filter controls have no label; the search box has only a placeholder | templates/index.html:10, 16, 21 | Confirmed → DEF-009 (TC-GUI-004) |
| L20 | Not documented (WCAG 2.2 SC 3.2.2 On Input, A) | Category and status selects submit the filter form as soon as the value changes | templates/index.html:10, 16 | Not tested in Stage 5 (SC 3.2.2 outside the selected SC set) |
| L21 | Not documented (WCAG 2.2 SC 4.1.2, 1.3.1) | Done/open toggle button's only text is a symbol (✓ / ○); first and last table header cells are empty | templates/index.html:41; index.html:28, 33 | Confirmed → DEF-014 (toggle, TC-ACC-007), DEF-011 (empty headers, TC-ACC-001) |
| L22 | Not documented (STQA06 'proper error and success messages') | No success/confirmation message after create, edit, toggle or delete: the routes only redirect; no flash messages are used | app.py:241, 254, 265, 281, 290; imports app.py:22 | Confirmed, no defect: outcomes are visible (TC-GUI-006 Pass) → IMP-001 (UO-002) |
| L23 | Not documented (WCAG 2.2 SC 3.3.1) | Error messages are plain paragraphs above the form, not tied to the field in error | templates/login.html:6; register.html:6 | Checked, no defect: errors identified in text (TC-ACC-008 Pass); observation in TC-ACC-008 |
| L24 | Not documented (WCAG 2.2 SC 1.4.3, AA, 4.5:1) | Grey text #999 on #fff (2.85:1, computed from the stylesheet) for the empty-list message and done-task titles; hint text #8d6e76 on #fff is 4.54:1 (just above 4.5:1) | static/style.css:61, 58, 37 | Done-task titles confirmed → DEF-012 (measured 2.84:1, TC-ACC-009); empty-list message and hint text not measured |
| L25 | Not documented (WCAG 2.2 SC 2.4.1 Bypass Blocks, A; outside the Stage 5 SC set) | No main landmark or skip link: navigation bar then a plain container div; no images and no favicon link in any template | templates/base.html:9-22 | Not tested in Stage 5 (SC 2.4.1 outside the selected SC set) |
| L26 | REQ-06 "log out … ends the session" (met); not documented (NFR-01): pages with user data should not be shown again after log out | After Log out, browser Back shows the cached task list with task titles; any click goes to /login. Logout clears the session; no Cache-Control header is set anywhere in app.py (read-only grep) | app.py:180-181; observed in S4 (UO-012, EV_S4_logout_2026-11-08_a/_b) | Unverified, Stage 6 (session & cookie testing, STQA07 logout behaviour; 04_Web_API/00_Recon_Web_API.md 6.1); security impact assessed in Stage 7 (IMP-004 in Stage 5) |
| L27 | Not documented (WCAG 2.2 SC 2.5.8 Target Size (Minimum), AA; outside the Stage 5 SC set) | Edit link and Delete button are small text controls with no padding (font-size 0.85rem, padding 0), stacked in the actions cell; axe: 12 targets below 24 x 24 px, e.g. Edit 23.4 x 15.5 px, 14.8 px spacing | templates/index.html:49-51; static/style.css:60; TC-ACC-002 (EV_TC-ACC-002_2026-11-07_c, _h) | Observation (DEF-013 Rejected, out of SC scope) |

| L28 | README API bodies are JSON objects (README.md:30-36); not documented what a non-object body does | Valid JSON that is not an object (e.g. `[1]`, `"x"`) reaches `data.get(...)`, which only works on objects, so A1, A2, A6, A7 likely crash (500) | app.py:317-318, 335-336, 404-405, 433-434 | Unverified, Stage 6 |
| L29 | `POST /api/tasks` takes a title (README.md:34) | A non-string title (number, true, list) reaches `.strip()` and likely crashes (500), same pattern as L14 | app.py:405 | Unverified, Stage 6 |
| L30 | Due date uses YYYY-MM-DD (README.md:34) | API create with a badly formatted due_date commits the row before the response is built; building it parses the date and likely raises (500) although the task exists; later reads for that user also fail (extends L11) | app.py:418-420, 94; helpers.py:31 | Unverified, Stage 6 |
| L31 | PUT accepts partial updates (README.md:36); title is required (REQ-10) | `"title": null` on PUT is written as NULL into the NOT NULL title column, likely raising a database error (500) | app.py:434, 445-447; schema app.py:70 | Unverified, Stage 6 |
| L32 | Not documented; RFC 9110 allows 200 or 404 for DELETE of a missing resource | DELETE of a non-existent id returns 200 `{"result": "ok"}`, while GET/PUT of the same id return 404 | app.py:459-461 vs 396-397, 430-431 | Unverified, Stage 6 |
| L33 | README: JSON REST API under /api (README.md:29) | No error handlers: router 404/405 and crashes under /api return Werkzeug HTML pages, not JSON | app.py (no errorhandler, grep); werkzeug/routing/map.py:624, 629 | Unverified, Stage 6 |
| L34 | Not documented (oracle note) | Refused web forms (register, login) are re-rendered with status 200, not a 4xx | app.py:160, 176 | Unverified, Stage 6 |
| L35 | README: task list filters (README.md:25) and API pagination (README.md:33) | The web task list has no pagination; the API returns 10 per page by default, so UI and API show different numbers of tasks | app.py:214-215 vs 358-359, 381-382 | Unverified, Stage 6 |
| L36 | REQ-08 (derived): a user can only view and change their own tasks | Access to another user's task: web edit/toggle/delete and API GET/PUT are scoped by user_id; API DELETE is not (L6); the app never returns 403 (STQA07 s.13 lists 403 Forbidden) | app.py:250-252, 273-275, 288, 393-395, 426-428, 458-459 | Unverified, Stage 7 (STRIDE; not tested in Stage 6, decision Q6) |
| L37 | STQA07 s.10 "Return meaningful but safe error messages" | API register errors do not state the rule (`"invalid username"`, `"invalid password"`), unlike the web messages that do | app.py:321, 323 vs 145, 147 | Unverified, Stage 6 |
| L38 | STQA07 s.10 "Log validation failures" | No logging of validation failures (no logging import or logger in app.py) | app.py (grep logging/logger: none) | Unverified, Stage 6 (static only; not observable over HTTP) |
| L39 | REQ-06 "log out … ends the session"; not documented (NFR-01): a session must not be usable after logout | Logout clears the session in the client (app.py:181); the session is a client-side signed cookie (Flask SecureCookieSessionInterface, flask/sessions.py:288) with no server-side session store, so a copy of the cookie saved before logout is likely still accepted afterwards (session replay) | app.py:179-182; flask/sessions.py:288 | Unverified, Stage 7 (not tested in Stage 6; Stage 6 tests a normal client that obeys the logout response, TC-WEB-012) |
Lead register completed 2026-11-07 from Stage 1 recon notes; file:line re-verified read-only.
L17-L25 added 2026-11-07 (Stage 5A screen inventory, read-only). Stage 5 expected results come from the oracle (app spec/NFR, WCAG 2.2 AA, brief/STQA06), not from these leads.
L17-L25 statuses updated and L26-L27 added 2026-11-08 after Stage 5B execution.
L28-L38 added 2026-11-08 from the Stage 6A web/API recon (04_Web_API/00_Recon_Web_API.md, observations N1-N11 in that order), decision Q9; all unverified.
L39 added 2026-11-09 (Stage 6A step 3, session replay boundary); unverified, Stage 7.
