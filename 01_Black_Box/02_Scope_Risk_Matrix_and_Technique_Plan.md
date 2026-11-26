# 02 — Initial Test Scope, Risk Matrix and Technique Plan

**Project:** PyTodo Pro — Independent SQA Evaluation (TEB3433/TFB3433, Sept 2026)
**Stage:** 2 (Project Week 1 deliverable: initial test scope/risk matrix)
**Date:** 2026-11-04 | **Status:** Initial — re-scored after testing in the final report (residual risk)

## 1. Scope

| In scope | Out of scope (and why) |
|---|---|
| All 11 features (F-01 to F-11), web UI and JSON API | Modifying or fixing PyTodo Pro (project rule) |
| Functional, GUI, usability, basic accessibility, compatibility, API, security, performance testing | Uncontrolled penetration testing (brief, Week 5) |
| Browsers: Chrome, Safari, Firefox, Edge on macOS 26.5 (Apple M1) | Windows/Linux/mobile devices (not available; stated as a limitation) |
| Local instance at http://127.0.0.1:5000 with Flask development server | Production deployment, scaling, backup/recovery (no such environment exists) |
| White-box testing of selected units (helpers.py first, as the README suggests) | Exhaustive structural testing of the whole app (brief, Week 2) |


## 2. Risk scoring method

Risk-based testing prioritises effort by business risk, technical complexity and failure impact (STQA03). Each risk gets **Likelihood (L)** x **Impact (I)** on a 1-3 scale.

| Score | Likelihood meaning | Impact meaning |
|---|---|---|
| 1 | Unlikely: simple code, no warning signs | Minor: cosmetic or easily worked around |
| 2 | Possible: some complexity or untested input paths | Moderate: wrong result or confusing behaviour |
| 3 | Likely: spec/code mismatch or known unsafe pattern seen in code | Major: data loss, security breach, crash, or core feature wrong |

**Level:** 6-9 = High, 3-5 = Medium, 1-2 = Low. Likelihood uses static code reading (recon); every risk must still be confirmed or rejected by test execution.

## 3. Initial risk matrix (sorted by score)

| Risk ID | Risk | Features | L | I | Score | Level | Basis (evidence) | Planned techniques | Brief week |
|---|---|---|---|---|---|---|---|---|---|
| R-01 | Urgency labels are wrong (especially tasks due today), so users miss deadlines and dashboard counts are wrong. | F-08, F-09 | 3 | 3 | 9 | High | Spec vs code mismatch (helpers.py:19 vs 33-34); time-dependent logic; drives dashboard. | EP, BVA, State transition, White-box | W1, W2 |
| R-02 | A user can delete another user's tasks through the API. | F-06, F-11 | 3 | 3 | 9 | High | Unscoped delete (app.py:458-459). Data loss across accounts. | API, Security (STRIDE) | W4, W5 |
| R-03 | Injection through search (SQL) or task title (script/XSS). | F-07, F-03 | 3 | 3 | 9 | High | f-string SQL (app.py:379); title rendered with \|safe (index.html:44, from recon). | Security, API, GUI | W4, W5 |
| R-04 | Duplicate usernames break login and account identity. | F-01, F-02 | 3 | 3 | 9 | High | No uniqueness check (app.py:150) or constraint (app.py:60); login takes first match (app.py:170). | EP, Decision table, API | W1, W4 |
| R-05 | A valid 8-character password is rejected at registration. | F-01 | 3 | 2 | 6 | High | Spec says at least 8 (helpers.py:44); code uses > 8 (helpers.py:49). | BVA, White-box | W1, W2 |
| R-06 | 'Completed in last 7 days' counter excludes tasks completed exactly 7 days ago. | F-09 | 3 | 2 | 6 | High | Spec says inclusive (helpers.py:63-65); code uses < n (helpers.py:75). | BVA, White-box | W1, W2 |
| R-07 | Invalid task data is accepted or crashes pages (empty title, bad date format, unknown category). | F-03, F-04, F-07 | 2 | 3 | 6 | High | No server-side checks on web create (app.py:231-234), web edit (app.py:256-259) and API PUT (app.py:434-437); dates parsed later (helpers.py:31). | EP, API negative, UI vs API comparison | W1, W4 |
| R-08 | Session/configuration weaknesses (hard-coded secret key, debug mode, no CSRF tokens). | F-02, F-11 | 2 | 3 | 6 | High | Hard-coded SECRET_KEY (app.py:28); debug=True (app.py:482); no CSRF field (recon). | STRIDE, Security | W5 |
| R-09 | Completion state is inconsistent (completed_at not set/cleared correctly; non-boolean 'done' values via API). | F-05 | 2 | 2 | 4 | Medium | done uses bool() of any JSON value (app.py:438-447). | State transition, API | W1, W4 |
| R-10 | Filtering, search or pagination returns wrong results. | F-07 | 2 | 2 | 4 | Medium | Multiple combinable conditions; page/per_page accept any integer (app.py:358-382). | EP, Decision table, BVA, API | W1, W4 |
| R-11 | Usability or accessibility barriers on forms and pages. | All UI | 2 | 2 | 4 | Medium | Forms use only 'required' (recon); no prior accessibility review. | GUI checklist, Usability, WCAG review | W3 |
| R-12 | Inconsistent behaviour across browsers (date input, layout). | F-03, F-04, All UI | 2 | 2 | 4 | Medium | type='date' input renders differently per browser. | Compatibility matrix | W3 |
| R-13 | Slow responses under load on busy pages/endpoints. | F-07, F-09 | 2 | 2 | 4 | Medium | Flask development server; dashboard computes urgency per task row. | Performance (controlled) | W5 |
| R-14 | Category list readable without login, contrary to README. | F-10, F-11 | 3 | 1 | 3 | Medium | No login check on /api/categories (app.py:347-351). | API, Security | W4, W5 |


### Heat map

```
            Impact 1     Impact 2              Impact 3
L3 Likely   R-14         R-05 R-06             R-01 R-02 R-03 R-04
L2 Possible              R-09 R-10 R-11        R-07 R-08
                         R-12 R-13
L1 Unlikely
```

## 4. Black-box technique plan (Week 1)

Y = technique applied. Justification: EP for every input with distinct valid/invalid classes; BVA wherever a rule has a numeric or date edge; decision tables where combined conditions decide the outcome; state transition where the feature has meaningful states.

| Feature | Equivalence Partitioning | Boundary Value Analysis | Decision table | State transition |
|---|---|---|---|---|
| F-01 Registration | Y | Y (username 2/3/4, 19/20/21 chars; password 7/8/9 chars) | Y (username valid x password valid x username taken) | - |
| F-02 Login & Logout | Y | - | Y (user exists x password correct) | Y (Logged out -> Logged in -> Logged out; access after logout) |
| F-03 Create Task | Y (title empty / spaces / normal / very long; date valid / invalid / none) | - | - | - |
| F-04 Edit Task | Y | - | - | - |
| F-05 Complete / Reopen | - | - | - | Y (Open <-> Done; completed_at set/cleared; urgency -> Done) |
| F-06 Delete Task | Y | - | - | - |
| F-07 View / Filter / Search | Y (status open/done/empty/invalid; category valid/invalid) | API week (page/per_page 0, 1, -1) | Y (category x status x search) | - |
| F-08 Urgency | Y (no date / past / today / 1-2 days / 3+ days / invalid) | Y (today-1, today, today+1, +2, +3) | - | Y (Upcoming -> Due Soon -> Due Today -> Overdue; Done override) |
| F-09 Dashboard | Y | Y (completed 6d23h, exactly 7d, 7d+1s ago) | - | - |
| F-10 Categories | Y | - | - | - |
| F-11 Access Control | Y (logged in / logged out) | - | - | Y (session states) |


## 5. Priorities for execution

1. High risks first: R-01 to R-08 (urgency, data isolation, injection, duplicate users, password and 7-day boundaries, invalid data, session weaknesses).
2. Medium risks next: R-09 to R-14.
3. Every planned test case links back to a Risk ID and Req ID in the master workbook (`07_Test_Management/PyTodo_QA_Master.xlsx`).
