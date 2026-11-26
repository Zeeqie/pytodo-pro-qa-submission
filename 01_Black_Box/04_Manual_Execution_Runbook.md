# 04 — Manual Execution Runbook: Black-Box Tests TC-BB-001 to TC-BB-052

**Project:** PyTodo Pro — Independent SQA Evaluation (TEB3433/TFB3433, Sept 2026)
**For:** the manual tester. These tests are run by hand, not by a script.
**Source of truth:** `07_Test_Management/PyTodo_QA_Master.xlsx`, sheet **TestCases**. The test data and expected results below are copied word for word from it. Order follows `01_Black_Box/03_Black_Box_Test_Design.md` section 7.
**Prepared:** 2026-11-05 (generated from the workbook; no app requests were made while writing it).

How this runbook uses words:
- **Bold text in steps** = the exact text you will see on a button, link, heading or field in the app.
- `code text` = exactly what you type, or a value copied from the sheet.
- "Sheet ..." lines = the original wording from the workbook, for reference.

---

## PART A — Before you start (one-time setup)

1. **Browser.** Use **Google Chrome** for everything. Keep one normal window open; this is your **main window**.
   - Some tests need a *second user* at the same time. For that, open an **Incognito window**: in Chrome press **Cmd+Shift+N**. A dark window opens.
   - Why: the app remembers who you are with a small "session cookie" stored by the browser. An Incognito window has its own separate cookie jar, so it is like two different phones logged into the same app. Closing the Incognito window (**Cmd+Shift+W**) throws its cookie away.
   - Never press Reload (Cmd+R) right after clicking **Create Task**, **Save Changes**, **Register** or a ○/✓ button. If Chrome asks "Confirm Form Resubmission", click **Cancel**, because resubmitting can create a duplicate task.

2. **Check the app is running.** Open the **Terminal** app (Cmd+Space, type `Terminal`, Return) and paste:
   ```bash
   lsof -nP -iTCP:5000 -sTCP:LISTEN
   ```
   - If you see one or more lines containing `127.0.0.1:5000 (LISTEN)`, the app is running. Open `http://127.0.0.1:5000/login` in Chrome.
   - If nothing is printed, start it (the commands from `07_Test_Management/environment/environment_record.md`):
     ```bash
     cd /Users/admin/Downloads/STQA_Project/pytodo-pro
     ../pytodo-pro-qa/.venv/bin/python app.py
     ```
     Leave that Terminal window open while you test. To stop the app later, click in that window and press **Ctrl+C**.
   - If it was started in the background (for example by a script), stop it with:
     ```bash
     lsof -nP -iTCP:5000 -sTCP:LISTEN        # note the numbers in the PID column
     kill -TERM <pid1> <pid2>
     lsof -nP -iTCP:5000 -sTCP:LISTEN || echo "port 5000 free"
     ```
   - **Do not open the `pytodo-pro` folder in Finder** (Finder adds files to it). Using Terminal is fine.

3. **Excel (the workbook).** Open `pytodo-pro-qa/07_Test_Management/PyTodo_QA_Master.xlsx` with **Microsoft Excel** (right-click → Open With → Microsoft Excel), **not** Numbers. Numbers can silently change the file format.
   - Go to the **TestCases** sheet. Each test is one row (TC-BB-001 is row 2, and so on).
   - **Fill only these columns:**

     | Column | Header | What to write |
     |---|---|---|
     | I | Actual Result | What you literally saw (see step 8) |
     | J | Status | `Pass`, `Fail` or `Blocked` (replace `Not Run`) |
     | K | Evidence | Screenshot file name(s), e.g. `EV_TC-BB-001_2026-11-05.png` |
     | O | Executed On | The date you ran it, as `YYYY-MM-DD` |
     | P | Executed By | `Manual` |

   - **Do NOT touch** columns A–H (ID, feature, technique, objective, preconditions, test data, steps, expected), L (Defect ID: defects are logged later), M (Req IDs), N (Risk ID), or any other sheet (do **not** fill the Defects sheet).
   - Save often with **Cmd+S**. If Excel asks about the format, choose **Keep using .xlsx / Excel Workbook**.
   - **Close Excel completely before committing**, because Excel keeps a hidden lock file (`~$PyTodo_QA_Master.xlsx`) while the file is open.

4. **Screenshots.** Press **Cmd+Shift+4**; the pointer becomes a crosshair. Drag a box over the Chrome window, **including the address bar** (so the URL is visible). Release to save.
   - macOS saves it on your **Desktop** with a name like `Screenshot 2026-11-05 at 10.15.32.png`.
   - Rename it: click the file once, press **Return**, type the new name `EV_TC-BB-###_YYYY-MM-DD.png` (for example `EV_TC-BB-001_2026-11-05.png`), press Return.
   - When a test needs more than one screenshot, add `_a`, `_b`, ... before `.png` (for example `EV_TC-BB-034_2026-11-05_a.png`).
   - Move the file into `pytodo-pro-qa/01_Black_Box/evidence/`.
   - *Optional, saves time:* press **Cmd+Shift+5** → click **Options** → under "Save to" choose **Other Location...** → pick the `pytodo-pro-qa/01_Black_Box/evidence` folder. New screenshots then go straight there; you only need to rename them.

5. **Where you are in the app.** The top bar shows **PyTodo Pro**, and when logged in also **Tasks**, **Dashboard**, your username and **Log out**. "Logged out" means **Log out** is *not* in the top bar.

6. **Date sheet** (needed in S2 and S3). The urgency tests compare due dates with **today**, so use real dates from **the same day you run them**. In Terminal, this prints the dates for you:
   ```bash
   for n in -1 +0 +1 +2 +3 +5; do echo "D$n = $(date -v${n}d +%Y-%m-%d)"; done
   ```
   Fill in a fresh copy each session day:

   | Name | Meaning | Date as the app stores and shows it (`YYYY-MM-DD`) | How I type it in Chrome's date box |
   |---|---|---|---|
   | D-1 | yesterday | ____-__-__ | __/__/____ |
   | D | today | ____-__-__ | __/__/____ |
   | D+1 | tomorrow | ____-__-__ | __/__/____ |
   | D+2 | in 2 days | ____-__-__ | __/__/____ |
   | D+3 | in 3 days | ____-__-__ | __/__/____ |
   | D+5 | in 5 days | ____-__-__ | __/__/____ |

   - The **Due Date** box is a calendar field (`type="date"`, templates/task_form.html:21). Chrome shows it in **your Mac's regional order**, often `dd/mm/yyyy` (or `mm/dd/yyyy`). Look at the grey placeholder in the box and type the day, month and year in that order. You can also click the small calendar icon and pick the day.
   - The app receives the date as `YYYY-MM-DD`, and the task list's **Due Date** column shows it in that form. Use that column to confirm you entered the right date.
   - **TC-BB-043 to TC-BB-050 must be run in one sitting, on one day**, with that day's dates.

7. **How to judge Pass / Fail / Blocked.**
   - **Pass:** everything in the sheet's *Expected Result* happened. If the expected result has several parts (for example "account created; redirected to the task list"), **all** parts must be true.
   - **Fail:** any part of the Expected Result did not happen.
   - **Oracle rule (from 01_Application_Overview, section 1):** *the documented spec wins.* If the app does something sensible, but not what the Expected Result says, it is a **Fail**. Do not change the expected result to match the app.
   - **Blocked:** you could not run the test because a precondition was not met. Write which one, for example `Blocked: TC-BB-023 task does not exist, so it could not be edited`.
   - Not sure? Mark it as you see it and write your doubt in the Actual Result. It can be reviewed later.

8. **How to write a good Actual Result.** Write what you literally saw: the message text (copied exactly), the page or URL you ended on, and what changed in the list.
   - Good: `Stayed on /register; red text "Username must be 3-20 characters (letters, numbers, underscore)."; top bar shows no Log out.`
   - Good: `Redirected to http://127.0.0.1:5000/; top bar shows qa_pw8 and Log out; task list empty.`
   - Good: `Urgency column shows "Overdue" for U-today (due 2026-11-05, today).`
   - Bad: `as expected` (expected by whom? it proves nothing).
   - Bad: `ok`.
   - Bad: `works` (does not say what you saw).

9. **Scratch file for anything odd.** Use `pytodo-pro-qa/01_Black_Box/evidence/exploratory_notes.md` (already created, empty template) for anything strange you notice *outside* the test steps, such as a typo, a confusing message, a layout glitch, or slowness. Note the time, page and what you did. Do not try to "investigate" beyond the test steps; just write it down.

---

## PART B — Test sessions

Order follows `03_Black_Box_Test_Design.md` section 7: S1 = steps 1–2, S2 = steps 3–4, S3 = steps 5–7.


## Session S1 — Registration, login and session

- **Tests (22), in this order:** 001, 002, 003, 004, 005, 006, 007, 008, 009, 010, 011, 012, 013, 014, 015, 016, 017, 018, 019, 020, 021, 022
- **Starting state:** Main Chrome window only. Logged **out**. No users needed beforehand (the database currently has none).
- **Time estimate:** 60-75 minutes. Take a 5-minute break after TC-BB-015. Drink water; stop if you are tired. Accuracy matters more than speed.
- Open Excel's TestCases sheet and the date sheet before you begin.

### TC-BB-001 — Register a valid new user (qa_alice)

- **What this checks:** A normal visitor can create an account and is logged straight in.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* EP (valid classes) / Decision table rule 1 | *Req:* REQ-01, REQ-02, REQ-03 | *Risk:* R-04
- **Before you start:** Main Chrome window. Logged out: the top bar shows only **PyTodo Pro** (no **Log out**).
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa_alice | password: Alice12345 (10 chars)`
  - Type in Username: `qa_alice` (**8 characters**)
  - Type in Password: `Alice12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_alice`.
  3. Click in the **Password** box and type `Alice12345` (10 characters).
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter the data 3. Click Register`
- **Expected (from sheet):** `Account is created; user is logged in and redirected to the task list (/)`
- **What to look for:** You land on the **My Tasks** page, the address bar shows `http://127.0.0.1:5000/`, and the top bar shows your username and **Log out**. If instead you stay on **Create an account** with a red error, it **failed**.
- **Screenshot:** after step 4, showing the **My Tasks** page and the address bar → `EV_TC-BB-001_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-001):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Log out** (step 6). `qa_alice` now exists and is used by many later tests.

### TC-BB-002 — Username with 2 characters is rejected

- **What this checks:** Checks the username length limit (3-20 characters) using a username of 2 characters, one below the minimum of 3.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (username min-1 = 2) | *Req:* REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: ab | password: Valid12345`
  - Type in Username: `ab` (**2 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `ab` (**2 characters**; type it carefully or copy it from this page).
  3. Click in the **Password** box and type `Valid12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'ab' and password 'Valid12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Registration refused; error 'Username must be 3-20 characters (letters, numbers, underscore).'; no account created`
- **What to look for:** You stay on the **Create an account** page and a red error line appears with exactly: "Username must be 3-20 characters (letters, numbers, underscore).". The top bar does **not** show **Log out** (no one is logged in, a sign that no account was created). If you land on **My Tasks** instead, it **failed**.
- **Screenshot:** after step 4, showing the page and the address bar → `EV_TC-BB-002_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-002):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-003 — Username with 3 characters is accepted

- **What this checks:** Checks the username length limit (3-20 characters) using a username of 3 characters, exactly the minimum.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (username min = 3) | *Req:* REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: q3a | password: Valid12345`
  - Type in Username: `q3a` (**3 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `q3a` (**3 characters**; type it carefully or copy it from this page).
  3. Click in the **Password** box and type `Valid12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'q3a' and password 'Valid12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Account created; redirected to task list`
- **What to look for:** You land on the **My Tasks** page, the address bar shows `http://127.0.0.1:5000/`, and the top bar shows your username and **Log out**. If instead you stay on **Create an account** with a red error, it **failed**.
- **Screenshot:** after step 4, showing the page and the address bar → `EV_TC-BB-003_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-003):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-004 — Username with 4 characters is accepted

- **What this checks:** Checks the username length limit (3-20 characters) using a username of 4 characters, one above the minimum.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (username min+1 = 4) | *Req:* REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: q4ab | password: Valid12345`
  - Type in Username: `q4ab` (**4 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `q4ab` (**4 characters**; type it carefully or copy it from this page).
  3. Click in the **Password** box and type `Valid12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'q4ab' and password 'Valid12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Account created; redirected to task list`
- **What to look for:** You land on the **My Tasks** page, the address bar shows `http://127.0.0.1:5000/`, and the top bar shows your username and **Log out**. If instead you stay on **Create an account** with a red error, it **failed**.
- **Screenshot:** after step 4, showing the page and the address bar → `EV_TC-BB-004_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-004):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-005 — Username with 19 characters is accepted

- **What this checks:** Checks the username length limit (3-20 characters) using a username of 19 characters, one below the maximum of 20.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (username max-1 = 19) | *Req:* REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa_len19_abcdefghij (19) | password: Valid12345`
  - Type in Username: `qa_len19_abcdefghij` (**19 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_len19_abcdefghij` (**19 characters**; type it carefully or copy it from this page).
  3. Click in the **Password** box and type `Valid12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa_len19_abcdefghij' and password 'Valid12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Account created; redirected to task list`
- **What to look for:** You land on the **My Tasks** page, the address bar shows `http://127.0.0.1:5000/`, and the top bar shows your username and **Log out**. If instead you stay on **Create an account** with a red error, it **failed**.
- **Screenshot:** after step 4, showing the page and the address bar → `EV_TC-BB-005_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-005):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-006 — Username with 20 characters is accepted

- **What this checks:** Checks the username length limit (3-20 characters) using a username of 20 characters, exactly the maximum.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (username max = 20) | *Req:* REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa_len20_abcdefghijk (20) | password: Valid12345`
  - Type in Username: `qa_len20_abcdefghijk` (**20 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_len20_abcdefghijk` (**20 characters**; type it carefully or copy it from this page).
  3. Click in the **Password** box and type `Valid12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa_len20_abcdefghijk' and password 'Valid12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Account created; redirected to task list`
- **What to look for:** You land on the **My Tasks** page, the address bar shows `http://127.0.0.1:5000/`, and the top bar shows your username and **Log out**. If instead you stay on **Create an account** with a red error, it **failed**.
- **Screenshot:** after step 4, showing the page and the address bar → `EV_TC-BB-006_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-006):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-007 — Username with 21 characters is rejected

- **What this checks:** Checks the username length limit (3-20 characters) using a username of 21 characters, one above the maximum.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (username max+1 = 21) | *Req:* REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa_len21_abcdefghijkl (21) | password: Valid12345`
  - Type in Username: `qa_len21_abcdefghijkl` (**21 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_len21_abcdefghijkl` (**21 characters**; type it carefully or copy it from this page).
  3. Click in the **Password** box and type `Valid12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa_len21_abcdefghijkl' and password 'Valid12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Registration refused with the username error; no account created`
- **What to look for:** You stay on the **Create an account** page and a red error line appears with the username error: "Username must be 3-20 characters (letters, numbers, underscore).". The top bar does **not** show **Log out** (no one is logged in, a sign that no account was created). If you land on **My Tasks** instead, it **failed**.
- **Screenshot:** after step 4, showing the page and the address bar → `EV_TC-BB-007_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-007):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-008 — Username with a dash and ! is rejected

- **What this checks:** Usernames may contain only letters, numbers and underscore; this tries a dash and an exclamation mark.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (invalid characters) | *Req:* REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa-user! | password: Valid12345`
  - Type in Username: `qa-user!` (**8 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa-user!`.
  3. Click in the **Password** box and type `Valid12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa-user!' and password 'Valid12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Registration refused with the username error; no account created`
- **What to look for:** You stay on the **Create an account** page and a red error line appears with the username error "Username must be 3-20 characters (letters, numbers, underscore).". The top bar does **not** show **Log out** (no one is logged in, a sign that no account was created). If you land on **My Tasks** instead, it **failed**.
- **Screenshot:** after step 4 → `EV_TC-BB-008_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-008):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-009 — Spaces around a username are removed (qa_trim)

- **What this checks:** If you type spaces before and after a username, the app should ignore them, so you can later log in without the spaces.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (surrounding spaces) | *Req:* REQ-01, REQ-02 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: '  qa_trim  ' (2 spaces each side) | password: Valid12345`
  - Type in Username: `  qa_trim  ` (**11 characters**)
  - Type in Password: `Valid12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return.
  2. Click in the **Username** box and press the **space bar twice**, type `qa_trim`, then press the **space bar twice** again (11 characters in total).
  3. Click in the **Password** box and type `Valid12345`.
  4. Click **Register**. Note what username the top bar shows (screenshot **a**).
  5. Click **Log out**.
  6. Go to `http://127.0.0.1:5000/login`. In **Username** type `qa_trim` (**no spaces**), in **Password** type `Valid12345`, click **Log in** (screenshot **b**).
  - *Sheet steps (for reference):* `1. Register with the data 2. Log out 3. Log in with username 'qa_trim' and Valid12345`
- **Expected (from sheet):** `Account created as 'qa_trim'; login with 'qa_trim' succeeds`
- **What to look for:** After step 4 you are on **My Tasks** (account created). After step 6 you are logged in and on **My Tasks** again. If step 6 shows "Invalid username or password.", it **failed**.
- **Screenshot:** two screenshots: `EV_TC-BB-009_<date>_a.png` after step 4 and `EV_TC-BB-009_<date>_b.png` after step 6
- **Record (Excel row TC-BB-009):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Log out**.

### TC-BB-010 — Password with 7 characters is rejected

- **What this checks:** Checks the rule "password must be at least 8 characters" with a password of 7 characters, one below the minimum of 8.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (password min-1 = 7) | *Req:* REQ-03 | *Risk:* R-05
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa_pw7 | password: Abcdefg (7)`
  - Type in Username: `qa_pw7` (**6 characters**)
  - Type in Password: `Abcdefg` (**7 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_pw7`.
  3. Click in the **Password** box and type `Abcdefg` (**7 characters**).
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa_pw7' and password 'Abcdefg' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Registration refused; error 'Password must be at least 8 characters.'; no account created`
- **What to look for:** You stay on the **Create an account** page and a red error line appears with exactly: "Password must be at least 8 characters.". The top bar does **not** show **Log out** (no one is logged in, a sign that no account was created). If you land on **My Tasks** instead, it **failed**.
- **Screenshot:** after step 4 → `EV_TC-BB-010_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-010):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-011 — Password with 8 characters is accepted

- **What this checks:** Checks the rule "password must be at least 8 characters" with a password of 8 characters, exactly the minimum ("at least 8").
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (password min = 8) | *Req:* REQ-03 | *Risk:* R-05
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa_pw8 | password: Abcdefgh (8)`
  - Type in Username: `qa_pw8` (**6 characters**)
  - Type in Password: `Abcdefgh` (**8 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_pw8`.
  3. Click in the **Password** box and type `Abcdefgh` (**8 characters**).
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa_pw8' and password 'Abcdefgh' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Account created; redirected to task list (spec: at least 8 characters)`
- **What to look for:** You land on the **My Tasks** page, the address bar shows `http://127.0.0.1:5000/`, and the top bar shows your username and **Log out**. If instead you stay on **Create an account** with a red error, it **failed**.
- **Screenshot:** after step 4 → `EV_TC-BB-011_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-011):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-012 — Password with 9 characters is accepted

- **What this checks:** Checks the rule "password must be at least 8 characters" with a password of 9 characters, one above the minimum.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (password min+1 = 9) | *Req:* REQ-03 | *Risk:* R-05
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: qa_pw9 | password: Abcdefghi (9)`
  - Type in Username: `qa_pw9` (**6 characters**)
  - Type in Password: `Abcdefghi` (**9 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_pw9`.
  3. Click in the **Password** box and type `Abcdefghi` (**9 characters**).
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa_pw9' and password 'Abcdefghi' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Account created; redirected to task list`
- **What to look for:** You land on the **My Tasks** page, the address bar shows `http://127.0.0.1:5000/`, and the top bar shows your username and **Log out**. If instead you stay on **Create an account** with a red error, it **failed**.
- **Screenshot:** after step 4 → `EV_TC-BB-012_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-012):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-013 — Registering a username that already exists is refused

- **What this checks:** Two people should not be able to own the same username.
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* Decision table rule 4 (username taken) | *Req:* REQ-04 | *Risk:* R-04
- **Before you start:** Main window, logged out. **Uses the account `qa_alice` created in TC-BB-001.**
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out; TC-BB-001 done (qa_alice exists)`
- **Test data (from sheet):** `username: qa_alice | password: Other12345`
  - Type in Username: `qa_alice` (**8 characters**)
  - Type in Password: `Other12345` (**10 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `qa_alice`.
  3. Click in the **Password** box and type `Other12345`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'qa_alice' and password 'Other12345' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Registration refused with an error that the username is taken; no second account created`
- **What to look for:** **Pass** if you stay on **Create an account** with an error saying the username is taken, and you are not logged in. **Fail** if you land on **My Tasks** (an empty list, because a *second* `qa_alice` account was created). Write down which happened: it decides TC-BB-022.
- **Screenshot:** after step 4 → `EV_TC-BB-013_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-013):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-014 — Empty registration form cannot be sent

- **What this checks:** The browser itself should stop you from submitting an empty form.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (empty fields) | *Req:* REQ-01 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: (empty) | password: (empty)`
- **Steps:**
  1. Go to `http://127.0.0.1:5000/register`.
  2. Do not type anything in **Username** or **Password**.
  3. Click **Register**.
  4. A small bubble should pop up under **Username** (in English Chrome: "Please fill out this field."). Take the screenshot **while the bubble is visible**: it disappears after a few seconds, so if you miss it just click **Register** again.
  - *Sheet steps (for reference):* `1. Open /register 2. Leave both fields empty 3. Click Register`
- **Expected (from sheet):** `Browser blocks submission with a 'fill out this field' prompt; no account created`
- **What to look for:** Pass if the bubble appears and the page does not change (still **Create an account**, address still `/register`).
- **Screenshot:** while the bubble is showing (step 4) → `EV_TC-BB-014_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-014):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Still logged out. Nothing to undo.

### TC-BB-015 — Both username and password invalid: username error shown

- **What this checks:** When two things are wrong at once, the decision table says the username error is the one shown.
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* Decision table rule 5 (both invalid) | *Req:* REQ-02, REQ-03 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `username: ab | password: abc`
  - Type in Username: `ab` (**2 characters**)
  - Type in Password: `abc` (**3 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/register` and press Return. You should see the heading **Create an account**.
  2. Click in the **Username** box and type `ab`.
  3. Click in the **Password** box and type `abc`.
  4. Click the **Register** button.
  5. Look at the result (see "What to look for") and take the screenshot **now**.
  6. If the top bar now shows **Log out**, click it (this ends the session for the next test).
  - *Sheet steps (for reference):* `1. Open /register 2. Enter username 'ab' and password 'abc' 3. Click Register 4. If logged in, click Log out`
- **Expected (from sheet):** `Registration refused; username error shown; no account created`
- **What to look for:** You stay on the **Create an account** page and a red error line appears about the **username** ("Username must be 3-20 characters ..."), not about the password. The top bar does **not** show **Log out** (no one is logged in, a sign that no account was created). If you land on **My Tasks** instead, it **failed**.
- **Screenshot:** after step 4 → `EV_TC-BB-015_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-015):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out (you clicked **Log out** in the last step if it appeared). Stay in the same window for the next test.

### TC-BB-016 — Log in with the correct password

- **What this checks:** A registered user can log in.
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* Decision table rule 1 (user exists, password correct) | *Req:* REQ-05 | *Risk:* -
- **Before you start:** Main window, logged out. **Uses `qa_alice` from TC-BB-001.**
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out; qa_alice exists`
- **Test data (from sheet):** `qa_alice / Alice12345`
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/login` and press Return. You should see the heading **Log in**.
  2. Click in the **Username** box and type `qa_alice`.
  3. Click in the **Password** box and type `Alice12345`.
  4. Click the **Log in** button.
  5. Look at the result and take the screenshot **now**.
  - *Sheet steps (for reference):* `1. Open /login 2. Enter credentials 3. Click Log in`
- **Expected (from sheet):** `Logged in; task list (/) shown`
- **What to look for:** You land on **My Tasks**, the address is `http://127.0.0.1:5000/` and the top bar shows `qa_alice` and **Log out**.
- **Screenshot:** after step 4 → `EV_TC-BB-016_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-016):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Log out** (the next test needs you logged out).

### TC-BB-017 — Wrong password is rejected

- **What this checks:** Logging in with the right username but the wrong password must fail.
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* Decision table rule 2 (user exists, password wrong) | *Req:* REQ-05 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `qa_alice / Wrong12345`
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/login` and press Return. You should see the heading **Log in**.
  2. Click in the **Username** box and type `qa_alice`.
  3. Click in the **Password** box and type `Wrong12345`.
  4. Click the **Log in** button.
  5. Look at the result and take the screenshot **now**.
  - *Sheet steps (for reference):* `1. Open /login 2. Enter credentials 3. Click Log in`
- **Expected (from sheet):** `Stays on login page; error 'Invalid username or password.'`
- **What to look for:** You stay on the **Log in** page and see the red text "Invalid username or password.". No **Log out** in the top bar.
- **Screenshot:** after step 4 → `EV_TC-BB-017_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-017):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Still logged out.

### TC-BB-018 — Unknown username is rejected

- **What this checks:** Logging in as a user who does not exist must fail.
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* Decision table rule 3 (user does not exist) | *Req:* REQ-05 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `qa_nobody / Alice12345`
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/login` and press Return. You should see the heading **Log in**.
  2. Click in the **Username** box and type `qa_nobody`.
  3. Click in the **Password** box and type `Alice12345`.
  4. Click the **Log in** button.
  5. Look at the result and take the screenshot **now**.
  - *Sheet steps (for reference):* `1. Open /login 2. Enter credentials 3. Click Log in`
- **Expected (from sheet):** `Stays on login page; error 'Invalid username or password.'`
- **What to look for:** You stay on the **Log in** page with "Invalid username or password.".
- **Screenshot:** after step 4 → `EV_TC-BB-018_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-018):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Still logged out.

### TC-BB-019 — Spaces around the username are ignored at login

- **What this checks:** Typing spaces before or after your username should not stop you logging in.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (surrounding spaces) | *Req:* REQ-05 | *Risk:* -
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `'  qa_alice  ' / Alice12345`
  - Type in Username: `  qa_alice  ` (**12 characters**)
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/login` and press Return. You should see the heading **Log in**.
  2. Click in the **Username** box and type `  qa_alice  `: press the **space bar twice**, type `qa_alice`, press the **space bar twice** (12 characters).
  3. Click in the **Password** box and type `Alice12345`.
  4. Click the **Log in** button.
  5. Look at the result and take the screenshot **now**.
  - *Sheet steps (for reference):* `1. Open /login 2. Enter credentials 3. Click Log in`
- **Expected (from sheet):** `Logged in; task list shown`
- **What to look for:** You land on **My Tasks** logged in as `qa_alice`. If you see "Invalid username or password.", it **failed**.
- **Screenshot:** after step 4 → `EV_TC-BB-019_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-019):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Log out** (the next test needs you logged out).

### TC-BB-020 — Protected pages send you to the login page

- **What this checks:** When you are not logged in, task pages must not open; you are sent to the login page instead.
  - *State transition*: the app moves between states (logged out/in, open/done) and we check one move (like a traffic light going green → amber → red).
  - *Sheet technique:* State transition (Logged out: protected page) | *Req:* REQ-07 | *Risk:* R-08
- **Before you start:** Main window, **logged out**.
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out`
- **Test data (from sheet):** `URLs: /, /tasks/new, /dashboard`
- **Steps:**
  1. Click the address bar, type `http://127.0.0.1:5000/` and press Return. Note the address you end up on.
  2. Type `http://127.0.0.1:5000/tasks/new` and press Return. Note the address.
  3. Type `http://127.0.0.1:5000/dashboard` and press Return. Note the address and take the screenshot.
  - *Sheet steps (for reference):* `1. Type each URL in the address bar`
- **Expected (from sheet):** `Each URL redirects to /login; no task data shown`
- **What to look for:** All three times the address bar changes to `http://127.0.0.1:5000/login` and you see the **Log in** page. No task list, task form or dashboard numbers appear. In Actual, write the address you landed on for each of the 3 URLs.
- **Screenshot:** after step 3 (address bar showing `/login`) → `EV_TC-BB-020_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-020):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Log in as `qa_alice` / `Alice12345` (go to `http://127.0.0.1:5000/login`, type them, click **Log in**). The next test needs you logged in.

### TC-BB-021 — Logging out really ends the session

- **What this checks:** After you log out, going back to your task list (even with the browser's Back button) must not let you use it.
  - *State transition*: the app moves between states (logged out/in, open/done) and we check one move (like a traffic light going green → amber → red).
  - *Sheet technique:* State transition (Logged in -> Logged out) | *Req:* REQ-06, REQ-07 | *Risk:* R-08
- **Before you start:** Main window, **logged in as `qa_alice`** (you did this at the end of TC-BB-020).
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click **Log out** in the top bar. Note the address (should be `/login`).
  2. Click the address bar, type `http://127.0.0.1:5000/` and press Return. Note the address.
  3. Press Chrome's **Back** button: the left-pointing arrow (←) at the top-left, left of the address bar. Keyboard shortcut: **Cmd+[**. Press it once or twice until the page stops changing, or until you see a **My Tasks** list again.
  4. If you can see a **My Tasks** page after pressing Back, it may only be a stored copy. Test it: click **Dashboard** (or any **Edit** link) on that page and note the address you land on.
  5. Take the screenshot.
  - *Sheet steps (for reference):* `1. Click Log out 2. Type / in the address bar 3. Press the browser Back button`
- **Expected (from sheet):** `Step 1 redirects to /login; step 2 redirects to /login; step 3 does not reveal a usable task list (any action redirects to /login)`
- **What to look for:** Step 1 and step 2 both end on `http://127.0.0.1:5000/login`. In step 4, any click ends on `/login`. **Fail** if after logging out you can open the dashboard or a task again without logging in.
- **Screenshot:** after step 4 → `EV_TC-BB-021_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-021):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Logged out. Stay logged out for TC-BB-022.

### TC-BB-022 — (Only if TC-BB-013 failed) Log in to the duplicate account

- **What this checks:** If the app allowed a second `qa_alice`, check whether that second account can actually be used.
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* Decision table (duplicate account impact) | *Req:* REQ-04, REQ-05 | *Risk:* R-04
- **SPECIAL RULE:** **Run this ONLY if TC-BB-013 = Fail** (a second `qa_alice` was created with password `Other12345`). If TC-BB-013 = Pass, do not run it: set Status = **Blocked** and Actual Result = `Not run: precondition not met (TC-BB-013 passed, no duplicate account exists).` No screenshot needed.
- **Before you start:** Main window, logged out. **Read the special rule above first.**
  - *Sheet precondition:* `App running at http://127.0.0.1:5000 in Chrome; logged out; RUN ONLY IF TC-BB-013 FAILED (second qa_alice created with Other12345)`
- **Test data (from sheet):** `qa_alice / Other12345`
- **Steps:**
  1. In the address bar type `http://127.0.0.1:5000/login` and press Return. You should see the heading **Log in**.
  2. Click in the **Username** box and type `qa_alice`.
  3. Click in the **Password** box and type `Other12345`.
  4. Click the **Log in** button.
  5. Look at the result and take the screenshot **now**.
  - *Sheet steps (for reference):* `1. Open /login 2. Enter credentials 3. Click Log in`
- **Expected (from sheet):** `Logs into the second account (its own, empty task list). If TC-BB-013 passed, mark this Blocked: 'precondition not met'`
- **What to look for:** **Pass** if you land on **My Tasks** with an empty list (the second account's own list). If you see "Invalid username or password." or the first account's list, write exactly what you saw: that is a **Fail**.
- **Screenshot:** after step 4 (only if run) → `EV_TC-BB-022_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-022):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** If you are logged in, click **Log out**. End of Session S1.

## Session S2 — qa_alice's tasks, then Bob ownership checks

- **Tests (15), in this order:** 023, 024, 025, 026, 027, 028, 029, 030, 032, 033, 034, 035, 036, 031, 052
- **Starting state:** Main window, **logged in as `qa_alice` / `Alice12345`** (go to `http://127.0.0.1:5000/login`). Fill a date sheet for **today** (D+5, D+1 and D-1 are used). TC-BB-031 also needs an Incognito window.
- **Time estimate:** 50-60 minutes. Take a 5-minute break after TC-BB-030. Drink water; stop if you are tired. Accuracy matters more than speed.
- Open Excel's TestCases sheet and the date sheet before you begin.

### TC-BB-023 — Create a task with every field filled

- **What this checks:** A logged-in user can create a full task, and it shows the right category and urgency.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (all fields valid) | *Req:* REQ-09, REQ-19 | *Risk:* -
- **Before you start:** Main window, logged in as `qa_alice`, on **My Tasks**. Have today's date sheet ready (D+5).
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `title: Submit STQA report | description: Group project | category: Study | due: D+5`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `Submit STQA report`.
  3. Click in the **Description** box and type `Group project`.
  4. In the **Category** dropdown choose `Study`.
  5. In the **Due Date** box enter the date **D+5** from your date sheet (Part A step 6).
  6. Click the **Create Task** button. You return to **My Tasks**.
  - *Sheet steps (for reference):* `1. Click New task 2. Enter data 3. Save`
- **Expected (from sheet):** `Task appears in list with category Study and urgency 'Upcoming'`
- **What to look for:** A new row appears: **Title** `Submit STQA report`, **Category** `Study`, **Due Date** your D+5 date shown as YYYY-MM-DD, **Urgency** `Upcoming`.
- **Screenshot:** after the last step, showing the new row → `EV_TC-BB-023_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-023):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in. **TC-BB-029 edits this task.**

### TC-BB-024 — A title of only spaces is rejected

- **What this checks:** A title made of nothing but spaces should count as no title.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (whitespace-only title) | *Req:* REQ-10 | *Risk:* R-07
- **Before you start:** Logged in as `qa_alice`, on **My Tasks**.
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `title: '   ' (3 spaces) | other fields empty`
  - Type in Title: `   ` (**3 characters**)
- **Steps:**
  1. Click **+ New Task**.
  2. Click in the **Title** box and press the **space bar 3 times** (nothing else).
  3. Leave every other field as it is.
  4. Click **Create Task**.
  5. Take the screenshot.
  - *Sheet steps (for reference):* `1. Click New task 2. Enter 3 spaces as title 3. Save`
- **Expected (from sheet):** `Task NOT created; an error asks for a title`
- **What to look for:** **Pass** if you stay on the **New Task** page with an error asking for a title, and no new row is added. **Fail** if you are taken back to **My Tasks** and a new row with an empty title appears.
- **Screenshot:** after step 4 (if you are back on **My Tasks**, make sure the empty row is visible) → `EV_TC-BB-024_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-024):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** If a blank task was created, **leave it** (do not delete it) and mention it in Actual. If you are still on the form, click **Cancel**.

### TC-BB-025 — An empty title cannot be sent

- **What this checks:** The browser should stop you from creating a task without a title.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (empty title) | *Req:* REQ-10 | *Risk:* R-07
- **Before you start:** Logged in as `qa_alice`, on **My Tasks**.
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `title: (empty)`
- **Steps:**
  1. Click **+ New Task**.
  2. Leave **Title** empty (and all other fields).
  3. Click **Create Task**.
  4. A bubble such as "Please fill out this field." should appear under **Title**. Take the screenshot while it is visible (click **Create Task** again if you miss it).
  - *Sheet steps (for reference):* `1. Click New task 2. Leave title empty 3. Save`
- **Expected (from sheet):** `Browser blocks submission with a 'fill out this field' prompt`
- **What to look for:** Bubble appears; the page stays on **New Task**.
- **Screenshot:** while the bubble is visible → `EV_TC-BB-025_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-025):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Cancel**.

### TC-BB-026 — A 300-character title is saved in full

- **What this checks:** Very long titles should be stored completely and the list should still be readable.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (very long title) | *Req:* REQ-09 | *Risk:* R-07
- **Before you start:** Logged in as `qa_alice`, on **My Tasks**. You need the **Terminal** app (press Cmd+Space, type `Terminal`, press Return).
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `title: 300 x 'A' (generate with any text tool)`
  - Type in Title: `AAAAAAAAAA... (the letter A, 300 times)` (**300 characters**)
- **Steps:**
  1. In Terminal, paste this line and press Return. It copies 300 letters A to your clipboard (nothing is sent to the app):

   ```bash
   python3 -c "print('A'*300, end='')" | pbcopy
   ```
  2. Back in Chrome, click **+ New Task**.
  3. Click in the **Title** box and press **Cmd+V** to paste.
  4. Click **Create Task**. Take screenshot **a** of **My Tasks** (is the list still readable?).
  5. Click **Edit** on that long-title row.
  6. Click inside the **Title** box, press **Cmd+A** (selects only the text in that box), then **Cmd+C**.
  7. In Terminal run `pbpaste | wc -m` and press Return. The number printed is the length of the title the app stored.
  8. Take screenshot **b** showing the **Edit Task** page and the Terminal number side by side.
  - *Sheet steps (for reference):* `1. Click New task 2. Paste the title 3. Save 4. Open Edit for the task`
- **Expected (from sheet):** `Task saved; Edit form shows all 300 characters; list remains readable`
- **What to look for:** The Terminal number is **300**, and the list page in screenshot a is still readable (the layout is not broken). Any other number = **Fail** (write the number in Actual).
- **Screenshot:** `EV_TC-BB-026_<date>_a.png` (list) and `EV_TC-BB-026_<date>_b.png` (Edit form + count)
- **Record (Excel row TC-BB-026):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** On the **Edit Task** page click **Cancel** (do **not** click **Save Changes**).

### TC-BB-027 — HTML-like characters in a title are shown as plain text

- **What this checks:** If you type `<b>` in a title, you should literally see `<b>` on screen, not bold text.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (HTML special characters) | *Req:* REQ-09 | *Risk:* R-03
- **Before you start:** Logged in as `qa_alice`, on **My Tasks**.
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `title: Test <b>bold</b> & co`
  - Type in Title: `Test <b>bold</b> & co`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `Test <b>bold</b> & co`.
  3. Leave the **Category** dropdown on **None**.
  4. Leave the **Due Date** box empty.
  5. Click the **Create Task** button. You return to **My Tasks**.
  - *Sheet steps (for reference):* `1. Click New task 2. Enter title 3. Save`
- **Expected (from sheet):** `List shows the text exactly as typed, including '<b>' and '</b>' as visible characters (not rendered as bold)`
- **What to look for:** In the **Title** column you see exactly `Test <b>bold</b> & co`, with the angle brackets visible. **Fail** if the word "bold" appears in **bold type** and `<b>` / `</b>` are not visible.
- **Screenshot:** after the last step, zoomed so the title is clear → `EV_TC-BB-027_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-027):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in.

### TC-BB-028 — Create a task with only a title

- **What this checks:** Category and due date are optional; a task with only a title should still save.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (optional fields empty) | *Req:* REQ-09, REQ-19 | *Risk:* -
- **Before you start:** Logged in as `qa_alice`, on **My Tasks**.
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `title: No extras | category: empty/none option (if the form has none, record that in Actual) | due: empty`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `No extras`.
  3. Leave the **Category** dropdown on **None**.
  4. Leave the **Due Date** box empty.
  5. Click the **Create Task** button. You return to **My Tasks**.
  - *Sheet steps (for reference):* `1. Click New task 2. Enter title only 3. Save`
- **Expected (from sheet):** `Task saved; no category shown; urgency 'No due date'`
- **What to look for:** A new row `No extras` with **Category** showing `—` (a dash), **Due Date** `—`, and **Urgency** `No due date`. Note: the form *does* have an empty choice, **None**, so write "category left on None" in Actual.
- **Screenshot:** after the last step → `EV_TC-BB-028_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-028):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in. **TC-BB-032, 033 and 036 use this task.**

### TC-BB-029 — Edit a task's title, category and due date

- **What this checks:** Changes made on the edit form are saved and shown.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (valid edit) | *Req:* REQ-12, REQ-19 | *Risk:* -
- **Before you start:** Logged in as `qa_alice`. **Uses the task `Submit STQA report` from TC-BB-023.** Have your D+1 date ready.
  - *Sheet precondition:* `Logged in as qa_alice; task from TC-BB-023 exists`
- **Test data (from sheet):** `title: Submit STQA report v2 | category: Work | due: D+1`
- **Steps:**
  1. On **My Tasks**, find the row `Submit STQA report` and click its **Edit** link. The heading says **Edit Task**.
  2. Click in **Title**, press **Cmd+A** to select the old text, then type `Submit STQA report v2`.
  3. In the **Category** dropdown choose `Work`.
  4. Click in **Due Date** and replace the date with your **D+1** date.
  5. Click **Save Changes**.
  - *Sheet steps (for reference):* `1. Click Edit on the task 2. Change fields 3. Save`
- **Expected (from sheet):** `List shows the new title and category Work; urgency 'Due Soon'`
- **What to look for:** The row now shows `Submit STQA report v2`, **Category** `Work`, **Due Date** your D+1 date, **Urgency** `Due Soon`.
- **Screenshot:** after step 5 → `EV_TC-BB-029_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-029):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in. **TC-BB-030 uses this task.**

### TC-BB-030 — Editing a title to only spaces is rejected

- **What this checks:** You should not be able to blank out a title by replacing it with spaces.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (whitespace-only title) | *Req:* REQ-10 | *Risk:* R-07
- **Before you start:** Logged in as `qa_alice`. **Uses `Submit STQA report v2` from TC-BB-029.**
  - *Sheet precondition:* `Logged in as qa_alice; task from TC-BB-029 exists`
- **Test data (from sheet):** `title: '   ' (3 spaces)`
  - Type in Title: `   ` (**3 characters**)
- **Steps:**
  1. Click **Edit** on `Submit STQA report v2`.
  2. Click in **Title**, press **Cmd+A**, then press the **space bar 3 times**.
  3. Click **Save Changes**.
  4. Take the screenshot.
  - *Sheet steps (for reference):* `1. Click Edit 2. Replace title with 3 spaces 3. Save`
- **Expected (from sheet):** `Change rejected with an error; original title 'Submit STQA report v2' kept`
- **What to look for:** **Pass** if you stay on **Edit Task** with an error, and the list still shows `Submit STQA report v2`. **Fail** if you return to **My Tasks** and that row's title is now blank.
- **Screenshot:** after step 3 → `EV_TC-BB-030_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-030):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** If you are still on the form, click **Cancel**. If the title was blanked, leave it and note it in Actual.

### TC-BB-032 — Mark an open task as done

- **What this checks:** Ticking a task moves it from Open to Done.
  - *State transition*: the app moves between states (logged out/in, open/done) and we check one move (like a traffic light going green → amber → red).
  - *Sheet technique:* State transition (Open -> Done) | *Req:* REQ-13 | *Risk:* R-09
- **Before you start:** Logged in as `qa_alice`. **Uses `No extras` from TC-BB-028 (open).**
  - *Sheet precondition:* `Logged in as qa_alice; task 'No extras' (TC-BB-028) is open`
- **Test data (from sheet):** `-`
- **Steps:**
  1. On **My Tasks**, find `No extras`. Click the round **○** button at the left of that row.
  2. The page reloads; the button in that row should now show **✓**.
  3. Click the **All statuses** dropdown and choose **Done**. The page reloads by itself (no need to click **Filter**).
  4. Take the screenshot.
  - *Sheet steps (for reference):* `1. Click the done/toggle button on 'No extras' 2. Filter status = done`
- **Expected (from sheet):** `Task shown as done with urgency 'Done'; it appears under status = done`
- **What to look for:** `No extras` shows **✓** and **Urgency** `Done`, and it is listed while the status filter is **Done**.
- **Screenshot:** after step 3 → `EV_TC-BB-032_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-032):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Leave the filter as is; the next test starts from here.

### TC-BB-033 — Reopen a done task

- **What this checks:** Clicking the tick again moves the task back from Done to Open.
  - *State transition*: the app moves between states (logged out/in, open/done) and we check one move (like a traffic light going green → amber → red).
  - *Sheet technique:* State transition (Done -> Open) | *Req:* REQ-13 | *Risk:* R-09
- **Before you start:** **`No extras` is done (from TC-BB-032).**
  - *Sheet precondition:* `Task 'No extras' is done (TC-BB-032)`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click the **✓** button on the `No extras` row.
  2. In the status dropdown (it may now read **All statuses**) choose **Open**. The page reloads by itself.
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Click the toggle button again 2. Filter status = open`
- **Expected (from sheet):** `Task open again; urgency back to 'No due date'; appears under status = open`
- **What to look for:** `No extras` shows **○**, **Urgency** is back to `No due date`, and it is listed while the filter is **Open**.
- **Screenshot:** after step 2 → `EV_TC-BB-033_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-033):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Tasks** in the top bar to clear the filters.

### TC-BB-034 — An overdue task shows Done once completed

- **What this checks:** A task due yesterday shows Overdue; after you complete it, the label must change to Done.
  - *State transition*: the app moves between states (logged out/in, open/done) and we check one move (like a traffic light going green → amber → red).
  - *Sheet technique:* State transition (Overdue -> Done) | *Req:* REQ-13, REQ-19 | *Risk:* R-09
- **Before you start:** Logged in as `qa_alice`, on **My Tasks** with no filters. Have your D-1 date ready.
  - *Sheet precondition:* `Logged in as qa_alice`
- **Test data (from sheet):** `Create task 'Late task' due D-1`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `Late task`.
  3. Leave the **Category** dropdown on **None**.
  4. In the **Due Date** box enter the date **D-1** from your date sheet (Part A step 6).
  5. Click the **Create Task** button. You return to **My Tasks**.
  6. Read the **Urgency** of `Late task` and take screenshot **a**.
  7. Click the **○** button on `Late task`. Read the **Urgency** again and take screenshot **b**.
  - *Sheet steps (for reference):* `1. Create the task 2. Note urgency 3. Click toggle`
- **Expected (from sheet):** `Before: 'Overdue'. After: 'Done'`
- **What to look for:** Before (screenshot a): `Overdue`. After (screenshot b): `Done`.
- **Screenshot:** `EV_TC-BB-034_<date>_a.png` (before) and `EV_TC-BB-034_<date>_b.png` (after)
- **Record (Excel row TC-BB-034):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in. **TC-BB-035 deletes this task.**

### TC-BB-035 — Delete a task after confirming

- **What this checks:** Delete asks "are you sure?"; clicking OK removes the task.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (confirm) | *Req:* REQ-14 | *Risk:* -
- **Before you start:** Logged in as `qa_alice`. **Uses `Late task` from TC-BB-034.**
  - *Sheet precondition:* `Logged in as qa_alice; 'Late task' exists`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click **Delete** on the `Late task` row.
  2. Chrome shows a small box at the top: "127.0.0.1:5000 says **Delete this task?**" with **OK** and **Cancel**. Click **OK**.
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Click Delete on 'Late task' 2. Click OK in the dialog`
- **Expected (from sheet):** `Task removed from the list`
- **What to look for:** `Late task` is gone from **My Tasks**.
- **Screenshot:** after step 2 → `EV_TC-BB-035_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-035):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in.

### TC-BB-036 — Cancelling a delete keeps the task

- **What this checks:** If you click Cancel in the "are you sure?" box, nothing is deleted.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (cancel) | *Req:* REQ-14 | *Risk:* -
- **Before you start:** Logged in as `qa_alice`. **Uses `No extras` from TC-BB-028.**
  - *Sheet precondition:* `Logged in as qa_alice; 'No extras' exists`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click **Delete** on the `No extras` row.
  2. In the "**Delete this task?**" box click **Cancel**.
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Click Delete on 'No extras' 2. Click Cancel`
- **Expected (from sheet):** `Task still in the list`
- **What to look for:** `No extras` is still in the list.
- **Screenshot:** after step 2 → `EV_TC-BB-036_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-036):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_alice`. Next: TC-BB-031 (Bob setup), then TC-BB-052.

### TC-BB-031 — You cannot open another user's task by typing its address

- **What this checks:** `qa_alice` must not be able to edit `qa_bob`'s task, even if she knows the task's web address.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (another user's task) | *Req:* REQ-08 | *Risk:* R-02
- **Before you start:** Main window logged in as `qa_alice`. You will also use an **Incognito window** for `qa_bob`.
  - *Sheet precondition:* `Setup: register qa_bob / Bob1234567, create task 'Bob private task', note its id from the Edit URL, log out, log in as qa_alice`
  - *Note:* The sheet's setup says "register qa_bob ... log out, log in as qa_alice". Using an Incognito window for `qa_bob` gives the same starting state (Bob's task exists, Alice is logged in) without logging Alice out. Write "qa_bob setup done in an Incognito window" in Actual.
- **Test data (from sheet):** `URL: /tasks/<bob_task_id>/edit`
  - Type in Username (qa_bob): `qa_bob` (**6 characters**)
  - Type in Password (qa_bob): `Bob1234567` (**10 characters**)
- **Steps:**
  1. **Setup.** In Chrome press **Cmd+Shift+N**: a dark Incognito window opens with its own, separate login.
  2. In the Incognito window go to `http://127.0.0.1:5000/register`, type `qa_bob` in **Username** and `Bob1234567` in **Password**, click **Register**.
  3. Click **+ New Task**, type `Bob private task` in **Title**, click **Create Task**.
  4. Click **Edit** on `Bob private task`. Look at the address bar: it ends in `/tasks/<number>/edit`. **Write the number down** (this is `<bob_task_id>`). Click **Cancel**.
  5. Close the Incognito window with **Cmd+Shift+W**.
  6. **Test.** In the **main** window (still `qa_alice`), type `http://127.0.0.1:5000/tasks/<bob_task_id>/edit` (with Bob's number) in the address bar and press Return.
  7. Note the address you land on and take the screenshot.
  - *Sheet steps (for reference):* `1. Type the URL in the address bar`
- **Expected (from sheet):** `Redirected to qa_alice's own task list; Bob's task is not shown or changed`
- **What to look for:** **Pass** if you land on `qa_alice`'s own **My Tasks** list (address `http://127.0.0.1:5000/`) and `Bob private task` is not shown. **Fail** if an **Edit Task** form opens showing `Bob private task`; in that case do not click **Save Changes**; just click **Cancel**.
- **Screenshot:** after step 6 (address bar visible) → `EV_TC-BB-031_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-031):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_alice` for TC-BB-052. **TC-BB-052 uses Bob's task.**

### TC-BB-052 — Your list never shows another user's tasks

- **What this checks:** `qa_alice`'s list must contain only her own tasks.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (own data only) | *Req:* REQ-08 | *Risk:* R-02
- **Before you start:** Main window logged in as `qa_alice`. **`Bob private task` exists (created in TC-BB-031).**
  - *Sheet precondition:* `Logged in as qa_alice; qa_bob's 'Bob private task' exists (TC-BB-031)`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click **Tasks** in the top bar (or go to `http://127.0.0.1:5000/`).
  2. Read every row of **My Tasks**, looking for `Bob private task`.
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Open / 2. Look for 'Bob private task'`
- **Expected (from sheet):** `'Bob private task' is not shown`
- **What to look for:** `Bob private task` does **not** appear. Only Alice's tasks are listed.
- **Screenshot:** after step 2 (whole list visible) → `EV_TC-BB-052_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-052):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Log out**. End of Session S2.

## Session S3 — Filters, urgency and dashboard, categories

- **Tests (15), in this order:** 037, 038, 039, 040, 041, 042, 043, 044, 045, 046, 047, 048, 049, 050, 051
- **Starting state:** Main window, logged **out**. **TC-BB-043 to 050 must be done in one sitting on one day**, using today's real dates. Fill the date sheet just before TC-BB-043.
- **Time estimate:** 50-60 minutes. Take your break **after TC-BB-042 or after TC-BB-050**, never in between 043 and 050. Drink water; stop if you are tired. Accuracy matters more than speed.
- Open Excel's TestCases sheet and the date sheet before you begin.

### TC-BB-037 — Filter by category Work

- **What this checks:** Choosing a category shows only tasks in that category.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (category = Work) | *Req:* REQ-15 | *Risk:* R-10
- **Before you start:** Main window, logged out.
  - *Sheet precondition:* `Setup: register qa_filter / Filter1234; create 'Report Q4' (Work, open), 'Report draft' (Work, then mark done), 'Buy milk' (Personal, open), 'Read chapter 5' (Study, then mark done)`
- **Test data (from sheet):** `category: Work`
  - Type in Username (qa_filter): `qa_filter` (**9 characters**)
  - Type in Password (qa_filter): `Filter1234` (**10 characters**)
- **Steps:**
  1. **Setup.** Go to `http://127.0.0.1:5000/register`, type `qa_filter` / `Filter1234`, click **Register**.
  2. Create 4 tasks with **+ New Task**, leaving **Due Date** empty and clicking **Create Task** each time: `Report Q4` (Category `Work`), `Report draft` (`Work`), `Buy milk` (`Personal`), `Read chapter 5` (`Study`).
  3. Click the **○** button on `Report draft` and on `Read chapter 5` (both now show **✓**).
  4. Check: 4 rows in total; `Report draft` and `Read chapter 5` show **✓**, the other two show **○**. If not, fix it before testing.
  5. **Test.** Click the **All categories** dropdown and choose `Work`. The page reloads by itself.
  6. Take the screenshot.
  - *Sheet steps (for reference):* `1. Choose category Work`
- **Expected (from sheet):** `Only 'Report Q4' and 'Report draft' shown`
- **What to look for:** Exactly 2 rows: `Report Q4` and `Report draft`.
- **Screenshot:** after step 5 → `EV_TC-BB-037_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-037):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Tasks** in the top bar to clear all filters before the next test.

### TC-BB-038 — Filter by status Open

- **What this checks:** Choosing Open shows only tasks that are not done.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (status = open) | *Req:* REQ-15 | *Risk:* R-10
- **Before you start:** Logged in as `qa_filter`, no filters set. **Uses the 4 tasks from TC-BB-037.**
  - *Sheet precondition:* `qa_filter dataset`
- **Test data (from sheet):** `status: open`
- **Steps:**
  1. Leave the category dropdown on **All categories**.
  2. Choose **Open** in the **All statuses** dropdown (page reloads).
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Choose status open (category: all)`
- **Expected (from sheet):** `Only 'Report Q4' and 'Buy milk' shown`
- **What to look for:** Exactly 2 rows: `Report Q4` and `Buy milk`.
- **Screenshot:** after step 2 → `EV_TC-BB-038_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-038):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Tasks** in the top bar to clear all filters before the next test.

### TC-BB-039 — Filter by status Done

- **What this checks:** Choosing Done shows only completed tasks.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (status = done) | *Req:* REQ-15 | *Risk:* R-10
- **Before you start:** Logged in as `qa_filter`, no filters set.
  - *Sheet precondition:* `qa_filter dataset`
- **Test data (from sheet):** `status: done`
- **Steps:**
  1. Leave category on **All categories**.
  2. Choose **Done** in the **All statuses** dropdown (page reloads).
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Choose status done (category: all)`
- **Expected (from sheet):** `Only 'Report draft' and 'Read chapter 5' shown`
- **What to look for:** Exactly 2 rows: `Report draft` and `Read chapter 5`.
- **Screenshot:** after step 2 → `EV_TC-BB-039_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-039):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Tasks** in the top bar to clear all filters before the next test.

### TC-BB-040 — Search titles for "milk"

- **What this checks:** The search box finds tasks whose title contains the typed text.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (search match) | *Req:* REQ-15 | *Risk:* R-10
- **Before you start:** Logged in as `qa_filter`, no filters set.
  - *Sheet precondition:* `qa_filter dataset`
- **Test data (from sheet):** `search: milk`
- **Steps:**
  1. Click in the **Search title...** box and type `milk`.
  2. Click the **Filter** button.
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Type 'milk' in search 2. Submit`
- **Expected (from sheet):** `Only 'Buy milk' shown`
- **What to look for:** Exactly 1 row: `Buy milk`.
- **Screenshot:** after step 2 → `EV_TC-BB-040_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-040):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Tasks** in the top bar to clear all filters before the next test.

### TC-BB-041 — Category + status + search combined

- **What this checks:** All three filters together show only tasks that match all of them.
  - *Decision table*: each combination of conditions has one fixed outcome, and this test is one column of that table (like "has ticket AND has ID → may board").
  - *Sheet technique:* Decision table (category x status x search) | *Req:* REQ-15 | *Risk:* R-10
- **Before you start:** Logged in as `qa_filter`, no filters set.
  - *Sheet precondition:* `qa_filter dataset`
- **Test data (from sheet):** `category: Work | status: open | search: Report`
- **Steps:**
  1. Choose `Work` in the **All categories** dropdown (page reloads).
  2. Choose **Open** in the status dropdown (page reloads; check `Work` is still selected).
  3. Type `Report` in the **Search title...** box.
  4. Click **Filter**.
  5. Check that all three choices are still shown in the filter bar, then take the screenshot.
  - *Sheet steps (for reference):* `1. Set all three filters`
- **Expected (from sheet):** `Only 'Report Q4' shown`
- **What to look for:** Exactly 1 row: `Report Q4`.
- **Screenshot:** after step 4 → `EV_TC-BB-041_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-041):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Tasks** in the top bar to clear all filters before the next test.

### TC-BB-042 — Search with no matching title

- **What this checks:** Searching for text that no title contains shows an empty list.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (search no match) | *Req:* REQ-15 | *Risk:* R-10
- **Before you start:** Logged in as `qa_filter`, no filters set.
  - *Sheet precondition:* `qa_filter dataset`
- **Test data (from sheet):** `search: zzz`
- **Steps:**
  1. Type `zzz` in the **Search title...** box.
  2. Click **Filter**.
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Type 'zzz' 2. Submit`
- **Expected (from sheet):** `No tasks shown`
- **What to look for:** No task rows; the table shows the message "**No tasks match your filters.**".
- **Screenshot:** after step 2 → `EV_TC-BB-042_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-042):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Click **Log out**. **Start TC-BB-043 to 050 now, in one sitting, without a break between them.**

### TC-BB-043 — Due yesterday shows Overdue

- **What this checks:** A task whose due date was yesterday is labelled Overdue.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (due = D-1) | *Req:* REQ-19 | *Risk:* R-01
- **Before you start:** Main window, logged out. **Fill in today's date sheet first (Part A step 6), using today's real date.**
  - *Sheet precondition:* `Setup: register qa_dash / Dash123456`
- **Test data (from sheet):** `Create 'U-minus1' due D-1`
  - Type in Username (qa_dash): `qa_dash` (**7 characters**)
  - Type in Password (qa_dash): `Dash123456` (**10 characters**)
- **Steps:**
  1. **Setup.** Go to `http://127.0.0.1:5000/register`, type `qa_dash` / `Dash123456`, click **Register**. You see an empty **My Tasks**.
  2. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  3. Click in the **Title** box and type `U-minus1`.
  4. Leave the **Category** dropdown on **None**.
  5. In the **Due Date** box enter the date **D-1** from your date sheet (Part A step 6).
  6. Click the **Create Task** button. You return to **My Tasks**.
  7. Read the **Urgency** label of the new row and take the screenshot.
  - *Sheet steps (for reference):* `1. Create task 2. Read urgency label`
- **Expected (from sheet):** `Urgency 'Overdue'`
- **What to look for:** `U-minus1`: **Due Date** = your D-1 date, **Urgency** = `Overdue`.
- **Screenshot:** after the last step → `EV_TC-BB-043_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-043):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_dash`. Create each task **once only**; if you make a mistake, use **Edit** to fix it. Extra tasks would break TC-BB-049.

### TC-BB-044 — Due today shows Due Today

- **What this checks:** A task due today (D) should be labelled Due Today.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (due = D, today) | *Req:* REQ-19 | *Risk:* R-01
- **Before you start:** Logged in as `qa_dash`, same sitting and same day as TC-BB-043.
  - *Sheet precondition:* `Logged in as qa_dash`
- **Test data (from sheet):** `Create 'U-today' due D`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `U-today`.
  3. Leave the **Category** dropdown on **None**.
  4. In the **Due Date** box enter the date **D** from your date sheet (Part A step 6).
  5. Click the **Create Task** button. You return to **My Tasks**.
  6. Read the **Urgency** label of the new row and take the screenshot.
  - *Sheet steps (for reference):* `1. Create task 2. Read urgency label`
- **Expected (from sheet):** `Urgency 'Due Today'`
- **What to look for:** `U-today`: **Due Date** = your D date, **Urgency** = `Due Today`.
- **Screenshot:** after the last step → `EV_TC-BB-044_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-044):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_dash`.

### TC-BB-045 — Due tomorrow shows Due Soon

- **What this checks:** A task due tomorrow (D+1) should be labelled Due Soon.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (due = D+1) | *Req:* REQ-19 | *Risk:* R-01
- **Before you start:** Logged in as `qa_dash`, same sitting and same day as TC-BB-043.
  - *Sheet precondition:* `Logged in as qa_dash`
- **Test data (from sheet):** `Create 'U-plus1' due D+1`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `U-plus1`.
  3. Leave the **Category** dropdown on **None**.
  4. In the **Due Date** box enter the date **D+1** from your date sheet (Part A step 6).
  5. Click the **Create Task** button. You return to **My Tasks**.
  6. Read the **Urgency** label of the new row and take the screenshot.
  - *Sheet steps (for reference):* `1. Create task 2. Read urgency label`
- **Expected (from sheet):** `Urgency 'Due Soon'`
- **What to look for:** `U-plus1`: **Due Date** = your D+1 date, **Urgency** = `Due Soon`.
- **Screenshot:** after the last step → `EV_TC-BB-045_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-045):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_dash`.

### TC-BB-046 — Due the day after tomorrow shows Due Soon

- **What this checks:** A task due the day after tomorrow (D+2) should be labelled Due Soon.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (due = D+2) | *Req:* REQ-19 | *Risk:* R-01
- **Before you start:** Logged in as `qa_dash`, same sitting and same day as TC-BB-043.
  - *Sheet precondition:* `Logged in as qa_dash`
- **Test data (from sheet):** `Create 'U-plus2' due D+2`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `U-plus2`.
  3. Leave the **Category** dropdown on **None**.
  4. In the **Due Date** box enter the date **D+2** from your date sheet (Part A step 6).
  5. Click the **Create Task** button. You return to **My Tasks**.
  6. Read the **Urgency** label of the new row and take the screenshot.
  - *Sheet steps (for reference):* `1. Create task 2. Read urgency label`
- **Expected (from sheet):** `Urgency 'Due Soon'`
- **What to look for:** `U-plus2`: **Due Date** = your D+2 date, **Urgency** = `Due Soon`.
- **Screenshot:** after the last step → `EV_TC-BB-046_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-046):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_dash`.

### TC-BB-047 — Due 3 days from today shows Upcoming

- **What this checks:** A task due 3 days from today (D+3) should be labelled Upcoming.
  - *Boundary value analysis (BVA)*: mistakes hide at the edges of a rule, so we test just below, on, and just above the limit (like weighing a "max 20 kg" bag at 19, 20 and 21 kg).
  - *Sheet technique:* BVA (due = D+3) | *Req:* REQ-19 | *Risk:* R-01
- **Before you start:** Logged in as `qa_dash`, same sitting and same day as TC-BB-043.
  - *Sheet precondition:* `Logged in as qa_dash`
- **Test data (from sheet):** `Create 'U-plus3' due D+3`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `U-plus3`.
  3. Leave the **Category** dropdown on **None**.
  4. In the **Due Date** box enter the date **D+3** from your date sheet (Part A step 6).
  5. Click the **Create Task** button. You return to **My Tasks**.
  6. Read the **Urgency** label of the new row and take the screenshot.
  - *Sheet steps (for reference):* `1. Create task 2. Read urgency label`
- **Expected (from sheet):** `Urgency 'Upcoming'`
- **What to look for:** `U-plus3`: **Due Date** = your D+3 date, **Urgency** = `Upcoming`.
- **Screenshot:** after the last step → `EV_TC-BB-047_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-047):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_dash`.

### TC-BB-048 — Urgency label changes as the due date moves closer, then Done

- **What this checks:** One task is moved through Upcoming → Due Soon → Due Today → Overdue by editing its date, then completed.
  - *State transition*: the app moves between states (logged out/in, open/done) and we check one move (like a traffic light going green → amber → red).
  - *Sheet technique:* State transition (urgency life cycle) | *Req:* REQ-19, REQ-13 | *Risk:* R-01
- **Before you start:** Logged in as `qa_dash`, same sitting.
  - *Sheet precondition:* `Logged in as qa_dash`
- **Test data (from sheet):** `Create 'U-cycle' due D+3; then edit due to D+2, D, D-1; then toggle done`
- **Steps:**
  1. Click the **+ New Task** button (top right of **My Tasks**). The heading should say **New Task**.
  2. Click in the **Title** box and type `U-cycle`.
  3. Leave the **Category** dropdown on **None**.
  4. In the **Due Date** box enter the date **D+3** from your date sheet (Part A step 6).
  5. Click the **Create Task** button. You return to **My Tasks**.
  6. Read the **Urgency** of `U-cycle` → screenshot **a**.
  7. Click **Edit** on `U-cycle`, change **Due Date** to **D+2**, click **Save Changes**. Read **Urgency** → screenshot **b**.
  8. Click **Edit**, change **Due Date** to **D** (today), click **Save Changes**. Read **Urgency** → screenshot **c**.
  9. Click **Edit**, change **Due Date** to **D-1**, click **Save Changes**. Read **Urgency** → screenshot **d**.
  10. Click the **○** button on `U-cycle`. Read **Urgency** → screenshot **e**.
  - *Sheet steps (for reference):* `1. Create 2. Read label 3. Edit due to D+2, read 4. Edit to D, read 5. Edit to D-1, read 6. Toggle done, read`
- **Expected (from sheet):** `Labels in order: Upcoming -> Due Soon -> Due Today -> Overdue -> Done`
- **What to look for:** The 5 labels, in order, are `Upcoming`, `Due Soon`, `Due Today`, `Overdue`, `Done`. Write all 5 labels you actually saw in Actual, e.g. `Upcoming -> Due Soon -> ... `.
- **Screenshot:** five screenshots `EV_TC-BB-048_<date>_a.png` to `_e.png`
- **Record (Excel row TC-BB-048):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in. `U-cycle` is now done (needed by TC-BB-049).

### TC-BB-049 — Dashboard numbers match the qa_dash tasks

- **What this checks:** The dashboard counters should agree with the 6 tasks you just made.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (known dataset) | *Req:* REQ-20, REQ-19 | *Risk:* R-01
- **Before you start:** Logged in as `qa_dash`, right after TC-BB-048. **Uses the 6 tasks from TC-BB-043 to 048.**
  - *Sheet precondition:* `qa_dash has exactly: U-minus1, U-today, U-plus1, U-plus2, U-plus3 (open) and U-cycle (done just now)`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click **Dashboard** in the top bar.
  2. Read the five boxes: **Total Tasks**, **Open**, **Overdue**, **Due Soon**, **Completed (last 7 days)**.
  3. Take the screenshot.
  - *Sheet steps (for reference):* `1. Open /dashboard`
- **Expected (from sheet):** `Total 6; Open 5; Overdue 1 (U-minus1 only; U-today is Due Today); Due soon 2; Completed in last 7 days 1`
- **What to look for:** Compare each box with the sheet's Expected (sheet → screen: "Total" = **Total Tasks**, "Due soon" = **Due Soon**, "Completed in last 7 days" = **Completed (last 7 days)**). In Actual write all 5 numbers you saw, e.g. `Total 6; Open 5; Overdue ?; Due Soon ?; Completed ?`. Any number different = **Fail**.
- **Screenshot:** after step 2 → `EV_TC-BB-049_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-049):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in.

### TC-BB-050 — Reopening a task updates the dashboard

- **What this checks:** After a done task is reopened, the dashboard numbers change accordingly.
  - *State transition*: the app moves between states (logged out/in, open/done) and we check one move (like a traffic light going green → amber → red).
  - *Sheet technique:* State transition (Done -> Open effect on counters) | *Req:* REQ-20, REQ-13 | *Risk:* R-09
- **Before you start:** **Right after TC-BB-049**, logged in as `qa_dash`.
  - *Sheet precondition:* `After TC-BB-049`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click **Tasks** in the top bar.
  2. Click the **✓** button on `U-cycle` (it turns back to **○**).
  3. Click **Dashboard** in the top bar.
  4. Read all five boxes and take the screenshot.
  - *Sheet steps (for reference):* `1. Toggle U-cycle back to open 2. Open /dashboard`
- **Expected (from sheet):** `Total 6; Open 6; Overdue 2 (U-minus1, U-cycle); Due soon 2; Completed in last 7 days 0`
- **What to look for:** Compare with the Expected; write all 5 numbers you saw in Actual.
- **Screenshot:** after step 3 → `EV_TC-BB-050_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-050):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Stay logged in as `qa_dash`.

### TC-BB-051 — The category list has the four standard categories

- **What this checks:** The New Task form offers exactly Work, Personal, Study and Urgent.
  - *Equivalence partitioning (EP)*: inputs are sorted into groups that should behave the same, so one value tests the whole group (like tasting one spoonful to judge the whole pot).
  - *Sheet technique:* EP (category list) | *Req:* REQ-18 | *Risk:* -
- **Before you start:** Logged in as any user (you are `qa_dash`).
  - *Sheet precondition:* `Logged in as any user`
- **Test data (from sheet):** `-`
- **Steps:**
  1. Click **Tasks**, then **+ New Task**.
  2. Click the **Category** dropdown so it opens.
  3. Take the screenshot with the list open (Cmd+Shift+4 works while the list is open).
  - *Sheet steps (for reference):* `1. Click New task 2. Open the category list`
- **Expected (from sheet):** `Options are exactly Work, Personal, Study and Urgent (an empty/none choice is acceptable)`
- **What to look for:** The choices are **None** plus `Work`, `Personal`, `Study`, `Urgent` (any order). Write the exact list you saw in Actual. A missing, extra or misspelled category = **Fail**.
- **Screenshot:** with the dropdown open → `EV_TC-BB-051_<YYYY-MM-DD>.png`
- **Record (Excel row TC-BB-051):** Status = Pass / Fail / Blocked; Actual Result = what you saw; Evidence = the screenshot file name(s); **Executed On** = today's date; Executed By = `Manual`.
- **Cleanup / next state:** Press Esc, click **Cancel**, then **Log out**. **All 52 done: go to Part C.**

---

## PART C — Wrap-up

### Checklist
- [ ] All 52 rows in **TestCases** have Status `Pass`, `Fail` or `Blocked` (none left as `Not Run`).
- [ ] Every Pass and Fail row has an **Actual Result** that says what you saw (not "ok").
- [ ] Every Pass and Fail row has at least one screenshot named in **Evidence**.
- [ ] Every Blocked row says **why** in Actual Result (for example TC-BB-022).
- [ ] Every screenshot in `01_Black_Box/evidence/` is named `EV_TC-BB-###_YYYY-MM-DD.png` (with `_a`, `_b` ... where a test needs several) and matches the Evidence column exactly.
- [ ] **Executed On** and **Executed By** (`Manual`) are filled on every executed row.
- [ ] No cells in columns A–H, L, M, N were changed, and the Defects sheet is untouched.
- [ ] The workbook is **saved as .xlsx** and **Excel is closed**.
- [ ] `exploratory_notes.md` is saved.

### What to report back to the SQA lead
1. A list of every **Fail** and **Blocked** test, one line each:
   `TC-BB-### | Fail/Blocked | <one-line actual result>`
   for example `TC-BB-044 | Fail | Urgency shows "Overdue" for a task due today (2026-11-05)`.
2. The whole content of `01_Black_Box/evidence/exploratory_notes.md`.
3. The totals: number of Pass, Fail and Blocked (they should add up to 52).

---

## PART D — Tracker (tick as you go)

| TC ID | Session | Short name | Status ☐ | Screenshot ☐ |
|---|---|---|---|---|

| TC-BB-001 | S1 | Register a valid new user (qa_alice) | ☐ | ☐ |
| TC-BB-002 | S1 | Username with 2 characters is rejected | ☐ | ☐ |
| TC-BB-003 | S1 | Username with 3 characters is accepted | ☐ | ☐ |
| TC-BB-004 | S1 | Username with 4 characters is accepted | ☐ | ☐ |
| TC-BB-005 | S1 | Username with 19 characters is accepted | ☐ | ☐ |
| TC-BB-006 | S1 | Username with 20 characters is accepted | ☐ | ☐ |
| TC-BB-007 | S1 | Username with 21 characters is rejected | ☐ | ☐ |
| TC-BB-008 | S1 | Username with a dash and ! is rejected | ☐ | ☐ |
| TC-BB-009 | S1 | Spaces around a username are removed (qa_trim) | ☐ | ☐ |
| TC-BB-010 | S1 | Password with 7 characters is rejected | ☐ | ☐ |
| TC-BB-011 | S1 | Password with 8 characters is accepted | ☐ | ☐ |
| TC-BB-012 | S1 | Password with 9 characters is accepted | ☐ | ☐ |
| TC-BB-013 | S1 | Registering a username that already exists is refused | ☐ | ☐ |
| TC-BB-014 | S1 | Empty registration form cannot be sent | ☐ | ☐ |
| TC-BB-015 | S1 | Both username and password invalid: username error shown | ☐ | ☐ |
| TC-BB-016 | S1 | Log in with the correct password | ☐ | ☐ |
| TC-BB-017 | S1 | Wrong password is rejected | ☐ | ☐ |
| TC-BB-018 | S1 | Unknown username is rejected | ☐ | ☐ |
| TC-BB-019 | S1 | Spaces around the username are ignored at login | ☐ | ☐ |
| TC-BB-020 | S1 | Protected pages send you to the login page | ☐ | ☐ |
| TC-BB-021 | S1 | Logging out really ends the session | ☐ | ☐ |
| TC-BB-022 | S1 | (Only if TC-BB-013 failed) Log in to the duplicate account | ☐ | ☐ |
| TC-BB-023 | S2 | Create a task with every field filled | ☐ | ☐ |
| TC-BB-024 | S2 | A title of only spaces is rejected | ☐ | ☐ |
| TC-BB-025 | S2 | An empty title cannot be sent | ☐ | ☐ |
| TC-BB-026 | S2 | A 300-character title is saved in full | ☐ | ☐ |
| TC-BB-027 | S2 | HTML-like characters in a title are shown as plain text | ☐ | ☐ |
| TC-BB-028 | S2 | Create a task with only a title | ☐ | ☐ |
| TC-BB-029 | S2 | Edit a task's title, category and due date | ☐ | ☐ |
| TC-BB-030 | S2 | Editing a title to only spaces is rejected | ☐ | ☐ |
| TC-BB-032 | S2 | Mark an open task as done | ☐ | ☐ |
| TC-BB-033 | S2 | Reopen a done task | ☐ | ☐ |
| TC-BB-034 | S2 | An overdue task shows Done once completed | ☐ | ☐ |
| TC-BB-035 | S2 | Delete a task after confirming | ☐ | ☐ |
| TC-BB-036 | S2 | Cancelling a delete keeps the task | ☐ | ☐ |
| TC-BB-031 | S2 | You cannot open another user's task by typing its address | ☐ | ☐ |
| TC-BB-052 | S2 | Your list never shows another user's tasks | ☐ | ☐ |
| TC-BB-037 | S3 | Filter by category Work | ☐ | ☐ |
| TC-BB-038 | S3 | Filter by status Open | ☐ | ☐ |
| TC-BB-039 | S3 | Filter by status Done | ☐ | ☐ |
| TC-BB-040 | S3 | Search titles for "milk" | ☐ | ☐ |
| TC-BB-041 | S3 | Category + status + search combined | ☐ | ☐ |
| TC-BB-042 | S3 | Search with no matching title | ☐ | ☐ |
| TC-BB-043 | S3 | Due yesterday shows Overdue | ☐ | ☐ |
| TC-BB-044 | S3 | Due today shows Due Today | ☐ | ☐ |
| TC-BB-045 | S3 | Due tomorrow shows Due Soon | ☐ | ☐ |
| TC-BB-046 | S3 | Due the day after tomorrow shows Due Soon | ☐ | ☐ |
| TC-BB-047 | S3 | Due 3 days from today shows Upcoming | ☐ | ☐ |
| TC-BB-048 | S3 | Urgency label changes as the due date moves closer, then Done | ☐ | ☐ |
| TC-BB-049 | S3 | Dashboard numbers match the qa_dash tasks | ☐ | ☐ |
| TC-BB-050 | S3 | Reopening a task updates the dashboard | ☐ | ☐ |
| TC-BB-051 | S3 | The category list has the four standard categories | ☐ | ☐ |
