# Initial Defect Reports (Stage 3)

This log records 6 defects found during the Stage 3 manual black-box execution on 2026-11-05. They come from the 11 failed test cases (TC-BB-011, 013, 022, 024, 026, 027, 030, 044, 048, 049, 050), grouped into one defect per root cause. All 6 defects have status Open. The application is not modified by the QA team; these reports describe the behaviour of the unchanged app.

The same data is held in the Defects sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx).

## Summary

| ID | Title | Feature | Severity | Priority | Linked TCs |
|---|---|---|---|---|---|
| DEF-001 | Registration refuses an 8-character password although the form and the error message say "at least 8" | F-01 Registration | Moderate | Medium | TC-BB-011, TC-WB-011 (related passes: TC-BB-010, TC-BB-012) |
| DEF-002 | Registration accepts a username that already exists, and the duplicate account can never log in | F-01 Registration; F-02 Login/Logout | Major | High | TC-BB-013, TC-BB-022 |
| DEF-003 | A task title of spaces only is saved on create and on edit; on edit the original title is erased | F-03 Create; F-04 Edit | Moderate | Medium | TC-BB-024, TC-BB-030 (related pass: TC-BB-025) |
| DEF-004 | A 300-character task title widens the task list and hides the Category, Due Date, Urgency and Edit/Delete columns | F-07 View/Filter/Search (task list layout) | Moderate | Low | TC-BB-026 |
| DEF-005 | HTML typed in a task title is rendered as HTML on the task list | F-03 Create; F-07 View (task list) | Major | High | TC-BB-027 |
| DEF-006 | A task due today is labelled "Overdue" instead of "Due Today", and the dashboard counts it as overdue | F-08 Urgency; F-09 Dashboard | Major | High | TC-BB-044, TC-BB-048, TC-BB-049, TC-BB-050, TC-WB-004 (related passes: TC-BB-043, 045, 046, 047) |

## DEF-001

- **Defect ID:** DEF-001
- **Title:** Registration refuses an 8-character password although the form and the error message say "at least 8"
- **Affected Feature:** F-01 Registration
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-05
- **Preconditions:** Logged out; username qa_pw8 does not exist
- **Steps to Reproduce:** 1. Open http://127.0.0.1:5000/register 2. Enter username qa_pw8 3. Enter password Abcdefgh (8 characters) 4. Click Register
- **Expected Result:** Account created and user redirected to the task list (spec: password of at least 8 characters)
- **Actual Result:** Stays on /register with the error "Password must be at least 8 characters."; no account created (database check: qa_pw8 not stored). Boundary results: 7 characters refused (TC-BB-010, correct), 9 characters accepted (TC-BB-012), so the app actually requires more than 8.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** [EV_TC-BB-011_2026-11-05.png](evidence/EV_TC-BB-011_2026-11-05.png); [EV_DEF-001_repro_2026-11-05_a.png](evidence/EV_DEF-001_repro_2026-11-05_a.png); [EV_DEF-001_repro_2026-11-05_b.png](evidence/EV_DEF-001_repro_2026-11-05_b.png); [EV_DBCHECK_2026-11-05.txt](evidence/EV_DBCHECK_2026-11-05.txt)
- Confirmed at unit level by TC-WB-011 ([pytest_run_2026-11-06.txt](../02_White_Box_Coverage/results/pytest_run_2026-11-06.txt))
- **Status:** Open

## DEF-002

- **Defect ID:** DEF-002
- **Title:** Registration accepts a username that already exists, and the duplicate account can never log in
- **Affected Feature:** F-01 Registration; F-02 Login/Logout
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-05
- **Preconditions:** User qa_alice / Alice12345 already registered; logged out
- **Steps to Reproduce:** 1. Open /register 2. Enter username qa_alice and password Other12345 3. Click Register 4. Click Log out 5. Open /login 6. Enter qa_alice / Other12345 and click Log in
- **Expected Result:** At step 3 registration is refused with an error that the username is taken, and no second account is created
- **Actual Result:** Step 3 is accepted with no error and the user lands on My Tasks as qa_alice. The database holds qa_alice twice (ids 1 and 8). Step 6 shows "Invalid username or password.", so the second account cannot be used; Alice12345 still logs into the first account (TC-BB-016).
- **Severity:** Major
- **Priority:** High
- **Evidence:** [EV_TC-BB-013_2026-11-05.png](evidence/EV_TC-BB-013_2026-11-05.png); [EV_TC-BB-022_2026-11-05.png](evidence/EV_TC-BB-022_2026-11-05.png); [EV_DBCHECK_2026-11-05.txt](evidence/EV_DBCHECK_2026-11-05.txt)
- **Status:** Open

## DEF-003

- **Defect ID:** DEF-003
- **Title:** A task title of spaces only is saved on create and on edit; on edit the original title is erased
- **Affected Feature:** F-03 Create; F-04 Edit
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-05
- **Preconditions:** Logged in as qa_alice; for the edit case, a task "Submit STQA report v2" exists
- **Steps to Reproduce:** A (create): 1. Click + New Task 2. Enter a Title of 3 spaces 3. Click Create Task. B (edit): 1. Click Edit on "Submit STQA report v2" 2. Replace the Title with 3 spaces 3. Click Save Changes
- **Expected Result:** The change is rejected with an error asking for a title; on edit the original title is kept
- **Actual Result:** Both are saved without an error and the task appears with an empty title. In B the title "Submit STQA report v2" is lost. A completely empty title is blocked only by the browser's required-field check (TC-BB-025), not by the server.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** [EV_TC-BB-024_2026-11-05.png](evidence/EV_TC-BB-024_2026-11-05.png); [EV_TC-BB-030_2026-11-05.png](evidence/EV_TC-BB-030_2026-11-05.png)
- **Status:** Open

## DEF-004

- **Defect ID:** DEF-004
- **Title:** A 300-character task title widens the task list and hides the Category, Due Date, Urgency and Edit/Delete columns
- **Affected Feature:** F-07 View/Filter/Search (task list layout)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-05
- **Preconditions:** Logged in as qa_alice; browser at 100% zoom
- **Steps to Reproduce:** 1. Click + New Task 2. Paste a title of 300 letters A 3. Click Create Task 4. Look at My Tasks
- **Expected Result:** Task saved with all 300 characters; the list remains readable
- **Actual Result:** The 300 characters are stored (Edit form copy counted 300), but the title does not wrap: the table stretches past the window and the Category, Due Date, Urgency and Edit/Delete columns are not visible without zooming out or scrolling sideways, for every row of the list.
- **Severity:** Moderate
- **Priority:** Low
- **Evidence:** [EV_TC-BB-026_2026-11-05_a.png](evidence/EV_TC-BB-026_2026-11-05_a.png); [EV_TC-BB-026_2026-11-05_b.png](evidence/EV_TC-BB-026_2026-11-05_b.png)
- **Status:** Open

## DEF-005

- **Defect ID:** DEF-005
- **Title:** HTML typed in a task title is rendered as HTML on the task list
- **Affected Feature:** F-03 Create; F-07 View (task list)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-05
- **Preconditions:** Logged in as qa_alice
- **Steps to Reproduce:** 1. Click + New Task 2. Enter the Title: Test `<b>`bold`</b>` & co 3. Click Create Task 4. Look at the title in My Tasks
- **Expected Result:** The title is shown exactly as typed, with `<b>` and `</b>` visible as characters
- **Actual Result:** The word "bold" appears in bold type and the `<b>` and `</b>` tags are not visible, so user input is interpreted as HTML. Only a harmless formatting tag was used; script execution was not tested (planned for the security stage).
- **Severity:** Major
- **Priority:** High
- **Evidence:** [EV_TC-BB-027_2026-11-05.png](evidence/EV_TC-BB-027_2026-11-05.png)
- **Status:** Open

## DEF-006

- **Defect ID:** DEF-006
- **Title:** A task due today is labelled "Overdue" instead of "Due Today", and the dashboard counts it as overdue
- **Affected Feature:** F-08 Urgency; F-09 Dashboard
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-05
- **Preconditions:** Logged in as qa_dash; test date 2026-11-05
- **Steps to Reproduce:** 1. Click + New Task 2. Enter Title U-today and Due Date 05/11/2026 (today) 3. Click Create Task 4. Read the Urgency label 5. Click Dashboard
- **Expected Result:** Urgency "Due Today"; the dashboard Overdue count does not include this task
- **Actual Result:** Urgency "Overdue". In TC-BB-048 the label sequence was Upcoming -> Due Soon -> Overdue -> Overdue -> Done, so "Due Today" never appeared. Dashboard Overdue showed 2 instead of 1 (TC-BB-049) and 3 instead of 2 (TC-BB-050); all other dashboard counters were correct. Labels for D-1, D+1, D+2 and D+3 were correct.
- **Severity:** Major
- **Priority:** High
- **Evidence:** [EV_TC-BB-044_2026-11-05.png](evidence/EV_TC-BB-044_2026-11-05.png); [EV_TC-BB-048_2026-11-05_a.png](evidence/EV_TC-BB-048_2026-11-05_a.png) to [_e.png](evidence/EV_TC-BB-048_2026-11-05_e.png); [EV_TC-BB-049_2026-11-05.png](evidence/EV_TC-BB-049_2026-11-05.png); [EV_TC-BB-050_2026-11-05.png](evidence/EV_TC-BB-050_2026-11-05.png)
- Confirmed at unit level by TC-WB-004 ([pytest_run_2026-11-06.txt](../02_White_Box_Coverage/results/pytest_run_2026-11-06.txt))
- **Status:** Open
