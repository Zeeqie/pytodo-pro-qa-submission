# PyTodo Pro - Documentation Found Inside the Supplied Package (Recon B0)

Stage 1, 2026-11-04. Searched all 11 files of `pytodo-pro/` (supplied as folder `inputs/pytodo_pro_student/`, no zip; see `../app_baseline/source_fingerprint.md`).

## Inventory of non-code documents

| File | Type | Size | Contains requirements / features / business rules / expected behaviour? |
|---|---|---|---|
| README.md | Markdown | 2,223 B, 57 lines | **Y** - the only prose document; candidate official requirements source |
| requirements.txt | pip dependency list | 13 B, 1 line | N (dependency pin only: `Flask==3.0.3`, requirements.txt:1) |

Not present: no licence file, no CHANGELOG, no `.txt`/`.pdf`/`.docx` specification or user manual, no screenshots or images, no OpenAPI/Swagger file, no `docs/` folder.

In-code specification text (not separate documents, but they state expected behaviour and are also requirement sources):
| Location | Content |
|---|---|
| app.py:1-15 | Module docstring: features list, run commands, Web UI and API base URLs |
| helpers.py:1-7 | Module docstring: helpers are framework-free and unit-testable |
| helpers.py:13-25 | `compute_urgency` spec |
| helpers.py:43-46 | `is_valid_password` spec |
| helpers.py:53 | `is_valid_username` spec |
| helpers.py:62-68 | `completed_in_last_n_days` spec |
| templates/register.html:8,10 | UI hints "(3-20 chars, letters/numbers/underscore)", "(min 8 characters)" |

## README.md summary

- **Purpose** (README.md:3-5): "A complete, ready-to-test Flask task manager — the target application for the course testing project."
- **Setup** (README.md:9-14): `python -m venv venv`, activate, `pip install -r requirements.txt`, `python app.py`.
- **Runtime behaviour** (README.md:16-19): "The app creates `pytodo_pro.db` on first run and serves at `http://127.0.0.1:5000/`. Register a new account from the web UI (or via `POST /api/register`) to get started — there is no pre-seeded login."
- **Web UI features** (README.md:23-27):
  - "`/register`, `/login`, `/logout` — account management"
  - "`/` — task list, with filters for category, status (open/done), and a title search box"
  - "`/tasks/new`, `/tasks/<id>/edit` — create and edit tasks"
  - "`/dashboard` — summary counters (total, open, overdue, due soon, completed in the last 7 days)"
- **JSON REST API** (README.md:29-38): "all under `/api`, session-cookie authenticated except register/login"; lists 9 endpoints (register, login, categories, list/create/get/update/delete tasks, dashboard). `PUT /api/tasks/<id>` — "partial updates accepted". `due_date` format "YYYY-MM-DD".
- **Data model** (README.md:40-43): users (id, username, password_hash); categories (id, name, "seeded with Work, Personal, Study, Urgent"); tasks (id, user_id, title, description, category_id, due_date, done, completed_at, created_at).
- **Task urgency rule** (README.md:45-49): "Each task is classified as one of: `No due date`, `Overdue`, `Due Today`, `Due Soon` (due within 2 days), `Upcoming`, or `Done`. The exact rules are implemented in `helpers.py`".
- **Note on quality** (README.md:51-57): app "does what it's supposed to do in the common cases — your job across the testing phases is to find out where that stops being true."

## Exact rule wording usable as requirements

| Ref | Wording | Source |
|---|---|---|
| DOC-01 | "usernames must be 3-20 characters, letters/numbers/underscore only" | helpers.py:53 |
| DOC-02 | "passwords must be at least 8 characters long" | helpers.py:44 |
| DOC-03 | "No due date supplied -> "No due date"" | helpers.py:17 |
| DOC-04 | "due date is in the past -> "Overdue"" | helpers.py:18 |
| DOC-05 | "due date is today -> "Due Today"" | helpers.py:19 |
| DOC-06 | "due date is 1-2 days away -> "Due Soon"" | helpers.py:20 |
| DOC-07 | "due date is 3+ days away -> "Upcoming"" | helpers.py:21 |
| DOC-08 | urgency "or `Done`" for completed tasks | README.md:47 |
| DOC-09 | "a task counts toward the "completed in the last N days" total if it was completed within the last N days, inclusive of exactly N days ago" | helpers.py:62-65 |
| DOC-10 | "there is no pre-seeded login" | README.md:18-19 |
| DOC-11 | categories "seeded with Work, Personal, Study, Urgent" | README.md:42 |
| DOC-12 | API "session-cookie authenticated except register/login" | README.md:29 |
| DOC-13 | `PUT /api/tasks/<id>` "partial updates accepted" | README.md:36 |
| DOC-14 | task list "filters for category, status (open/done), and a title search box" | README.md:25 |
| DOC-15 | dashboard "summary counters (total, open, overdue, due soon, completed in the last 7 days)" | README.md:27 |

## Text that reads like instructions (treated as data, not acted on)

- README.md:4-5: "**You do not need to write or modify any application code.** Your job is to test it." (consistent with our own rules; no action taken because of it)
- README.md:10: "`python -m venv venv`" - not followed literally, because it would create a new `venv/` folder inside the read-only app folder; our team's environment uses `pytodo-pro-qa/.venv` instead.
- README.md:53-57: "Treat it the way you would treat a real, working piece of software handed to a QA team ..." (no action taken)
