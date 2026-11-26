# 03 — Black-Box Test Design (Project Week 1)

**Project:** PyTodo Pro — Independent SQA Evaluation (TEB3433/TFB3433, Sept 2026)
**Date:** 2026-11-04 | **Status:** Designed, not yet executed. Expected results were written before execution, from the documented spec (oracle rule in 01_Application_Overview).
**Test cases:** 52 (TC-BB-001 to TC-BB-052) — full detail in `07_Test_Management/PyTodo_QA_Master.xlsx`, sheet TestCases.

## 1. Technique justification

| Technique | Why it fits PyTodo Pro | Applied to |
|---|---|---|
| Equivalence Partitioning (EP) | Inputs fall into classes that should behave the same (valid/invalid username, empty/whitespace/long title, filter values) | F-01, F-02, F-03, F-04, F-06, F-07, F-10, F-11 |
| Boundary Value Analysis (BVA) | Rules with numeric or date edges: username 3-20, password at least 8, due date relative to today | F-01, F-08 |
| Decision table | Outcome depends on combined conditions: registration (3 conditions), login (2), filters (3) | F-01, F-02, F-07 |
| State transition | Features with meaningful states: session (logged out/in), task (open/done), urgency over time | F-02, F-05, F-08, F-09, F-11 |

## 2. Equivalence partitions

| Input | Valid classes | Invalid classes | Test cases |
|---|---|---|---|
| Username (register) | 3-20 chars of letters/digits/_; surrounding spaces (stripped) | <3 chars; >20 chars; other characters; empty; already taken | 001, 003-009, 013, 014 |
| Password (register) | >= 8 chars | < 8 chars; empty | 001, 010-012, 014 |
| Login credentials | existing user + correct password; username with spaces | wrong password; unknown user | 016-019 |
| Task title | normal text; very long (300 chars); HTML special characters | empty; whitespace only | 023-028, 030 |
| Optional task fields | with category/date; without category/date | - | 023, 028 |
| Task ownership | own task | another user's task | 031, 052 |
| Status filter | open; done | - | 038, 039 |
| Search text | matches; no match | - | 040, 042 |


## 3. Boundary values

| Rule | Boundary | Values tested | Expected | Test cases |
|---|---|---|---|---|
| Username length 3-20 (REQ-02) | Lower = 3 | 2 / 3 / 4 | reject / accept / accept | 002, 003, 004 |
| Username length 3-20 (REQ-02) | Upper = 20 | 19 / 20 / 21 | accept / accept / reject | 005, 006, 007 |
| Password at least 8 (REQ-03) | Lower = 8 | 7 / 8 / 9 | reject / accept / accept | 010, 011, 012 |
| Urgency vs today (REQ-19) | Today = D | D-1 / D / D+1 / D+2 / D+3 | Overdue / Due Today / Due Soon / Due Soon / Upcoming | 043-047 |

D = the execution date. Record the real calendar dates used in the Test Data column when executing.

**Not covered by black-box:** the 'completed in last 7 days' boundary (REQ-21). The UI always records completion time as 'now', so a task completed exactly 7 days ago cannot be created through the UI without waiting a week. This boundary is covered in white-box testing (Stage 4) using the function's injectable `now` parameter.

## 4. Decision tables

### Registration (F-01)

| Condition / Action | Rule 1 | Rule 2 | Rule 3 | Rule 4 | Rule 5 |
|---|---|---|---|---|---|
| C1 Username valid | Y | N | Y | Y | N |
| C2 Password valid | Y | - | N | Y | N |
| C3 Username not taken | Y | - | - | N | - |
| A1 Create account + log in | X |  |  |  |  |
| A2 Show username error |  | X |  |  | X |
| A3 Show password error |  |  | X |  |  |
| A4 Reject as duplicate |  |  |  | X |  |
| Test case | 001 | 002, 008 | 010 | 013 | 015 |


### Login (F-02)

| Condition / Action | Rule 1 | Rule 2 | Rule 3 |
|---|---|---|---|
| C1 User exists | Y | Y | N |
| C2 Password correct | Y | N | - |
| A1 Log in, show task list | X |  |  |
| A2 'Invalid username or password.' |  | X | X |
| Test case | 016 | 017 | 018 |


### Task list filters (F-07) — representative rules from 2 x 3 x 2 = 12 combinations

| Category | Status | Search | Expected (qa_filter dataset) | Test case |
|---|---|---|---|---|
| Work | all | - | Report Q4, Report draft | 037 |
| all | open | - | Report Q4, Buy milk | 038 |
| all | done | - | Report draft, Read chapter 5 | 039 |
| all | all | milk | Buy milk | 040 |
| Work | open | Report | Report Q4 | 041 |
| all | all | zzz | (none) | 042 |


## 5. State transition models

### Session (F-02, F-11)
```
                 login OK / register OK
  [Logged out] ------------------------------> [Logged in]
     |   ^  ^                                       |
     |   |  +---------------- logout --------------+
     |   +-- login fails (stay)
     +-- open protected page -> redirect to /login (stay)
```
| From | Event | To | Test case |
|---|---|---|---|
| Logged out | Open /, /tasks/new, /dashboard | Logged out (redirect to /login) | 020 |
| Logged out | Login OK | Logged in | 016 |
| Logged out | Login fails | Logged out | 017, 018 |
| Logged in | Logout, then revisit / and press Back | Logged out | 021 |


### Task status (F-05)
```
  [Open] --toggle--> [Done]      urgency label becomes 'Done'
  [Done] --toggle--> [Open]      urgency recalculated from due date
```
| From | Event | To | Test case |
|---|---|---|---|
| Open (No due date) | toggle | Done | 032 |
| Done | toggle | Open (No due date) | 033 |
| Open (Overdue) | toggle | Done | 034 |
| Done | toggle | Open: dashboard counters update | 050 |


### Urgency life cycle (F-08) — simulated by editing the due date
```
 [Upcoming] -> [Due Soon] -> [Due Today] -> [Overdue]      any state --toggle--> [Done]
   D+3+         D+1..D+2        D             < D
```
Test case: 048.

## 6. Test data and accounts

| Account | Password | Created in | Used for |
|---|---|---|---|
| qa_alice | Alice12345 | TC-BB-001 | Login, create/edit/toggle/delete tests |
| qa_bob | Bob1234567 | TC-BB-031 setup | Ownership tests |
| qa_filter | Filter1234 | TC-BB-037 setup | Filter/search dataset |
| qa_dash | Dash123456 | TC-BB-043 setup | Urgency and dashboard dataset |
| q3a, q4ab, qa_len19_..., qa_len20_..., qa_trim, qa_pw8, qa_pw9 | Valid12345 / as stated | Registration BVA/EP | Boundary checks |

These are throwaway local test accounts; the passwords are test data, not real credentials. If tests are re-run on the same database, add a suffix (e.g. qa_alice2) because usernames persist.

## 7. Execution order

1. Registration 001-015 (log out after each successful registration) 2. Login/session 016-022 3. qa_alice tasks 023-030, 032-036 4. qa_bob setup + 031, 052 5. qa_filter 037-042 6. qa_dash 043-050 7. 051.
