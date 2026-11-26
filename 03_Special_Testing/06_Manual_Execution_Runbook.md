# Manual Execution Runbook (Stage 5B)

Step-by-step instructions for executing the 26 Stage 5 test cases (TC-GUI-001..011, TC-ACC-001..009, TC-CMP-001..006), the usability observations (UO) and the hallway test. Expected Results were written in Stage 5A, before execution, from the oracle in [01_Scope_and_Approach.md](01_Scope_and_Approach.md). The same test cases are in the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) (Status "Not Run").

## Sessions and timing

| Session | Content | Target time | Suggested sitting |
|---|---|---|---|
| S0 | Setup: extensions, start app, register qa_gui, seed tasks | 15 min | Sitting 1 |
| S1 | GUI walkthrough in Chrome: TC-GUI-001..009 | 50 min | Sitting 1 |
| S2 | Accessibility: TC-ACC-001..009 (Chrome; VoiceOver in Safari for ACC-007) | 60 min | Sitting 2 |
| S3 | Compatibility + configuration: TC-CMP-001..006, then judge TC-GUI-010, TC-GUI-011 | 50 min | Sitting 3 |
| S4 | Usability: UO walkthrough + hallway test with P1 | 35 min | Sitting 3 |

Total 210 min (~3.5 h) in 3 sittings. Sessions may run on different days: no Stage 5 Expected Result depends on the urgency label text.

## Rules for every session (Stage 3 lessons)

1. **No refresh after a submit.** Take the screenshot right after one submit; a refresh can resubmit the form.
2. **Address bar visible** in every screenshot (it proves which page is shown).
3. **Type dates day-first** (dd/mm/yyyy) in the date field. If a browser shows another field order, type in the order shown and record the order as an observation (A-3).
4. **Browser bubbles are not app messages.** "Please fill in this field." and similar come from the browser's built-in validation. Record them as such.
5. **Do not re-register existing usernames** (DEF-002 already covers duplicates). Only qa_gui is registered, once, in S0.
6. **Confirm before writing.** Only write in Actual Result what you actually saw. If you did not see it, write "not observed".
7. **One screenshot per screen per session** (shared shot, R11) can serve several passing TCs. Every Fail and every tool result gets its own shot.
8. **Tool exports** (WAVE, axe, Lighthouse full reports) go to `../tools_out/stage5/` (outside the repo, never committed). The repo gets screenshots and counts only.
9. **Existing defects:** a long title breaking the layout is DEF-004; HTML in a title is DEF-005; "Due Today" shown as "Overdue" is DEF-006. Link them; do not log them again. No seed or test title is long or contains HTML.

## Evidence naming (README exception R11)

- Shared screen shots: `EV_S<session>_<screen>_<YYYY-MM-DD>.png`, screen = register, login, tasks, new, edit, dashboard, logout. Example: `EV_S1_tasks_2026-11-08.png`.
- Per-TC shots (every Fail, every tool result): `EV_<TC-ID>_<YYYY-MM-DD>_a.png`, then `_b`, `_c`, ...
- Save into `03_Special_Testing/evidence/`. `<date>` is the date of the session in which the shot is taken.

## Start, stop and check the app

From the workspace root `STQA_Project/` (as in the root README):

```bash
cd pytodo-pro
PYTHONDONTWRITEBYTECODE=1 ../pytodo-pro-qa/.venv/bin/python -B app.py
# open http://127.0.0.1:5000/ ; stop with Ctrl+C in this terminal
```

If it was started in the background: `lsof -nP -iTCP:5000 -sTCP:LISTEN`, then `kill -TERM <pids>` (debug mode runs 2 processes).

**End of every session** (after stopping the app), from the workspace root:

```bash
python3 -B pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify
```

It must show MODIFIED 0, DELETED 0, and NEW only `pytodo_pro.db` and `__pycache__/helpers.cpython-312.pyc`.

---

## S0 – Setup (15 min)

1. In Chrome, install the **WAVE Evaluation Tool** and **axe DevTools – Web Accessibility Testing** extensions from the Chrome Web Store. Open `chrome://extensions` and write down both version numbers.
2. Read the browser versions: Chrome, Safari, Firefox, Edge (About dialog of each). Environment record values from 2026-11-04: Chrome 156.0.8078.80, Safari 26.5, Firefox 159.0.1, Edge 156.0.4314.58. Browsers auto-update, so record the versions seen today.
3. Start the app (commands above). Chrome window at desktop size, zoom 100% (Cmd+0).
4. Open /register, register **qa_gui / Gui1234567** (10 characters, because of DEF-001). Screenshot right after: `EV_S0_register_<D>.png`.
5. Create the seed tasks via + New Task. D = today's date (the seeding day). Type dates day-first.

| Title | Category | Due date | Then |
|---|---|---|---|
| Seed overdue | Work | D-2 | – |
| Seed due today | Urgent | D | – |
| Seed due soon | Study | D+1 | – |
| Seed upcoming | Personal | D+5 | – |
| Seed no date | Work | (empty) | – |
| Seed done | Work | D+2 | mark done with the round toggle button |

These cover the urgency states named in the app (helpers.py:16-21 docstring; README.md:46-47) plus one completed task, one without a due date and four categories.

6. Screenshot the task list: `EV_S0_tasks_<D>.png`.

**Evidence to send (S0):** `EV_S0_register_<D>.png`, `EV_S0_tasks_<D>.png`; facts: seeding date D, WAVE version, axe DevTools version, the four browser versions, integrity check output.

---

## S1 – GUI walkthrough in Chrome (50 min)

Walk through each screen once, in this order: Register (logged out), Login, Task list, New task, Edit task, Dashboard, Log out. On each screen check all of TC-GUI-001..009 at the same time and take one shared shot per screen (`EV_S1_<screen>_<date>.png`).

#### TC-GUI-001 – Forms work on every screen

- **Objective:** Every form accepts input, enforces its required fields and performs its action on one submit
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** Register: username ab, password Valid12345 (invalid username, so no account is created). Login: qa_gui / wrong password Wrong12345, then qa_gui / Gui1234567. New task: title 'S1 form task', category Study, due date D+3 typed day-first. Edit: title changed to 'S1 form task edited'. Filter: category Study, search 'S1'.

Steps:

1. Log out. Open /register, enter the register data, click Register once; screenshot right after the result.
2. Open /login, submit the wrong password once; screenshot. Then log in with Gui1234567.
3. On the task list click + New Task, fill the new-task data, click Create Task once; screenshot the task list.
4. Click Edit on 'S1 form task', change the title, click Save Changes once; screenshot.
5. On the task list choose category Study, type S1 in the search box, click Filter; screenshot.

**Expected (with source):** On each screen the form submits once and does what the app documents: register refuses the invalid username with an error and creates no account; login rejects the wrong password and accepts the correct one (README.md:24; REQ-01, REQ-02, REQ-05); create and edit save the task and return to the list (README.md:26; REQ-09, REQ-12); filter + search show only matching tasks (README.md:25; REQ-15). Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02; Brief W3: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency."

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png. Every Fail gets its own `EV_TC-GUI-001_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-002 – Buttons are clickable and do what their label says

- **Objective:** Every button responds to one click with the action its label names
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** Seed task 'Seed upcoming' (toggle twice); task 'S1 form task edited' (delete).

Steps:

1. During the S1 walkthrough click each button once: Register, Log in, Filter, Create Task, Save Changes, the round toggle button on 'Seed upcoming' (twice: done, then open again).
2. Click Delete on 'S1 form task edited', choose Cancel in the confirm dialog; screenshot. Click Delete again and choose OK; screenshot the list.
3. Note any button that needs two clicks, does nothing, or does something else than its label.

**Expected (with source):** Each button reacts to one click: Register/Log in submit (README.md:24), Filter applies the filter (README.md:25), Create Task/Save Changes save (README.md:26), the toggle marks the task done and back to open (README.md:25, 43; REQ-13), Delete asks for confirmation, Cancel keeps the task and OK removes it (REQ-14). Screens covered: Register, Login, Task list, New task, Edit task. Sources: NFR-02; Brief W3: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency."; STQA06, UI test checklist: "All buttons clickable"

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png; EV_TC-GUI-002_<date>_a.png (delete confirm dialog). Every Fail gets its own `EV_TC-GUI-002_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-003 – Links go to the correct page

- **Objective:** Every link opens the page its text names
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** -

Steps:

1. Logged out: on /login click Register; on /register click Log in; click the PyTodo Pro brand.
2. Logged in: click PyTodo Pro brand, Tasks, Dashboard, + New Task, Edit (on a seed task), Cancel (on the new and edit forms), Log out.
3. For each click read the address bar and the page heading.

**Expected (with source):** Each link opens the page it names: Register -> /register, Log in -> /login, Tasks and the brand -> task list, Dashboard -> /dashboard, + New Task -> /tasks/new, Edit -> /tasks/<id>/edit, Cancel -> task list, Log out -> logged out (README.md:24-27). No link leads to an error page. Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02; Brief W3: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency."

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png; EV_S1_dashboard_<date>.png; EV_S1_logout_<date>.png. Every Fail gets its own `EV_TC-GUI-003_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-004 – Every field has a visible, clear label

- **Objective:** Every input, select and textarea has a visible text label that says what to enter
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** -

Steps:

1. On Register, Login, New task and Edit task read the label next to each field.
2. On the task list check the category select, the status select and the search box.
3. List any field whose purpose is not clear from visible text alone (a placeholder that disappears while typing does not count as a label).

**Expected (with source):** Every field on every screen has a visible text label or instruction that identifies what to enter (WCAG 2.2 SC 3.3.2 Labels or Instructions, A; NFR-02 'labels'). Screens covered: Register, Login, Task list, New task, Edit task. Programmatic label association is checked in TC-ACC-007. Sources: NFR-02; WCAG 2.2 SC 3.3.2 (A); Brief W3: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency."

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png. Every Fail gets its own `EV_TC-GUI-004_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-005 – Navigation: every screen reachable, log out reachable, a way back

- **Objective:** Every screen can be reached by clicking (no typed URLs), Log out is reachable from every logged-in screen, and every screen has a way back to the task list
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** -

Steps:

1. Starting at /login, reach every screen only by clicking: Register, Login, Task list, New task, Edit task, Dashboard.
2. On each logged-in screen check that Log out is visible and works (use it once, from the dashboard).
3. From New task, Edit task and Dashboard return to the task list without the browser Back button.

**Expected (with source):** Every screen listed in the app README (README.md:24-27) is reachable by clicking; Log out is available on every logged-in screen (README.md:24); New task, Edit task and Dashboard each offer a way back to the task list. Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02 'easy to navigate'; Brief W3: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency."

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png; EV_S1_dashboard_<date>.png; EV_S1_logout_<date>.png. Every Fail gets its own `EV_TC-GUI-005_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-006 – Proper error and success messages

- **Objective:** Every rejected input gives an error message that says what went wrong and how to fix it, and the outcome of every successful action is clearly visible
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** Register: ab / Valid12345; then qa_gui5 / short1 (6 chars). Login: qa_gui / Wrong12345. Success actions: log in, create, edit, toggle, delete, log out (from TC-GUI-001/002).

Steps:

1. Register with ab / Valid12345; screenshot the message. Register with qa_gui5 / short1; screenshot the message (no account is created by either).
2. Log in with the wrong password; screenshot the message.
3. For create, edit, complete/reopen and delete (done in TC-GUI-001/002) note how the outcome is shown: a message, a visible change on the page, or nothing visible.
4. Browser bubbles such as 'Please fill in this field.' are the browser's, not the app's: record them separately.

**Expected (with source):** (a) Errors: every rejected input gives an error message that says what went wrong and how to fix it: register with an invalid username (documented text app.py:145), register with a short password (app.py:147), log in with a wrong password (app.py:175) (STQA06, UI test checklist: "Proper error messages"; WCAG 2.2 SC 3.3.1 Error Identification, A). (b) Success feedback: after create, edit, complete/reopen and delete the user can clearly see the outcome, either by a message or by a visible change on the page (NFR-02 "clear feedback"). Judging rule: Fail only if (a) fails or the outcome of an action is not visible. A missing success message where the outcome is visible is recorded as an IMP recommendation, not a Fail. Screens covered: Register, Login, New task, Edit task, Task list. Sources: NFR-02; Brief W3: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency."; STQA06, UI test checklist: "Proper error messages"; WCAG 2.2 SC 3.3.1 (A)

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_logout_<date>.png; EV_TC-GUI-006_<date>_a.png (register errors); EV_TC-GUI-006_<date>_b.png (login error). Every Fail gets its own `EV_TC-GUI-006_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-007 – Visual consistency, including consistent fonts

- **Objective:** All screens share one look: navigation bar, font family and sizes, headings, buttons, colours, spacing
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** -

Steps:

1. Using the shared S1 screenshots, compare the screens side by side.
2. Check font family and size of headings, labels, body text and buttons; button shape and colour; nav bar; page margins.
3. Use DevTools > Elements > Computed (font-family) on one heading, one label and one button per screen if unsure.

**Expected (with source):** Fonts, heading styles, button styles, colours and the navigation bar are the same on every screen; no element uses a different font family or a style that does not match the rest. Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02; Brief W3: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency." ('visual consistency'); STQA06, UI test checklist: "Consistent fonts"

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png; EV_S1_dashboard_<date>.png; EV_S1_logout_<date>.png. Every Fail gets its own `EV_TC-GUI-007_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-008 – No spelling errors

- **Objective:** All visible text is spelled correctly
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** -

Steps:

1. Read every heading, label, hint, button, link, message, empty-list text, table header, dashboard label and the delete confirm dialog on every screen.
2. Write down each suspected misspelling with the screen and the exact text.

**Expected (with source):** No spelling errors in any visible text. Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out (plus the delete confirm dialog). Sources: NFR-02; STQA06, UI test checklist: "No spelling errors"

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png; EV_S1_dashboard_<date>.png; EV_S1_logout_<date>.png; EV_TC-GUI-002_<date>_a.png (confirm dialog). Every Fail gets its own `EV_TC-GUI-008_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-GUI-009 – No broken images

- **Objective:** No screen shows a broken or missing image
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible
- **Test data:** -

Steps:

1. Open DevTools > Network (Img + Other filters), reload each screen once (not after a form submit), and look for failed requests (status 4xx/5xx).
2. Look at each screen for broken-image icons or empty image boxes.
3. Record a failed favicon request separately: it is not shown in the page.

**Expected (with source):** No broken-image icon or missing image on any screen, and no failed image request for page content. If a screen has no images, record 'no images present' for that screen; this counts as Pass for that screen. Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02; STQA06, UI test checklist: "No broken images"

**Evidence (R11):** EV_S1_register_<date>.png; EV_S1_login_<date>.png; EV_S1_tasks_<date>.png; EV_S1_new_<date>.png; EV_S1_edit_<date>.png; EV_S1_dashboard_<date>.png; EV_S1_logout_<date>.png; EV_TC-GUI-009_<date>_a.png (Network panel). Every Fail gets its own `EV_TC-GUI-009_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

**Evidence to send (S1):** `EV_S1_register/login/tasks/new/edit/dashboard/logout_<date>.png`; `EV_TC-GUI-002_<date>_a.png`; `EV_TC-GUI-006_<date>_a.png`, `_b.png`; `EV_TC-GUI-009_<date>_a.png`; one own shot per failure. Facts: per TC Pass/Fail with what you saw; the exact text of every message; any misspelling (screen + text); integrity check output.

---

## S2 – Accessibility (60 min)

Chrome, desktop window, 100% zoom (except the zoom step of TC-ACC-009). VoiceOver in Safari for TC-ACC-007 only. Severity rule for any failure: [05_Accessibility_Review.md](05_Accessibility_Review.md) (R10).

#### TC-ACC-001 – WAVE scan (incl. SC 1.1.1 Non-text Content)

- **Objective:** Automated WAVE check of every screen; confirm each reported error against its WCAG criterion
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0)
- **Test data:** Seed tasks visible on the task list

Steps:

1. On each screen click the WAVE icon; record Errors, Contrast Errors and Alerts counts.
2. Screenshot the WAVE summary per screen; export/save details to ../tools_out/stage5/ (not committed).
3. For each error, open the item and note the WCAG criterion it names; check it manually before treating it as a failure.
4. Optional: run Lighthouse > Accessibility on the task list and record the score in the notes (no pass mark).

**Expected (with source):** 0 WAVE errors and 0 contrast errors on each screen; every non-text element (icons, symbols used as controls) has a text alternative (WCAG 2.2 SC 1.1.1 Non-text Content, A). Alerts are recorded but are not failures by themselves. If a screen has no images, record 'no images present' for that screen; this counts as Pass for that screen. Sources: NFR-02; WCAG 2.2 AA (A-2); Brief W3: "Conduct a basic accessibility review using WCAG concepts introduced in class."

**Evidence (R11):** EV_TC-ACC-001_<date>_a.png ... _f.png (one WAVE summary per screen). Every Fail gets its own `EV_TC-ACC-001_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-002 – axe DevTools scan

- **Objective:** Automated axe check of every screen against WCAG 2.2 A/AA rules
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0)
- **Test data:** -

Steps:

1. DevTools > axe DevTools > Scan all of my page, on each screen.
2. Record the number of issues by impact (critical, serious, moderate, minor) and 'needs review'.
3. Screenshot the summary per screen; save the export to ../tools_out/stage5/ (not committed).

**Expected (with source):** 0 axe issues on each screen for the WCAG 2.2 Level A and AA rules; items marked 'needs review' are recorded and checked manually. Sources: NFR-02; WCAG 2.2 AA (A-2); Brief W3: "Conduct a basic accessibility review using WCAG concepts introduced in class."

**Evidence (R11):** EV_TC-ACC-002_<date>_a.png ... _f.png (one axe summary per screen). Every Fail gets its own `EV_TC-ACC-002_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-003 – Keyboard operability and no keyboard trap (SC 2.1.1, 2.1.2)

- **Objective:** Every function can be used with the keyboard alone and focus is never trapped
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0); mouse/trackpad not used during the test
- **Test data:** New task by keyboard: title 'S2 keyboard task', category Work, due date D+4; then toggle it done and open, then delete it

Steps:

1. Log out. Using only Tab, Shift+Tab, Enter, Space and arrow keys: log in, open + New Task, create the data task, open Edit and Cancel, toggle the task done and back, delete it (confirm dialog by keyboard), use the filters and search, open Dashboard, log out.
2. On every screen Tab forward through all controls and back with Shift+Tab; note any control that cannot be reached or used, and any place where focus gets stuck.
3. Screenshot any control that cannot be reached or operated (own shot per failure).

**Expected (with source):** Every control and function on every screen is operable with the keyboard (WCAG 2.2 SC 2.1.1 Keyboard, A) and focus can always be moved away with the keyboard (SC 2.1.2 No Keyboard Trap, A). Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02 'keyboard access'; WCAG 2.2 SC 2.1.1 (A), 2.1.2 (A)

**Evidence (R11):** EV_S2_register_<date>.png; EV_S2_login_<date>.png; EV_S2_tasks_<date>.png; EV_S2_new_<date>.png; EV_S2_edit_<date>.png; EV_S2_dashboard_<date>.png; EV_S2_logout_<date>.png; EV_TC-ACC-003_<date>_a.png per failure. Every Fail gets its own `EV_TC-ACC-003_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-004 – Focus order (SC 2.4.3)

- **Objective:** Tab order follows the meaningful visual order
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0)
- **Test data:** -

Steps:

1. On each screen press Tab from the top of the page and write down the order in which elements receive focus.
2. Compare with the visual reading order (navigation, heading area, fields top to bottom, submit; task rows left to right).

**Expected (with source):** On every screen focus moves in an order that preserves meaning and operability: navigation, then page controls, then form fields in visual order, then the submit button; within a task row from left to right (WCAG 2.2 SC 2.4.3 Focus Order, A). Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02; WCAG 2.2 SC 2.4.3 (A)

**Evidence (R11):** EV_S2_register_<date>.png; EV_S2_login_<date>.png; EV_S2_tasks_<date>.png; EV_S2_new_<date>.png; EV_S2_edit_<date>.png; EV_S2_dashboard_<date>.png; EV_S2_logout_<date>.png. Every Fail gets its own `EV_TC-ACC-004_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-005 – Focus visible (SC 2.4.7)

- **Objective:** The focused element is always visibly marked
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0)
- **Test data:** -

Steps:

1. While tabbing in TC-ACC-004, check that each focused link, button, field and select shows a visible focus indicator.
2. Screenshot one focused element per screen (shared shot) and any element without a visible focus indicator (own shot).

**Expected (with source):** Every keyboard-focusable element on every screen shows a visible focus indicator (WCAG 2.2 SC 2.4.7 Focus Visible, AA). Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02; WCAG 2.2 SC 2.4.7 (AA)

**Evidence (R11):** EV_S2_register_<date>.png; EV_S2_login_<date>.png; EV_S2_tasks_<date>.png; EV_S2_new_<date>.png; EV_S2_edit_<date>.png; EV_S2_dashboard_<date>.png; EV_S2_logout_<date>.png; EV_TC-ACC-005_<date>_a.png per failure. Every Fail gets its own `EV_TC-ACC-005_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-006 – Page titled and language of page (SC 2.4.2, 3.1.1)

- **Objective:** Each screen has a descriptive title and the page language is set
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0)
- **Test data:** -

Steps:

1. On each screen hover the browser tab and write down the title.
2. DevTools > Elements: read the lang attribute of the html element on each screen.

**Expected (with source):** Each screen has a title that describes its topic or purpose and differs between screens (WCAG 2.2 SC 2.4.2 Page Titled, A); the page language is programmatically set to English, the language of the content (SC 3.1.1 Language of Page, A). Sources: NFR-02; WCAG 2.2 SC 2.4.2 (A), 3.1.1 (A)

**Evidence (R11):** EV_TC-ACC-006_<date>_a.png (titles); EV_TC-ACC-006_<date>_b.png (lang). Every Fail gets its own `EV_TC-ACC-006_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-007 – Labels, info and relationships, name-role-value (SC 1.3.1, 3.3.2, 4.1.2) incl. VoiceOver

- **Objective:** Every control exposes a name and role that match its visible label and purpose
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0); Safari 26 with VoiceOver (Cmd+F5) for step 3
- **Test data:** -

Steps:

1. Chrome: DevTools > Elements > Accessibility pane; for each field, select, button and link on each screen record the Computed name and Role.
2. Check that the table on the task list exposes column headers and that the toggle button has a name that says what it does.
3. Safari + VoiceOver (Cmd+F5): on Login, New task and Task list move with VO+Right arrow / Tab and note what VoiceOver says for each field and button. Turn VoiceOver off (Cmd+F5).

**Expected (with source):** Each form control has an accessible name that matches its visible label, and the label is programmatically linked to the control (WCAG 2.2 SC 1.3.1 Info and Relationships, A; SC 3.3.2 Labels or Instructions, A); every button, link and control exposes a name and role that describe its purpose (SC 4.1.2 Name, Role, Value, A); VoiceOver announces the label when each field receives focus and the purpose of each button. Sources: NFR-02 'labels'; WCAG 2.2 SC 1.3.1, 3.3.2, 4.1.2 (A)

**Evidence (R11):** EV_TC-ACC-007_<date>_a.png (Accessibility pane, a field); EV_TC-ACC-007_<date>_b.png (toggle button); EV_TC-ACC-007_<date>_c.png (VoiceOver caption panel). Every Fail gets its own `EV_TC-ACC-007_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-008 – Error identification (SC 3.3.1)

- **Objective:** Input errors are identified and described in text
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0)
- **Test data:** Register: ab / Valid12345; login: qa_gui / Wrong12345; new task: empty title

Steps:

1. Submit each error case once and screenshot the result immediately.
2. For each, note which field is identified as in error and the text that describes the error, and whether it comes from the app or from the browser's built-in validation.

**Expected (with source):** For each detected input error the item in error is identified and the error is described to the user in text (WCAG 2.2 SC 3.3.1 Error Identification, A). The record states whether identification came from the app message or the browser's built-in validation. Sources: NFR-02 'clear ... error messages'; WCAG 2.2 SC 3.3.1 (A)

**Evidence (R11):** EV_TC-ACC-008_<date>_a.png (register); _b.png (login); _c.png (empty title). Every Fail gets its own `EV_TC-ACC-008_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

#### TC-ACC-009 – Contrast, resize text and reflow (SC 1.4.3, 1.4.4, 1.4.10)

- **Objective:** Text has enough contrast, pages still work at 200% zoom, and content reflows at 400% zoom
- **Preconditions:** S0 done: qa_gui (password Gui1234567) logged in with the seed tasks; app at http://127.0.0.1:5000; Chrome 156, desktop window, 100% zoom (A-3); address bar visible; WAVE and axe DevTools extensions installed (versions recorded in S0); seed tasks include one done task
- **Test data:** Chrome zoom 200% (Cmd+= five times from 100%: 110, 125, 150, 175, 200); then Chrome window 1280 px wide at 400% zoom (Cmd+= three more times: 250, 300, 400), which gives a 320 CSS px wide viewport

Steps:

1. Using WAVE contrast results and DevTools colour picker (contrast ratio), check normal text on every screen, including hints, muted text, badges, done-task titles and the empty-list message.
2. Set Chrome zoom to 200%. On every screen check that all text and controls are visible, nothing overlaps or is cut off, and the screen still works (log in, create, edit, filter).
3. Make the Chrome window 1280 px wide (check with DevTools > Console: window.outerWidth, or a window-size tool) and set zoom to 400%. On every screen check that content reflows into one column, the page does not scroll sideways (data tables excepted), and no content or function is lost.
4. Reset zoom to 100% (Cmd+0).

**Expected (with source):** Normal text has a contrast ratio of at least 4.5:1 and large text at least 3:1 (WCAG 2.2 SC 1.4.3 Contrast (Minimum), AA; STQA06, WCAG: "at least 4.5:1 for normal text"); at 200% zoom all content and functions remain available without loss (SC 1.4.4 Resize Text, AA); with the window 1280 px wide at 400% zoom the content reflows into one column with no horizontal scrolling (data tables excepted) and no content or functionality is lost (SC 1.4.10 Reflow, AA). Screens covered: Register, Login, Task list, New task, Edit task, Dashboard. Sources: NFR-02 'contrast'; WCAG 2.2 SC 1.4.3, 1.4.4, 1.4.10 (AA)

**Evidence (R11):** EV_TC-ACC-009_<date>_a.png (each contrast failure); EV_TC-ACC-009_<date>_b.png ... (each screen at 200%, then at 400%). Every Fail gets its own `EV_TC-ACC-009_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

**Evidence to send (S2):** `EV_S2_<screen>_<date>.png` (one per screen, with a focused element visible); `EV_TC-ACC-001_<date>_a..f.png`; `EV_TC-ACC-002_<date>_a..f.png`; `EV_TC-ACC-006_<date>_a/b.png`; `EV_TC-ACC-007_<date>_a/b/c.png`; `EV_TC-ACC-008_<date>_a/b/c.png`; `EV_TC-ACC-009_<date>_*.png`; one own shot per failure. Facts: WAVE errors / contrast errors / alerts per screen; axe issues by impact per screen; optional Lighthouse score; tab order per screen; page titles; lang value; VoiceOver announcements (quote them); contrast ratios measured; integrity check output.

---

## S3 – Compatibility and configuration (50 min)

Run TC-CMP-001 (Chrome, baseline) first, then Safari, Firefox and Edge, then the two responsive runs. Use the browser-tagged titles so each browser's task is easy to find. Then judge TC-GUI-010 and TC-GUI-011 from the evidence already collected.

#### TC-CMP-001 – Chrome: 7-step sanity flow

- **Objective:** The main user flow works in Chrome 156 (baseline, A-3); this run is the baseline for the other browsers
- **Preconditions:** S0 done; app running; qa_gui logged out at the start of each browser run; browser window at 100% zoom; Chrome version read from About Chrome on the day
- **Test data:** Title 'CMP Chrome task'; category Work, then Personal; due date D+10 typed day-first; filter Work + Open + 'Seed'

Steps:

1. Log in as qa_gui / Gui1234567
2. Create a task: title 'CMP Chrome task', category Work, due date D+10 typed day-first (dd/mm/yyyy)
3. Edit it: title 'CMP Chrome task edited', category Personal; Save Changes
4. Mark it done with the round toggle button, then mark it open again
5. Delete it (confirm OK)
6. Filter: category Work, status Open, search 'Seed'
7. Open Dashboard, then Log out

**Expected (with source):** Every step works as in the baseline (TC-CMP-001) and as documented: 1 log in lands on the task list (README.md:24; REQ-05); 2 the task is saved with the entered title, category and the same calendar date (README.md:26; REQ-09); 3 changes are saved (REQ-12); 4 the task shows as done, then as open again (README.md:25, 43; REQ-13); 5 the task is removed after confirmation (REQ-14); 6 only open Work tasks whose title contains 'Seed' are listed (README.md:25; REQ-15); 7 the dashboard shows its five counters, with Total equal to the rows in the unfiltered task list and Open equal to the rows not done (README.md:27; REQ-20), and Log out ends the session (REQ-06). A difference only in how native widgets look (e.g. the date picker) is an observation, not a failure (A-3). Fail if any step fails; Actual names the failing step. Sources: NFR-03; Brief W3: "Test selected browser/configuration combinations available to the group."; STQA06, Compatibility: "Sanity Testing" performed first; differences judged against the "Baseline Configuration" (STQA06, Configuration)

**Evidence (R11):** EV_TC-CMP-001_<date>_a.png (task list after step 2); _b.png (after step 6); _c.png (dashboard). Every Fail gets its own `EV_TC-CMP-001_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-03; Risk: R-12.

#### TC-CMP-002 – Safari: 7-step sanity flow

- **Objective:** The main user flow works in Safari 26.5 as it does in the Chrome baseline
- **Preconditions:** S0 done; app running; qa_gui logged out at the start of each browser run; browser window at 100% zoom; Safari version read from About Safari on the day
- **Test data:** Title 'CMP Safari task'; category Work, then Personal; due date D+10 typed day-first; filter Work + Open + 'Seed'

Steps:

1. Log in as qa_gui / Gui1234567
2. Create a task: title 'CMP Safari task', category Work, due date D+10 typed day-first (dd/mm/yyyy)
3. Edit it: title 'CMP Safari task edited', category Personal; Save Changes
4. Mark it done with the round toggle button, then mark it open again
5. Delete it (confirm OK)
6. Filter: category Work, status Open, search 'Seed'
7. Open Dashboard, then Log out

**Expected (with source):** Every step works as in the baseline (TC-CMP-001) and as documented: 1 log in lands on the task list (README.md:24; REQ-05); 2 the task is saved with the entered title, category and the same calendar date (README.md:26; REQ-09); 3 changes are saved (REQ-12); 4 the task shows as done, then as open again (README.md:25, 43; REQ-13); 5 the task is removed after confirmation (REQ-14); 6 only open Work tasks whose title contains 'Seed' are listed (README.md:25; REQ-15); 7 the dashboard shows its five counters, with Total equal to the rows in the unfiltered task list and Open equal to the rows not done (README.md:27; REQ-20), and Log out ends the session (REQ-06). A difference only in how native widgets look (e.g. the date picker) is an observation, not a failure (A-3). Fail if any step fails; Actual names the failing step. Sources: NFR-03; Brief W3: "Test selected browser/configuration combinations available to the group."; STQA06, Compatibility: "Sanity Testing" performed first; differences judged against the "Baseline Configuration" (STQA06, Configuration)

**Evidence (R11):** EV_TC-CMP-002_<date>_a.png (task list after step 2); _b.png (after step 6); _c.png (dashboard). Every Fail gets its own `EV_TC-CMP-002_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-03; Risk: R-12.

#### TC-CMP-003 – Firefox: 7-step sanity flow

- **Objective:** The main user flow works in Firefox 159 as it does in the Chrome baseline
- **Preconditions:** S0 done; app running; qa_gui logged out at the start of each browser run; browser window at 100% zoom; Firefox version read from About Firefox on the day
- **Test data:** Title 'CMP Firefox task'; category Work, then Personal; due date D+10 typed day-first; filter Work + Open + 'Seed'

Steps:

1. Log in as qa_gui / Gui1234567
2. Create a task: title 'CMP Firefox task', category Work, due date D+10 typed day-first (dd/mm/yyyy)
3. Edit it: title 'CMP Firefox task edited', category Personal; Save Changes
4. Mark it done with the round toggle button, then mark it open again
5. Delete it (confirm OK)
6. Filter: category Work, status Open, search 'Seed'
7. Open Dashboard, then Log out

**Expected (with source):** Every step works as in the baseline (TC-CMP-001) and as documented: 1 log in lands on the task list (README.md:24; REQ-05); 2 the task is saved with the entered title, category and the same calendar date (README.md:26; REQ-09); 3 changes are saved (REQ-12); 4 the task shows as done, then as open again (README.md:25, 43; REQ-13); 5 the task is removed after confirmation (REQ-14); 6 only open Work tasks whose title contains 'Seed' are listed (README.md:25; REQ-15); 7 the dashboard shows its five counters, with Total equal to the rows in the unfiltered task list and Open equal to the rows not done (README.md:27; REQ-20), and Log out ends the session (REQ-06). A difference only in how native widgets look (e.g. the date picker) is an observation, not a failure (A-3). Fail if any step fails; Actual names the failing step. Sources: NFR-03; Brief W3: "Test selected browser/configuration combinations available to the group."; STQA06, Compatibility: "Sanity Testing" performed first; differences judged against the "Baseline Configuration" (STQA06, Configuration)

**Evidence (R11):** EV_TC-CMP-003_<date>_a.png (task list after step 2); _b.png (after step 6); _c.png (dashboard). Every Fail gets its own `EV_TC-CMP-003_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-03; Risk: R-12.

#### TC-CMP-004 – Edge: 7-step sanity flow

- **Objective:** The main user flow works in Edge 156 as it does in the Chrome baseline
- **Preconditions:** S0 done; app running; qa_gui logged out at the start of each browser run; browser window at 100% zoom; Edge version read from About Edge on the day
- **Test data:** Title 'CMP Edge task'; category Work, then Personal; due date D+10 typed day-first; filter Work + Open + 'Seed'

Steps:

1. Log in as qa_gui / Gui1234567
2. Create a task: title 'CMP Edge task', category Work, due date D+10 typed day-first (dd/mm/yyyy)
3. Edit it: title 'CMP Edge task edited', category Personal; Save Changes
4. Mark it done with the round toggle button, then mark it open again
5. Delete it (confirm OK)
6. Filter: category Work, status Open, search 'Seed'
7. Open Dashboard, then Log out

**Expected (with source):** Every step works as in the baseline (TC-CMP-001) and as documented: 1 log in lands on the task list (README.md:24; REQ-05); 2 the task is saved with the entered title, category and the same calendar date (README.md:26; REQ-09); 3 changes are saved (REQ-12); 4 the task shows as done, then as open again (README.md:25, 43; REQ-13); 5 the task is removed after confirmation (REQ-14); 6 only open Work tasks whose title contains 'Seed' are listed (README.md:25; REQ-15); 7 the dashboard shows its five counters, with Total equal to the rows in the unfiltered task list and Open equal to the rows not done (README.md:27; REQ-20), and Log out ends the session (REQ-06). A difference only in how native widgets look (e.g. the date picker) is an observation, not a failure (A-3). Fail if any step fails; Actual names the failing step. Sources: NFR-03; Brief W3: "Test selected browser/configuration combinations available to the group."; STQA06, Compatibility: "Sanity Testing" performed first; differences judged against the "Baseline Configuration" (STQA06, Configuration)

**Evidence (R11):** EV_TC-CMP-004_<date>_a.png (task list after step 2); _b.png (after step 6); _c.png (dashboard). Every Fail gets its own `EV_TC-CMP-004_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-03; Risk: R-12.

#### TC-CMP-005 – Chrome responsive 375 and 768 px

- **Objective:** Task list, new task form and dashboard are usable at 375 and 768 px in Chrome
- **Preconditions:** S0 done; app running; qa_gui logged out at the start of each browser run; browser window at 100% zoom; qa_gui logged in
- **Test data:** DevTools device toolbar (Cmd+Shift+M), Responsive, width 375 then 768; title 'CMP Chrome 375 task' created at 375 px

Steps:

1. Set DevTools device toolbar (Cmd+Shift+M) and the width to 375 px.
2. Screenshot the task list, the new task form and the dashboard; create the data task at this width.
3. Change the width to 768 px and screenshot the same three screens.
4. For each screen note: page needs horizontal scrolling? text readable without zoom? any control hidden, cut off or overlapping?

**Expected (with source):** At 375 and 768 px width the page fits the viewport width, text is readable without pinch-zoom, controls are usable, and there is no horizontal scrolling (data tables excepted). Screens: Task list, New task, Dashboard; the task can be created at 375 px. Sources: NFR-03; STQA06, UI test checklist: "Mobile responsiveness"; Brief W3: "Test selected browser/configuration combinations available to the group."

**Evidence (R11):** EV_TC-CMP-005_<date>_a.png ... _f.png (3 screens x 2 widths). Every Fail gets its own `EV_TC-CMP-005_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-03, NFR-02; Risk: R-12, R-11.

#### TC-CMP-006 – Safari responsive 375 and 768 px

- **Objective:** Task list, new task form and dashboard are usable at 375 and 768 px in Safari
- **Preconditions:** S0 done; app running; qa_gui logged out at the start of each browser run; browser window at 100% zoom; qa_gui logged in
- **Test data:** Develop > Enter Responsive Design Mode (Ctrl+Cmd+R), width 375 then 768; title 'CMP Safari 375 task' created at 375 px

Steps:

1. Set Develop > Enter Responsive Design Mode (Ctrl+Cmd+R) and the width to 375 px.
2. Screenshot the task list, the new task form and the dashboard; create the data task at this width.
3. Change the width to 768 px and screenshot the same three screens.
4. For each screen note: page needs horizontal scrolling? text readable without zoom? any control hidden, cut off or overlapping?

**Expected (with source):** At 375 and 768 px width the page fits the viewport width, text is readable without pinch-zoom, controls are usable, and there is no horizontal scrolling (data tables excepted). Screens: Task list, New task, Dashboard; the task can be created at 375 px. Sources: NFR-03; STQA06, UI test checklist: "Mobile responsiveness"; Brief W3: "Test selected browser/configuration combinations available to the group."

**Evidence (R11):** EV_TC-CMP-006_<date>_a.png ... _f.png (3 screens x 2 widths). Every Fail gets its own `EV_TC-CMP-006_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-03, NFR-02; Risk: R-12, R-11.

#### TC-GUI-010 – Mobile responsiveness (judged from TC-CMP-005/006)

- **Objective:** The app is usable at phone (375 px) and tablet (768 px) widths
- **Preconditions:** TC-CMP-005 and TC-CMP-006 executed
- **Test data:** Widths 375 and 768 CSS px (Chrome device mode, Safari Responsive Design Mode)

Steps:

1. After TC-CMP-005 and TC-CMP-006, review their screenshots.
2. Pass only if both CMP results meet the criteria below; otherwise Fail and link the same defect.

**Expected (with source):** At 375 and 768 px width the page fits the viewport width, text is readable without pinch-zoom, controls are usable, and there is no horizontal scrolling (data tables excepted). Screens covered: Task list, New task, Dashboard. Sources: NFR-03; STQA06, UI test checklist: "Mobile responsiveness"

**Evidence (R11):** Uses the TC-CMP-005 and TC-CMP-006 shots. Every Fail gets its own `EV_TC-GUI-010_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02, NFR-03; Risk: R-11, R-12.

#### TC-GUI-011 – Accessible via keyboard with proper tab order (judged from TC-ACC-003/004)

- **Objective:** Checklist view of keyboard access and tab order
- **Preconditions:** TC-ACC-003 and TC-ACC-004 executed
- **Test data:** -

Steps:

1. After TC-ACC-003 and TC-ACC-004, review their notes and screenshots.
2. Pass only if both ACC results pass; if either fails, Fail and link the same defect.

**Expected (with source):** Every control on every screen can be reached and used with the keyboard alone, and the tab order follows the visual reading order. Screens covered: Register, Login, Task list, New task, Edit task, Dashboard, Log out. Sources: NFR-02 'keyboard access'; WCAG 2.2 SC 2.1.1 (A), 2.4.3 (A); STQA06, UI test checklist: "Accessible via keyboard", "Proper tab order"

**Evidence (R11):** Uses the TC-ACC-003 and TC-ACC-004 shots. Every Fail gets its own `EV_TC-GUI-011_<date>_a.png` (b, c, ... for more).

Record: Actual Result, Pass/Fail, evidence file names, date. Req: NFR-02; Risk: R-11.

**Evidence to send (S3):** `EV_TC-CMP-001.._004_<date>_a/b/c.png`; `EV_TC-CMP-005_<date>_a..f.png`; `EV_TC-CMP-006_<date>_a..f.png`; one own shot per failure. Facts: browser versions used today; per browser the result of each of the 7 steps (and the failing step if any); the date-field order each browser showed; for 375/768 whether the page scrolled sideways, any cut-off control; integrity check output.

---

## S4 – Usability (35 min)

Follow [04_Usability_Observations.md](04_Usability_Observations.md):

1. **UO walkthrough (10 min):** walk through the main flow (log in, create, edit, filter, mark done, dashboard, log out) as a first-time user and record UO-### entries using the template there.
2. **Hallway test (25 min):** with participant P1 (someone outside the team; the teammate only if no one else is available, recorded as a limitation). Verbal consent, no name, no face or voice recording. Use the protocol and the result template in 04_Usability_Observations.md. Before starting, tell P1: register as **p1_hallway** with a **made-up password, never one used anywhere else**. Do not explain the app's password rule (problems P1 meets, e.g. DEF-001, are real evidence). Precondition for H3: after H2, add 'Call dentist' and 'Pay rent' to P1's account.

**Evidence to send (S4):** the filled UO entries; for P1 per task success Y/N, time, errors, hesitations; the satisfaction rating 1-5; P1's quotes word for word; whether P1 is outside the team; screenshots of the screen only (no faces), named `EV_S4_<screen>_<date>.png`; integrity check output.
