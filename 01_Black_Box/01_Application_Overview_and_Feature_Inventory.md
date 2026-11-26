# 01 — Application Overview, Requirements and Feature Inventory

**Project:** PyTodo Pro — Independent SQA Evaluation (TEB3433/TFB3433, Sept 2026)
**Stage:** 2 (Project Week 1 deliverable: application overview + feature inventory)
**Prepared by:** QA team
**Date:** 2026-11-04 | **Status:** Initial version — will be revised as testing reveals new information (see `07_Test_Management/revision_log.md`)

## 1. Application overview

PyTodo Pro is a Flask 3.0.3 web application with a SQLite database that lets a user register, log in, and manage personal tasks. Each task has a title, description, category (Work, Personal, Study, Urgent), optional due date and an open/done status. The app labels each task with an urgency level based on its due date and shows a dashboard of summary counters. Every function is available both through server-rendered web pages and through a JSON REST API under `/api` that uses a session cookie for authentication.

The application was supplied by the lecturer (folder `pytodo_pro_student`, 11 files). It is evaluated as a black box and, for selected units, as a white box. It is never modified (integrity verified with `07_Test_Management/app_baseline/verify_app_integrity.py`).

### Users

| User type | Description | Access |
|---|---|---|
| Visitor | Not logged in | Register, log in, (unexpectedly) list categories |
| Registered user | Logged in via session cookie | All task features for their own tasks |

There is no administrator role and no pre-seeded account (README.md:18-19).

### Sources of expected behaviour (test oracle)

| Priority | Source | Example |
|---|---|---|
| 1 | PyTodo Pro README.md | Urgency labels (README.md:46-47) |
| 2 | Spec docstrings in helpers.py | 'at least 8 characters' (helpers.py:44) |
| 3 | User-facing error messages in app.py | 'Password must be at least 8 characters.' (app.py:147) |
| 4 | Derived / implicit expectations | One account per username |

**Oracle rule:** when the documented spec and the code disagree, the expected result is taken from the spec. The code is what we test, not what we test against.

## 2. Requirements catalogue

Source type: *Documented* = stated in README or spec docstring; *Code message* = stated in the app's own messages; *Derived* = reasonable implicit expectation, flagged so readers know it is not written down by the app's author. "Recon lead" notes are unverified observations from code reading, **not defects**.

| Req ID | Category | Requirement (expected behaviour) | Source | Source type | Feature | Recon lead (unverified) |
|---|---|---|---|---|---|---|
| REQ-01 | Accounts | A visitor can register a new account via the web UI (/register) or POST /api/register, and is logged in afterwards. | README.md:17-18, 24, 30; logged-in-after behaviour: app.py:157-158, 328-329 | Documented + code behaviour | F-01 |  |
| REQ-02 | Accounts | Username must be 3-20 characters, letters/numbers/underscore only. | helpers.py:53 (docstring); app.py:145 (error message) | Documented (spec) | F-01 |  |
| REQ-03 | Accounts | Password must be at least 8 characters. | helpers.py:44 (docstring); app.py:147 (error message) | Documented (spec) | F-01 | Recon lead: code uses len(password) > 8 (helpers.py:49). Verify with BVA. |
| REQ-04 | Accounts | Each username identifies exactly one account (duplicate registration should be prevented). | Derived: login looks up one user by username (app.py:170) | Derived (implicit) | F-01, F-02 | Recon lead: no uniqueness check (app.py:150) and no UNIQUE constraint (app.py:60). |
| REQ-05 | Accounts | A registered user can log in with correct credentials (web /login, POST /api/login); wrong credentials are rejected. | README.md:24, 31 | Documented | F-02 |  |
| REQ-06 | Accounts | A logged-in user can log out, which ends the session. | README.md:24 | Documented | F-02 |  |
| REQ-07 | Access | Task pages and all /api endpoints except register/login require an authenticated session. | README.md:29 | Documented | F-11 | Recon lead: GET /api/categories has no login check (app.py:347-351). |
| REQ-08 | Access | A user can only view and change their own tasks. | Derived: tasks belong to user_id (README.md:43); queries are scoped to the session user | Derived (implicit) | F-06, F-11 | Recon lead: API delete is not scoped to the user (app.py:458-459). |
| REQ-09 | Tasks | A user can create a task with title, description, category and due date (web /tasks/new, POST /api/tasks). | README.md:26, 34 | Documented | F-03 |  |
| REQ-10 | Tasks | Task title is required. | app.py:406-407 (API message 'title is required'); task_form title field 'required' | Code message | F-03, F-04 | Recon lead: web create/edit and API PUT have no server-side title check. |
| REQ-11 | Tasks | Due date uses the format YYYY-MM-DD. | README.md:34; helpers.py:23 | Documented | F-03, F-04 | Recon lead: format not checked on save; parsed later (helpers.py:31). |
| REQ-12 | Tasks | A user can edit a task (web /tasks/<id>/edit); PUT /api/tasks/<id> accepts partial updates. | README.md:26, 36 | Documented | F-04 |  |
| REQ-13 | Tasks | A user can mark a task done and reopen it (status open/done); completion time is recorded when done. | README.md:25 (status open/done); README.md:43 (done, completed_at) | Documented | F-05 |  |
| REQ-14 | Tasks | A user can delete a task (web delete, DELETE /api/tasks/<id>). | README.md:37 (API); web delete: app.py:284-290 | Documented + code behaviour | F-06 |  |
| REQ-15 | Tasks | The task list can be filtered by category and status (open/done) and searched by title. | README.md:25, 33 | Documented | F-07 |  |
| REQ-16 | API | GET /api/tasks supports pagination with page and per_page. | README.md:33 | Documented | F-07 |  |
| REQ-17 | API | A single task can be retrieved by id (GET /api/tasks/<id>). | README.md:35 | Documented | F-07 |  |
| REQ-18 | Categories | Categories are seeded with Work, Personal, Study, Urgent and listed by GET /api/categories. | README.md:32, 42 | Documented | F-10 |  |
| REQ-19 | Urgency | Each task shows exactly one urgency label: No due date; Overdue (past); Due Today (today); Due Soon (1-2 days away); Upcoming (3+ days away); Done. | README.md:46-47; helpers.py:16-21 | Documented | F-08 | Recon lead: no 'Due Today' branch; due <= today returns 'Overdue' (helpers.py:33-34). |
| REQ-20 | Dashboard | Dashboard shows total, open, overdue, due soon and completed-in-last-7-days counters (web /dashboard and GET /api/dashboard). | README.md:27, 38 | Documented | F-09 |  |
| REQ-21 | Dashboard | 'Completed in last N days' includes tasks completed exactly N days ago. | helpers.py:63-65 (docstring) | Documented (spec) | F-09 | Recon lead: code uses age.days < n (helpers.py:75). |
| NFR-01 | Security | The application should resist common web threats (unauthorised access, injection, session tampering), assessed with STRIDE. | Project brief, Week 5 | Derived (brief) | F-02, F-11 | No security requirement is documented by the app; assessed against common expectations. |
| NFR-02 | Usability & Accessibility | The UI should be easy to navigate, give clear feedback and error messages, and meet basic WCAG concepts (labels, keyboard access, contrast). | Project brief, Week 3; STQA06 GUI checklist | Derived (brief) | All UI |  |
| NFR-03 | Compatibility | The app should behave consistently on the available browsers (Chrome, Safari, Firefox, Edge on macOS). | Project brief, Week 3 | Derived (brief) | All UI |  |
| NFR-04 | Performance | Busy pages/endpoints should respond acceptably under controlled simulated load. | Project brief, Week 5 | Derived (brief) | F-07, F-09 | No numeric target is documented; observation thresholds will be defined before execution. |


**Totals:** 21 functional requirements, 4 non-functional requirements.

## 3. Feature inventory

| Feature ID | Feature | What it does | Web / API entry points | Users | Requirements | Code location |
|---|---|---|---|---|---|---|
| F-01 | Registration | Create an account (username + password); user is logged in afterwards. | GET/POST /register; POST /api/register | Visitor | REQ-01, REQ-02, REQ-03, REQ-04 | app.py:138-160, 315-330; helpers.py:42-58 |
| F-02 | Login & Logout | Authenticate with username/password; end session. | GET/POST /login; GET /logout; POST /api/login | Visitor / User | REQ-04, REQ-05, REQ-06 | app.py:163-182, 333-344 |
| F-03 | Create Task | Add a task with title, description, category, due date. | GET/POST /tasks/new; POST /api/tasks | User | REQ-09, REQ-10, REQ-11 | app.py:225-242, 401-420 |
| F-04 | Edit Task | Change a task's fields (web form or partial API update). | GET/POST /tasks/<id>/edit; PUT /api/tasks/<id> | User | REQ-10, REQ-11, REQ-12 | app.py:245-266, 423-451 |
| F-05 | Complete / Reopen Task | Toggle a task between open and done; records completed_at. | POST /tasks/<id>/toggle; PUT /api/tasks/<id> (done) | User | REQ-13 | app.py:269-281, 438-447 |
| F-06 | Delete Task | Remove a task. | POST /tasks/<id>/delete; DELETE /api/tasks/<id> | User | REQ-08, REQ-14 | app.py:284-290, 454-461 |
| F-07 | View, Filter, Search & Paginate | List own tasks, filter by category/status, search by title, page through API results, get one task. | GET /; GET /api/tasks; GET /api/tasks/<id> | User | REQ-15, REQ-16, REQ-17 | app.py:189-222, 354-398 |
| F-08 | Urgency Classification | Label each task by due date (No due date / Overdue / Due Today / Due Soon / Upcoming / Done). | Shown on /, in API task JSON, used by dashboard | User | REQ-19 | helpers.py:12-39; app.py:94 |
| F-09 | Dashboard | Summary counters: total, open, overdue, due soon, completed in last 7 days. | GET /dashboard; GET /api/dashboard | User | REQ-20, REQ-21 | app.py:293-308, 464-477; helpers.py:61-75 |
| F-10 | Categories | Fixed list of categories (Work, Personal, Study, Urgent) used for tasks and filters. | GET /api/categories; category select in forms | User | REQ-18 | app.py:31, 80-81, 347-351 |
| F-11 | Access Control & Session | Login-protected pages/endpoints and per-user data isolation using a session cookie. | login_required_web / login_required_api; all task routes | Visitor / User | REQ-07, REQ-08 | app.py:116-131; app.py:28 (secret key) |


## 4. Feature-to-route coverage check

All 18 route handlers (23 method/path rows in `07_Test_Management/recon/routes_inventory.csv`) map to at least one feature (F-01 to F-11). Flask's built-in `GET /static/<path:filename>` route serves `style.css`; it is not a feature and is covered by GUI and compatibility testing.
