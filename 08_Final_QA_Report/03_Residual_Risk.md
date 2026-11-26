# Residual Risk Assessment

| Item | Value |
|---|---|
| Document | 03_Residual_Risk.md – Stage 10A (brief Week 8), 2026-11-12 |
| Brief basis | Week 8: "Identify residual risks and important untested areas"; deliverable "Residual risk assessment" (p.5) |
| Data | Risks sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx): Stage 2 columns D–G (unchanged), column K "Observed" (tests and Open defects per risk, Stage 9B) and the residual columns L–Q added in Stage 10A |
| App version | Folder fingerprint `c9037094…a3ab`, unchanged since the baseline; no fixed version was supplied, so every defect below is still Open |

STQA0910 s.12: "traceability of test results to risks can be used to evaluate residual risk". Residual risk here means the risk that remains **in the version we evaluated**, after all testing (Stages 3–8), with no fixes applied.

## 1. Re-scoring rule

The scale is the same as in Stage 2: Likelihood (L) 1–3 × Impact (I) 1–3; level High ≥ 6, Medium 3–5, Low 1–2.

| Part | Rule | Why |
|---|---|---|
| Residual L | **3** if an Open defect shows the risk on an ordinary path (the normal UI, or one ordinary request that needs no special skill). **2** if every confirming defect needs an exact boundary or timing, or there is no defect but degradation was observed. **Stage 2 L − 1** if the risk was tested and nothing was observed. | A confirmed, unfixed defect makes the failure certain on that path. Testing without a finding lowers the likelihood, but it does not remove it. |
| Residual I | The highest **Final Severity** among the confirming Open defects: Critical or Major = 3, Moderate = 2, Minor = 1. If no defect confirms the risk, the Stage 2 impact is kept. | Uses the agreed severity scale (workbook README; 01_Test_Plan §14) instead of a new judgement. |
| Score / level | Workbook formulas: N = L × M, O = level, P = Up / Down / Same against Stage 2. | Same thresholds as Stage 2, so the two scores can be compared. |

## 2. Stage 2 vs residual

| Risk | Risk (short) | Observed (tests; Open defects) | Stage 2 L × I | Residual L × I | Residual level | Change | Reason |
|---|---|---|---|---|---|---|---|
| R-01 | Urgency labels wrong | 18 TCs (13 Pass, 5 Fail); DEF-006 | 3 × 3 = 9 High | 3 × 3 = 9 | High | Same | Every task due today is labelled Overdue (ordinary path); DEF-006 Major. |
| R-02 | Delete another user's tasks via API | 5 TCs (4 Pass, 1 Fail); DEF-028 | 3 × 3 = 9 High | 3 × 3 = 9 | High | Same | One ordinary API DELETE with another user's (sequential) task ID deletes it; DEF-028 Critical. |
| R-03 | Injection (SQL in search, HTML/script in title) | 6 TCs (1 Pass, 5 Fail); DEF-005, DEF-022 | 3 × 3 = 9 High | 3 × 3 = 9 | High | Same | An apostrophe in a normal search already breaks the API query, and an injection payload read other users' tasks (DEF-022 Critical); stored HTML through the normal form (DEF-005 Major). |
| R-04 | Duplicate usernames | 4 TCs (1 Pass, 3 Fail); DEF-002 | 3 × 3 = 9 High | 3 × 3 = 9 | High | Same | Registering an existing username through the normal form succeeds; DEF-002 Major. |
| R-05 | 8-character password rejected | 12 TCs (7 Pass, 5 Fail); DEF-001 | 3 × 2 = 6 High | 3 × 2 = 6 | High | Same | Any 8-character password is refused (the hallway participant hit it); DEF-001 Moderate. |
| R-06 | "Completed in last 7 days" boundary | 10 TCs (8 Pass, 2 Fail); DEF-007, DEF-008 | 3 × 2 = 6 High | **2** × 2 = 4 | Medium | **Down** | Both defects occur only at an exact instant (exactly N days ago; completed 0 s ago), so L drops to 2; both Moderate. |
| R-07 | Invalid task data accepted or crashes pages | 25 TCs (5 Pass, 20 Fail); DEF-003, 004, 017, 019, 020, 021, 027 | 2 × 3 = 6 High | **3** × 3 = 9 | High | **Up** | A spaces-only title passes the normal web form (DEF-003); a bad due date sent directly makes the user's list and dashboard fail on every later request (DEF-017 Major). 20 of the 25 TCs failed. |
| R-08 | Session/configuration weaknesses | 14 TCs (10 Pass, 4 Fail); DEF-018, 029, 031 | 2 × 3 = 6 High | **3** × 3 = 9 | High | **Up** | Debug mode and the hard-coded SECRET_KEY are present in every run as supplied (DEF-018, DEF-031); a saved cookie still works after every logout (DEF-029); all Major. |
| R-09 | Completion state inconsistent | 6 TCs (4 Pass, 2 Fail); DEF-006, DEF-023 | 2 × 2 = 4 Medium | **3 × 3** = 9 | High | **Up** | DEF-006 (Major, also under R-01) is on the ordinary path; DEF-023 (Moderate) needs an API request with `done` = "false"/"no". DEF-006 stays linked to both R-01 and R-09 (Section 5). |
| R-10 | Filter/search/pagination wrong | 15 TCs (12 Pass, 3 Fail); DEF-022, DEF-025 | 2 × 2 = 4 Medium | **3 × 3** = 9 | High | **Up** | An ordinary search text with an apostrophe returns 500 on the API (DEF-022 Critical); an unknown status value is ignored (DEF-025 Minor). |
| R-11 | Usability/accessibility barriers | 22 TCs (15 Pass, 7 Fail); DEF-009..012, 014..016 | 2 × 2 = 4 Medium | **3** × 2 = 6 | High | **Up** | Seven WCAG 2.2 AA failures affect every form and the task list for keyboard and screen-reader users; all Moderate under rule R10. |
| R-12 | Cross-browser inconsistency | 7 TCs (5 Pass, 2 Fail); DEF-016 | 2 × 2 = 4 Medium | **3** × 2 = 6 | High | **Up** | No viewport meta tag, so every narrow screen gets the desktop layout (DEF-016 Moderate); seen in responsive emulation only, no real devices. |
| R-13 | Slow responses under load | 6 TCs (6 Pass, 0 Fail); no defect | 2 × 2 = 4 Medium | 2 × 2 = 4 | Medium | Same | No defect, and no documented target (NFR-04). L stays 2 because degradation was observed on the dev server: login p95 684 ms at 50 VUs, and under stress p95 went above 5 s from about 83 VUs. |
| R-14 | Categories readable without login | 1 TC (0 Pass, 1 Fail); DEF-030 | 3 × 1 = 3 Medium | 3 × 1 = 3 | Medium | Same | GET /api/categories answers without a session on every call; DEF-030 Minor. |

**Totals:**
- **Stage 2:** 8 High, 6 Medium, 0 Low.
- **Residual:** **11 High, 3 Medium, 0 Low**.
- **Changes:** 6 up (R-07 to R-12), 1 down (R-06), 7 the same.
- **Confirmed by an Open defect:** 13 of 14 risks; R-13 is the exception.

Chart: [charts/c5_residual_risk.png](charts/c5_residual_risk.png). Each workbook row carries the same reason in column Q.

**How to read the increase.** The Stage 2 scores were estimates made from reading the documentation and code before any test was run. Six risks rose because testing turned a possible failure into an observed one:
- **R-07, R-08:** likelihood rose from 2 to 3.
- **R-09, R-10:** a Major or Critical defect also falls under these risks.

Only R-06 fell, because its defects need an exact instant to occur.

## 3. Residual risks that matter most

Ranked by residual score, then by the Final Severity of the defects behind them:

1. **Cross-user data exposure and loss (R-02, R-03, R-10).**
   - Any logged-in user can delete another user's task through the API (DEF-028).
   - A search payload can read other users' tasks (DEF-022).
   - These are the only two Critical defects. Both break the documented rule that "a user can only view and change their own tasks" (REQ-08).
2. **Session and configuration (R-08).**
   - The session cannot be revoked: a cookie copied before logout still works after it (DEF-029).
   - The signing key is in the source (DEF-031), so anyone who reads the code can sign a valid session cookie. Forging was not exercised (Stage 7 decision D3).
   - Debug pages expose source code and tracebacks (DEF-018).
3. **Invalid data and crashes (R-07).**
   - Missing server-side validation lets bad data in.
   - One bad due date makes the user's own list and dashboard fail on every later request (DEF-017). A workaround is to delete the task by ID through the API.
4. **Core functional rules (R-01, R-04, R-05).** These are visible to every user and have no workaround inside the app:
   - Tasks due today are shown as Overdue (DEF-006).
   - Duplicate accounts are allowed (DEF-002).
   - The documented minimum password length of 8 is refused (DEF-001).
5. **Accessibility and mobile layout (R-11, R-12).** Seven WCAG 2.2 AA failures and no mobile layout. These exclude keyboard, screen-reader and small-screen users rather than corrupting data.

**Lower residual risks:**
- **R-06:** boundary instants of the 7-day counter.
- **R-13:** performance on the supplied dev server. There is no target, and no errors occurred under load.
- **R-14:** category names readable without login. The data is fixed and not personal.

## 4. Important untested or partly tested areas

Testing can show that defects are present, not that they are absent. In these areas we have little or no evidence either way, so the residual risk is **unknown** rather than low.

| Area | What was not done | Why | Risk it leaves |
|---|---|---|---|
| Session forging with the hard-coded key | A cookie was not signed with the known SECRET_KEY | Out of scope for course-safe testing (Stage 7 decision D3) | R-08: full account takeover is likely but not demonstrated |
| Authenticated dynamic scan | ZAP passive scan (OC-016) not run; no active scanning | Optional and out of time; active scanning not allowed (brief W5) | Unknown injection or header issues outside the 16 TC-SEC |
| HTTPS / transport | Secure cookie, HSTS, TLS not testable | The app is served over plain HTTP (OC-011) | R-08 in any deployed setting |
| app.py structure | Coverage measured on helpers.py only (31/31 statements, 18/18 branches) | Brief W2: selected units only | Route logic is covered by black-box and API tests only; there is no structural measure |
| Production-like performance | Dev server, one shared M1 CPU, 5 users × 200 tasks, one run per scenario, no target | Supplied start method; no NFR target | R-13 on a real server and with real data volumes is unknown |
| Real mobile devices, Windows, Linux | Responsive emulation at 375/768 px only; macOS only | Out of scope (plan §5) | R-12 on phones and other OSs |
| Screen readers other than VoiceOver; WCAG SCs outside the selected set | No NVDA/JAWS; SC 2.4.1, 2.5.8, 3.2.2 recorded as observations only | Scope (plan §5) | R-11 may be larger than measured |
| Concurrency and data integrity | No tests of simultaneous edits, DB locking or backup/restore of `pytodo_pro.db` | Not in the brief's weekly activities | Lost updates or a locked DB under concurrent writes |
| Usability depth | One walkthrough and one hallway participant, known to the team; memorability not measurable | Time and course scope | Usability findings are indicative only |
| Fixed version | No fixed build supplied; no confirmation or retest | Independent evaluation (brief p.1) | Fixes and their side effects are untested; the regression suite is ready ([01_Final_QA_Report.md §5](01_Final_QA_Report.md)) |

## 5. Decisions and notes (Stage 10B)

- **R-09 and DEF-006 (decided in Stage 10B).** DEF-006 stays linked to both R-01 and R-09 because it fails tests under both risks: the urgency label of a task due today (TC-BB-048, R-01) and the dashboard after a task is reopened (TC-BB-050, R-09; automated as AT-017), where the reopened task due today is counted as overdue. Without DEF-006, R-09 would be 2 × 2 = 4 Medium.
- **Column K text.** The Stage 9B "Observed" cells used to end with "Not re-scored (Week 8)". In Stage 10B that phrase was replaced by a pointer to this document (Risks columns L–Q); the counts in column K are unchanged.
