# GUI Checklist and Results (Stage 5)

The GUI checklist items, where each comes from, and the results grid. Full test cases (steps, expected results with sources) are in [06_Manual_Execution_Runbook.md](06_Manual_Execution_Runbook.md) and the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx).

## Checklist mapping

| Brief element / STQA06 item | Checklist question | TC |
|---|---|---|
| Brief W3 "forms" | Does every form accept input, enforce required fields and perform its action on one submit? | TC-GUI-001 |
| Brief W3 "buttons"; STQA06, UI test checklist: "All buttons clickable" | Does every button react to one click with the action its label names? | TC-GUI-002 |
| Brief W3 "links" | Does every link open the page it names? | TC-GUI-003 |
| Brief W3 "labels" (WCAG SC 3.3.2) | Does every field have a visible, clear label? | TC-GUI-004 |
| Brief W3 "navigation" | Is every screen reachable by clicking, Log out always reachable, and is there a way back to the task list? | TC-GUI-005 |
| Brief W3 "messages"; STQA06, UI test checklist: "Proper error messages"; NFR-02 "clear feedback" | (a) Does every rejected input give an error message that says what went wrong and how to fix it (SC 3.3.1)? (b) After create, edit, complete/reopen and delete, is the outcome clearly visible (a message or a visible change on the page)? Fail only if (a) fails or an outcome is not visible; a missing success message where the outcome is visible is an IMP, not a Fail. | TC-GUI-006 |
| Brief W3 "visual consistency"; STQA06, UI test checklist: "Consistent fonts" | Do all screens share fonts, headings, buttons, colours and navigation? | TC-GUI-007 |
| STQA06, UI test checklist: "No spelling errors" | Is all visible text spelled correctly? | TC-GUI-008 |
| STQA06, UI test checklist: "No broken images" | Is any image broken or missing? (A screen with no images is recorded as "no images present" and counts as Pass for that screen.) | TC-GUI-009 |
| STQA06, UI test checklist: "Mobile responsiveness"; NFR-03 | Is the app usable at 375 and 768 px? (judged from TC-CMP-005/006) | TC-GUI-010 |
| STQA06, UI test checklist: "Accessible via keyboard", "Proper tab order" (WCAG SC 2.1.1, 2.4.3) | Can every control be used by keyboard, in a sensible order? (judged from TC-ACC-003/004) | TC-GUI-011 |

STQA06 items are quoted exactly from the UI test checklist (under "Best Practices → Maintain UI test checklist"). GUI testing, per STQA06, verifies visual elements, user interactions, layout consistency, responsiveness, accessibility and usability.

## Results grid

Use P (pass), F (fail, with DEF-ID), – (not applicable to this screen). The TC is Pass only if every applicable cell is P.

| TC | Register | Login | Task list | New task | Edit task | Dashboard | Log out | TC result |
|---|---|---|---|---|---|---|---|---|
| TC-GUI-001 Forms | P | P | P | P | P | N/A | N/A | Pass |
| TC-GUI-002 Buttons | P | P | P | P | P | – | – | Pass |
| TC-GUI-003 Links | P | P | P | P | P | P | P | Pass |
| TC-GUI-004 Labels | P | P | F (DEF-009) | P | P | – | – | Fail |
| TC-GUI-005 Navigation | P | P | P | P | P | P | P | Pass |
| TC-GUI-006 Messages | P | P | P | P | P | – | – | Pass |
| TC-GUI-007 Visual consistency | P | P | P | P | P | P | P | Pass |
| TC-GUI-008 Spelling | P | P | P | P | P | P | P | Pass |
| TC-GUI-009 Images | P | P | P | P | P | P | P | Pass |
| TC-GUI-010 Responsive (375/768) | – | – | F (DEF-016) | F (DEF-016) | – | F (DEF-016) | – | Fail |
| TC-GUI-011 Keyboard + tab order | P | P | P | P | P | P | P | Pass |

For TC-GUI-010 only the Task list, New task and Dashboard columns apply (as in TC-CMP-005/006).

Filled 2026-11-08 from the TestCases Actual Results (S1 2026-11-07; GUI-010/011 judged 2026-11-08). "–" = screen not in the TC's "Screens covered" list. TC-GUI-009: no images present on any screen (Pass per the no-image rule). TC-GUI-010: F on all three screens at 375 px in Chrome (TC-CMP-005); 768 px passed. TC-GUI-011: from TC-ACC-003/004. N/A: TC-GUI-001 Dashboard (no form) and Log out (nav link, no form). TC-GUI-003 Dashboard: Pass, screen walked in S1 per runbook (EV_S1_dashboard_2026-11-07); no issue observed.

## Notes per screen

| Screen | Shared shot | Observations |
|---|---|---|
| Register | EV_S1_register_2026-11-07.png | No observation recorded |
| Login | EV_S1_login_2026-11-07.png | No observation recorded |
| Task list | EV_S1_tasks_2026-11-07.png | Filter controls have no visible label (DEF-009, EV_TC-GUI-004_2026-11-07_a) |
| New task | EV_S1_new_2026-11-07_a.png (list after submit), _b.png (form) | No observation recorded |
| Edit task | EV_S1_edit_2026-11-07_a.png (list after submit), _b.png (form) | No observation recorded |
| Dashboard | EV_S1_dashboard_2026-11-07.png | No observation recorded |
| Log out | EV_S1_logout_2026-11-07.png | No observation recorded |
