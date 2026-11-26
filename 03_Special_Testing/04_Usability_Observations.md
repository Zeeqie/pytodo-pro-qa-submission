# Usability Observations (Stage 5)

Usability is recorded as observations, not pass/fail test cases (R7). Each observation is tagged with one brief category and one Nielsen dimension. Subjective points that fail no source become improvement recommendations (IMP-###). Points that fail a cited source become defects (DEF-###, Defects sheet) per R4.

- **Brief categories** (Brief W3: "Evaluate ease of navigation, feedback, consistency, error prevention and understandability."): Ease of navigation, Feedback, Consistency, Error prevention, Understandability.
- **Nielsen dimensions** (STQA06, Nielsen's 5 dimensions): Learnability, Efficiency, Memorability, Errors, Satisfaction.

## Observation log (UO-###)

Template, one row per observation (filled in during S4):

| UO ID | Date | Screen | Observation (what was seen, factual) | Brief category | Nielsen dimension | Source (if any) | Outcome (DEF-### / IMP-### / none) | Evidence |
|---|---|---|---|---|---|---|---|---|
| UO-001 | 2026-11-07 | New task / Task list | The due date is typed day-first (dd/mm/yyyy, e.g. 10/11/2026) but the task list shows it as yyyy-mm-dd (2026-11-10). | Consistency | Learnability | – | none | EV_S1_new_2026-11-07_b.png; EV_S1_new_2026-11-07_a.png |
| UO-002 | 2026-11-07 | Task list (after create, edit, delete) | No success message (banner) is shown after create, edit or delete; the outcome is visible only as the changed list (TC-GUI-006). | Feedback | Satisfaction | – | IMP-001 | EV_S1_new_2026-11-07_a.png; EV_S1_edit_2026-11-07_a.png |
| UO-003 | 2026-11-07 | Register, Login | After a rejected register or login, both fields (username and password) are empty; the user must retype everything (TC-GUI-001, TC-ACC-008). | Error prevention (error recovery) | Errors | – | none | EV_TC-ACC-008_2026-11-08_a.png; EV_TC-ACC-008_2026-11-08_b.png |
| UO-004 | 2026-11-07 | Task list | The done/open toggle shows only the symbol ○ or ✓, with no text saying what it does. | Understandability | Learnability | – | DEF-014 (related) | EV_S1_tasks_2026-11-07.png |
| UO-005 | 2026-11-07 | Task list | Search is case-insensitive: searching "s1" found "S1 form task edited" (TC-GUI-001). Positive. | Ease of navigation | Efficiency | – | none | EV_S1_tasks_2026-11-07.png |
| UO-006 | 2026-11-07 | Task list, New task, Edit task | Secondary buttons use two styles: Filter is teal, Cancel is grey (TC-GUI-007). | Consistency | Learnability | – | IMP-002 | EV_S1_tasks_2026-11-07.png; EV_S1_new_2026-11-07_b.png |
| UO-007 | 2026-11-07 | Task list | The delete confirmation "Delete this task?" does not name the task. In the first keyboard run (TC-ACC-003) 'Seed done' was deleted by mistake; it was re-created and the run repeated on 2026-11-08. | Error prevention | Errors | – | none | EV_TC-GUI-002_2026-11-07_a.png |
| UO-008 | 2026-11-08 | Task list | Searching 'zzz' shows "No tasks match your filters."; there is no control to clear the filters. The message itself is clear. Positive. | Feedback | Errors | – | none | EV_S4_tasks_2026-11-08.png |
| UO-009 | 2026-11-08 | New task | Cancel returns to the task list; nothing is saved and no message is shown. | Ease of navigation | Efficiency | – | none | not captured (observation only) |
| UO-010 | 2026-11-08 | Task list | A newly created task appears at the top of the list; no label or control shows the sort order. | Understandability | Learnability | – | none | EV_TC-CMP-001_2026-11-08_a.png |
| UO-011 | 2026-11-08 | Dashboard | The counter cards are not clickable; only the top-menu "Tasks" link leads back to the list. | Ease of navigation | Efficiency | – | IMP-003 | EV_S1_dashboard_2026-11-07.png |
| UO-012 | 2026-11-08 | Log out | After Log out, the browser Back button shows the task list with the task titles visible; clicking any control goes to /login. The session has ended (REQ-06 met); the visible page is the browser's cached copy. Security aspect left to Stage 7 (NFR-01, recon lead L26). | Understandability | Errors | REQ-06 (met); NFR-01 (Stage 7) | IMP-004 | EV_S4_logout_2026-11-08_a.png; EV_S4_logout_2026-11-08_b.png |
| UO-013 | 2026-11-08 | Login | A wrong password shows "Invalid username or password." without naming the field. Positive (does not reveal which field was wrong); field clearing is UO-003. | Feedback | Errors | – | none | not captured (observation only) |
| UO-014 | 2026-11-08 | Edit task | The Edit form is pre-filled with the saved values (Title 'Seed upcoming', Category Personal, Due 13/11/2026). Positive. | Consistency | Efficiency | – | none | EV_S4_edit_2026-11-08.png |
| UO-015 | 2026-11-08 | Register (hallway H1) | An 8-character password was refused with "Password must be at least 8 characters." while the hint reads "(min 8 characters)"; P1 was confused and both fields were cleared. | Error prevention | Errors | REQ-03 | DEF-001 (linked); UO-003 | EV_S4_register_2026-11-08.png |
| UO-016 | 2026-11-08 | Task list (hallway) | A new account with no tasks and no filters set shows "No tasks match your filters." | Feedback | Learnability | – | IMP-005 | EV_S4_tasks_2026-11-08_b.png |
| UO-017 | 2026-11-08 | Task list (hallway H4) | P1 did not find the ○ done toggle at first. | Understandability | Learnability | – | UO-004, DEF-014 (linked) | EV_S4_tasks_2026-11-08_c.png |
| UO-018 | 2026-11-08 | Task list / Dashboard (hallway H4) | To find "completed this week", P1 filtered Status = Done; P1 did not find the Dashboard until hinted. | Ease of navigation | Learnability | – | IMP-006 | EV_S4_dashboard_2026-11-08.png |
| UO-019 | 2026-11-08 | Register (hallway) | One password field, no confirm-password field and no show-password control; P1 suggested both. | Error prevention | Errors | – | IMP-007, IMP-008 | EV_S4_register_2026-11-08.png |

Further observation (not a UO row, no screen behaviour): VoiceOver announces "invalid data" on the empty required Title field of the New task form before any input (TC-ACC-007).

Rules: one observation per row; describe what happened, not an opinion; quote on-screen text exactly; link existing defects (DEF-004/005/006) instead of repeating them.

## Improvement recommendations (IMP-###)

Not defects; not in the Defects sheet.

| IMP ID | From UO | Recommendation | Benefit (Nielsen dimension) | Priority (High/Medium/Low) |
|---|---|---|---|---|
| IMP-001 | UO-002 | Show a success confirmation message after create, edit and delete (from TC-GUI-006) | Satisfaction, Errors | Medium |
| IMP-002 | UO-006 | Use one style for secondary buttons (Filter, Cancel) (from TC-GUI-007) | Learnability | Low |
| IMP-003 | UO-011 | Make the dashboard counters link to the matching filtered task list | Efficiency | Low |
| IMP-004 | UO-012 | Send no-cache headers on logged-in pages so that Back after Log out shows no task data | Errors | Medium |
| IMP-005 | UO-016 | Show a separate empty state for "no tasks yet" (e.g. "No tasks yet – click + New Task") | Learnability | Low |
| IMP-006 | UO-018 | Show the completed-this-week count on the task list, or point to the Dashboard from the Done filter | Learnability | Low |
| IMP-007 | UO-019 | Add a confirm-password field on Register | Errors | Low |
| IMP-008 | UO-019 | Add a show/hide password (eye) toggle on Register and Login | Errors | Low |

## Hallway test (R8)

### Protocol

- **Participant:** P1, one person **outside the team** (STQA06, Hallway Testing: asking random people to try the app, "good for quick, unbiased feedback"). Use the teammate only if no one else is available and record that as a limitation. No name recorded.
- **Consent:** explain the purpose ("we are testing the app, not you"), the tasks and that notes are taken; ask for verbal consent and record "consent given: yes/no". No photos of faces, no audio or video recording. Screenshots show the screen only.
- **Account and password privacy (tell P1 before starting):** P1 registers as username **p1_hallway** with a **made-up password, never a password they use anywhere else**. The moderator says only this. The moderator does **not** explain the app's password rule: any problem P1 meets (e.g. an 8-character password being refused, DEF-001) is real evidence and is recorded.
- **Precondition for H3:** after H2 and before H3, the moderator adds two tasks to P1's account ('Call dentist', 'Pay rent') so that the search has something to filter out.
- **Setup:** app running in Chrome (desktop, 100% zoom), on the login page, logged out. The moderator (tester) does not help unless P1 is stuck for more than 2 minutes (counted as a failure for that task).
- **Think aloud:** ask P1 to say what they are looking for and what they expect to happen.
- **Timing:** start when P1 has read the task card, stop when P1 says "done" or gives up.

### Tasks (read to P1 one at a time)

| Task | Task card text | Success criterion |
|---|---|---|
| H1 | "Create an account with the username p1_hallway and a made-up password, then log in." | P1 is logged in and sees the task list |
| H2 | "Add a task called 'Buy milk' in the Personal category, due next Friday." | The task appears in the list with that category and date |
| H3 | Before H3 the moderator adds two tasks to P1's account ('Call dentist', 'Pay rent'). Card: "Find your 'Buy milk' task using the search box." | Only 'Buy milk' is shown |
| H4 | "Mark 'Buy milk' as done, then check how many tasks you completed this week." | Task marked done and P1 reads the dashboard counter |

### Results

| Task | Success (Y/N) | Time (mm:ss) | Errors (count + what) | Hesitations (where) | Notes |
|---|---|---|---|---|---|
| H1 | Y | 01:48 | 1: an 8-character password was refused (DEF-001) and both fields were cleared (UO-003) | after the error | A 9-character password was accepted; P1 logged in (UO-015) |
| H2 | Y | 00:30 | 0 | none | 'Buy Milk', Personal, 2026-11-13 (next Friday); EV_S4_new_2026-11-08.png |
| H3 | Y | 00:09 | 0 | none | Moderator added 'Call dentist' and 'Pay rent' before H3; P1 searched lowercase "milk" and only 'Buy Milk' was shown (UO-005) |
| H4 | N (assisted) | 00:48 | 1: filtered Status = Done expecting the week count | finding the ○ toggle (UO-017); finding where the count is (UO-018) | Moderator said "no" after the filter attempt (hint before the 2-minute limit = protocol deviation, counted as failure); P1 then found the Dashboard, Completed (last 7 days) = 1 |

- Date and setup: 2026-11-08, Chrome desktop, 100% zoom.
- Participant outside the team: yes (P1, family member of the tester). No name recorded; no face, audio or video recording. Passwords not recorded.
- Consent given: yes
- **Satisfaction rating (1 = very poor, 5 = very good):** 4
- **Quotes (P1's own words):**
  - "ive stated the confusion other than that probably during registration better to put double password meaning two times for stronger validation and also eye icon to check the password"
- **Limitations:** single participant; family member of the tester (possible bias); one moderator hint in H4; memorability not measurable in one session.

### Mapping to Nielsen dimensions

| Dimension | Evidence from the hallway test and UO log |
|---|---|
| Learnability | H2 and H3 succeeded on the first try (00:30, 00:09); H4 failed: the toggle and the Dashboard were not found without a hint (UO-017, UO-018). |
| Efficiency | H3 took 9 s and H2 30 s; H1 was slowed to 1:48 by the password error. |
| Memorability | Not measurable in one session (would need a return visit); recorded as a limitation. |
| Errors | H1: password refused (DEF-001); H4: wrong path via the Done filter. |
| Satisfaction | 4/5; the only issue P1 named was the registration password confusion; P1 suggested a confirm-password field and an eye toggle (IMP-007, IMP-008). |
