# Stage 5 Results and Defect Reports (Stage 5B)

Results of the manual special testing of PyTodo Pro (GUI, accessibility, compatibility/configuration, usability) executed manually in sessions S1-S4 on 2026-11-07 and 2026-11-08 following [06_Manual_Execution_Runbook.md](06_Manual_Execution_Runbook.md). The application was not modified; the integrity check was clean at the end of S1, S2, S3 and S4.

The same data is held in the TestCases and Defects sheets of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) (single source of truth). Detail: [02_GUI_Checklist.md](02_GUI_Checklist.md), [03_Compatibility_Configuration_Matrix.md](03_Compatibility_Configuration_Matrix.md), [04_Usability_Observations.md](04_Usability_Observations.md), [05_Accessibility_Review.md](05_Accessibility_Review.md).

## Summary

- **Stage 5:** 26 test cases executed: 19 Pass, 7 Fail, 0 Blocked.
- **Whole project after Stage 5:** 110 planned, 110 executed, 88 Pass, 22 Fail, 0 Not Run.
- **New defects:** DEF-009..016 (8 IDs): 7 Open, all Moderate/Medium per R10; DEF-013 Rejected (SC 2.5.8 outside the selected SC set). Existing defects observed again and linked only: DEF-001 (TC-GUI-006, hallway H1), DEF-006 (S1-S3, recorded in TC-CMP-001).
- **Usability:** 19 observations (UO-001..019), 8 improvement recommendations (IMP-001..008), one hallway test (P1: 3 of 4 tasks succeeded, satisfaction 4/5).
- **RTM:** NFR-02 Fail (DEF-009, 010, 011, 012, 014, 015, 016); NFR-03 Fail (DEF-016).

## Test case results

| TC | Title | Executed | Status | Defect ID |
|---|---|---|---|---|
| TC-GUI-001 | Forms work on every screen | 2026-11-07 | Pass | – |
| TC-GUI-002 | Buttons are clickable and do what their label says | 2026-11-07 | Pass | – |
| TC-GUI-003 | Links go to the correct page | 2026-11-07 | Pass | – |
| TC-GUI-004 | Every field has a visible, clear label | 2026-11-07 | Fail | DEF-009 |
| TC-GUI-005 | Navigation: every screen reachable, log out reachable, a way back | 2026-11-07 | Pass | – |
| TC-GUI-006 | Proper error and success messages | 2026-11-07 | Pass | – |
| TC-GUI-007 | Visual consistency, including consistent fonts | 2026-11-07 | Pass | – |
| TC-GUI-008 | No spelling errors | 2026-11-07 | Pass | – |
| TC-GUI-009 | No broken images | 2026-11-07 | Pass | – |
| TC-GUI-010 | Mobile responsiveness (judged from TC-CMP-005/006) | 2026-11-08 | Fail | DEF-016 |
| TC-GUI-011 | Accessible via keyboard with proper tab order (judged from TC-ACC-003/004) | 2026-11-08 | Pass | – |
| TC-ACC-001 | WAVE scan (incl. SC 1.1.1 Non-text Content) | 2026-11-07 | Fail | DEF-010, DEF-011, DEF-012 |
| TC-ACC-002 | axe DevTools scan | 2026-11-07 | Fail | DEF-010, DEF-012 |
| TC-ACC-003 | Keyboard operability and no keyboard trap (SC 2.1.1, 2.1.2) | 2026-11-08 | Pass | – |
| TC-ACC-004 | Focus order (SC 2.4.3) | 2026-11-08 | Pass | – |
| TC-ACC-005 | Focus visible (SC 2.4.7) | 2026-11-08 | Pass | – |
| TC-ACC-006 | Page titled and language of page (SC 2.4.2, 3.1.1) | 2026-11-08 | Pass | – |
| TC-ACC-007 | Labels, info and relationships, name-role-value (SC 1.3.1, 3.3.2, 4.1.2) incl. VoiceOver | 2026-11-08 | Fail | DEF-010, DEF-014 |
| TC-ACC-008 | Error identification (SC 3.3.1) | 2026-11-08 | Pass | – |
| TC-ACC-009 | Contrast, resize text and reflow (SC 1.4.3, 1.4.4, 1.4.10) | 2026-11-08 | Fail | DEF-012, DEF-015 |
| TC-CMP-001 | Chrome: 7-step sanity flow | 2026-11-08 | Pass | – |
| TC-CMP-002 | Safari: 7-step sanity flow | 2026-11-08 | Pass | – |
| TC-CMP-003 | Firefox: 7-step sanity flow | 2026-11-08 | Pass | – |
| TC-CMP-004 | Edge: 7-step sanity flow | 2026-11-08 | Pass | – |
| TC-CMP-005 | Chrome responsive 375 and 768 px | 2026-11-08 | Fail | DEF-016 |
| TC-CMP-006 | Safari responsive 375 and 768 px | 2026-11-08 | Pass | – |

TC-CMP-006 passed with DEF-016 observed (milder in Safari); it is listed as a related pass in DEF-016. Full Actual Results and evidence are in the TestCases sheet.

## Defect summary

| ID | Title | Severity | Priority | Status | Linked TCs |
|---|---|---|---|---|---|
| DEF-009 | Task-list filter controls (category, status, search) have no visible label; the search box has only a placeholder | Moderate | Medium | Open | TC-GUI-004 (also reported by TC-ACC-001, TC-ACC-002) |
| DEF-010 | Form labels are not programmatically associated with their inputs (Register, Login, New task, Edit task), so the fields have no accessible name | Moderate | Medium | Open | TC-ACC-001, TC-ACC-002, TC-ACC-007 |
| DEF-011 | Task table has empty header cells for the toggle and actions columns | Moderate | Medium | Open | TC-ACC-001 (also observed in TC-ACC-007) |
| DEF-012 | Done-task titles have a contrast ratio of 2.84:1 (#999999 on #FFFFFF), below 4.5:1 | Moderate | Medium | Open | TC-ACC-001, TC-ACC-002, TC-ACC-009 |
| DEF-013 | Edit/Delete targets below 24 x 24 CSS px (SC 2.5.8) - Rejected: outside the selected Stage 5 SC set | – | – | Rejected | TC-ACC-002 (not a failure cause; TC-ACC-002 fails on DEF-010, DEF-012) |
| DEF-014 | The done/open toggle button's accessible name is the glyph "○" / "✓" and does not describe its action | Moderate | Medium | Open | TC-ACC-007 |
| DEF-015 | Top navigation does not reflow at 320 CSS px (400% zoom): "Log out" is off-screen and reachable only by horizontal scrolling | Moderate | Medium | Open | TC-ACC-009 |
| DEF-016 | No mobile layout: the page has no viewport meta tag, so at 375 px the desktop layout is shown scaled down (text unreadable without pinch-zoom in Chrome) | Moderate | Medium | Open | TC-CMP-005, TC-GUI-010 (related pass: TC-CMP-006, defect observed) |

Severity rule R10 ([05_Accessibility_Review.md](05_Accessibility_Review.md)): Level A failures that do not block a task and AA failures are Moderate/Medium; only keyboard blockers or traps would be Major, and none was found. DEF-016 (mobile layout, NFR-03) is rated on the workbook README scale: wrong result with a workaround (768 px and desktop work; Safari 375 px still readable) → Moderate/Medium.

## DEF-009

- **Defect ID:** DEF-009
- **Title:** Task-list filter controls (category, status, search) have no visible label; the search box has only a placeholder
- **Affected Feature:** F-07 View/Filter/Search (task list)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80 (WAVE 3.3.1.0, axe DevTools 4.140.0 / axe-core 4.13.0); PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-07
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom
- **Steps to Reproduce:** 1. Open the task list (/) 2. Look for a visible label next to the category select, the status select and the search box 3. Type hello in the search box
- **Expected Result:** Every field has a visible, clear label (brief W3 "labels"; WCAG 2.2 SC 3.3.2 Labels or Instructions, A; NFR-02 "labels")
- **Actual Result:** The category select, status select and search box have no visible label. The selects show only their current option ("All categories", "All statuses"); the search box shows only the placeholder "Search title...", which disappears after typing, leaving no visible text that identifies the field (TC-GUI-004). WAVE: 1 Missing form label error on the task list (TC-ACC-001). axe: "Select element must have an accessible name" x2, Critical, for the category and status filters (TC-ACC-002). Recon lead L19 confirmed.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** EV_TC-GUI-004_2026-11-07_a.png; EV_S1_tasks_2026-11-07.png; EV_TC-ACC-001_2026-11-07_c.png; EV_TC-ACC-002_2026-11-07_c.png
- **Status:** Open
- **Linked:** TC-GUI-004 (also reported by TC-ACC-001, TC-ACC-002); NFR-02; R-11
- **Date Found / Detected By:** 2026-11-07, Manual

## DEF-010

- **Defect ID:** DEF-010
- **Title:** Form labels are not programmatically associated with their inputs (Register, Login, New task, Edit task), so the fields have no accessible name
- **Affected Feature:** F-01 Registration; F-02 Login/Logout; F-03 Create; F-04 Edit
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80 (WAVE 3.3.1.0, axe DevTools 4.140.0 / axe-core 4.13.0, DevTools Accessibility pane); Safari 26.5 with VoiceOver; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-07 (WAVE, axe) and 2026-11-08 (Accessibility pane, VoiceOver)
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom (logged out for Register and Login)
- **Steps to Reproduce:** 1. Open /login 2. DevTools > Elements: inspect the Username label and input 3. DevTools > Accessibility: select the Username input and read Name 4. Repeat on /register, /tasks/new (Title, Category) and the Edit task form 5. Safari: turn on VoiceOver (Cmd+F5) and Tab to Login Username and New task Title and Category
- **Expected Result:** Each visible label is programmatically tied to its input, so the field's accessible name is the label text and assistive technology announces it (WCAG 2.2 SC 1.3.1 Info and Relationships, A; SC 3.3.2 Labels or Instructions, A; SC 4.1.2 Name, Role, Value, A; NFR-02 "labels")
- **Actual Result:** <label> has no for= attribute and the input has no id. Chrome Accessibility pane: Login Username Name "" (empty), Role textbox, "From label: Not specified"; New task Title Name ""; New task Category Name "". VoiceOver: Login Username "edit text"; New task Title "required invalid data, edit text"; Category "None, pop-up button"; no field label was announced. WAVE Missing form label errors: Register 2, Login 2, New task 3, Edit task 3. axe Critical: Register 2, Login 2 (Form elements must have labels), New task 4, Edit task 4 (labels x3, select accessible name x1). Recon lead L18 confirmed.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** EV_TC-ACC-001_2026-11-07_a.png, _b.png, _d.png, _e.png; EV_TC-ACC-002_2026-11-07_a.png, _b.png, _d.png, _e.png; EV_TC-ACC-007_2026-11-08_a.png, _c.png
- **Status:** Open
- **Linked:** TC-ACC-001, TC-ACC-002, TC-ACC-007; NFR-02; R-11
- **Date Found / Detected By:** 2026-11-07, Manual

## DEF-011

- **Defect ID:** DEF-011
- **Title:** Task table has empty header cells for the toggle and actions columns
- **Affected Feature:** F-07 View/Filter/Search (task list)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80 (WAVE 3.3.1.0, DevTools Accessibility pane); PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-07 (WAVE) and 2026-11-08 (Accessibility pane)
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom
- **Steps to Reproduce:** 1. Open the task list (/) 2. Run WAVE and open the Details tab 3. Look at the table header row
- **Expected Result:** Every column header identifies its column, so the table structure is available to assistive technology (WCAG 2.2 SC 1.3.1 Info and Relationships, A)
- **Actual Result:** WAVE: 2 Empty table header errors on the task list; the first (toggle) and last (actions) header cells are empty. The named headers are exposed correctly (Chrome Accessibility pane: "Title" header, Role columnheader, Name "Title", TC-ACC-007). axe (WCAG 2.2 AA ruleset, Best Practices OFF) did not flag the empty headers. Recon lead L21 (header part) confirmed.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** EV_TC-ACC-001_2026-11-07_c.png
- **Status:** Open
- **Linked:** TC-ACC-001 (also observed in TC-ACC-007); NFR-02; R-11
- **Date Found / Detected By:** 2026-11-07, Manual

## DEF-012

- **Defect ID:** DEF-012
- **Title:** Done-task titles have a contrast ratio of 2.84:1 (#999999 on #FFFFFF), below 4.5:1
- **Affected Feature:** F-05 Complete/Reopen; F-07 View (task list)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80 (WAVE 3.3.1.0, axe DevTools 4.140.0 / axe-core 4.13.0); PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-07 (WAVE, axe) and 2026-11-08 (WAVE contrast detail)
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom; the seed task "Seed done" is marked done
- **Steps to Reproduce:** 1. Open the task list (/) 2. Run WAVE and open the Contrast tab 3. Select the contrast error on the done task title "Seed done" 4. Read the foreground, background and ratio
- **Expected Result:** Normal-size text has a contrast ratio of at least 4.5:1 (WCAG 2.2 SC 1.4.3 Contrast (Minimum), AA; STQA06, WCAG: "at least 4.5:1 for normal text"; NFR-02 "contrast")
- **Actual Result:** WAVE: foreground #999999, background #FFFFFF, Contrast Ratio 2.84:1, Text Size Normal, WCAG AA Fail (EV_TC-ACC-009_2026-11-08_a, ratio source). axe color contrast x1, Serious: .done > .title-cell, 2.84:1, 14.72px normal weight (TC-ACC-002 Actual Result; EV_TC-ACC-002_2026-11-07_c). WAVE: 1 Contrast Error on the task list (TC-ACC-001). No other contrast errors were flagged; other text was not measured individually. Recon lead L24 (done titles) confirmed; L24 had computed 2.85:1 from the stylesheet.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** EV_TC-ACC-009_2026-11-08_a.png (ratio); EV_TC-ACC-001_2026-11-07_c.png; EV_TC-ACC-002_2026-11-07_c.png
- **Status:** Open
- **Linked:** TC-ACC-001, TC-ACC-002, TC-ACC-009; NFR-02; R-11
- **Date Found / Detected By:** 2026-11-07, Manual

## DEF-013

- **Defect ID:** DEF-013
- **Title:** Edit/Delete targets below 24 x 24 CSS px (SC 2.5.8) - Rejected: outside the selected Stage 5 SC set
- **Affected Feature:** F-04 Edit; F-06 Delete (task list actions)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80 (axe DevTools 4.140.0 / axe-core 4.13.0, ruleset WCAG 2.2 AA); PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-07
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom
- **Steps to Reproduce:** 1. Open the task list (/) 2. Run axe DevTools (WCAG 2.2 AA) 3. Open the touch target size issues
- **Expected Result:** Not assessed as a defect: SC 2.5.8 Target Size (Minimum) is outside the selected SC set; tool findings outside the set are recorded as observations (03_Special_Testing/05_Accessibility_Review.md:36). No oracle change after execution.
- **Actual Result:** axe (wcag258) touch target size x12, Serious: the Edit link and Delete button in each of the 6 task rows, e.g. Edit 23.4 x 15.5 px with 14.8 px clear space to Delete (axe requires 24 x 24 px or 24 px spacing). Recorded as an observation and recon lead L27. ID kept so DEF-014..016 are not renumbered.
- **Severity:** – (no severity: Rejected)
- **Priority:** – (no severity: Rejected)
- **Evidence:** EV_TC-ACC-002_2026-11-07_c.png; EV_TC-ACC-002_2026-11-07_h.png
- **Status:** Rejected
- **Linked:** TC-ACC-002 (not a failure cause; TC-ACC-002 fails on DEF-010, DEF-012); NFR-02; R-11
- **Date Found / Detected By:** 2026-11-07, Manual

## DEF-014

- **Defect ID:** DEF-014
- **Title:** The done/open toggle button's accessible name is the glyph "○" / "✓" and does not describe its action
- **Affected Feature:** F-05 Complete/Reopen
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80 (DevTools Accessibility pane); Safari 26.5 with VoiceOver; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-08
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom
- **Steps to Reproduce:** 1. Open the task list (/) 2. DevTools > Accessibility: select the round toggle button of an open task and read Name 3. Safari: turn on VoiceOver (Cmd+F5) and Tab to the toggle of an open task and of a done task
- **Expected Result:** The button's accessible name describes what it does (WCAG 2.2 SC 4.1.2 Name, Role, Value, A; SC 1.1.1 Non-text Content, A)
- **Actual Result:** button.check-btn has no aria-label; Chrome Accessibility pane: Name "○" from its contents, Role button. VoiceOver: "white circle, button" (open task), "check mark, button" (done task). The purpose of the button (mark done / reopen) is not announced. Related usability observations UO-004 and UO-017 (hallway participant did not find the toggle at first). Recon lead L21 (toggle part) confirmed.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** EV_TC-ACC-007_2026-11-08_b.png
- **Status:** Open
- **Linked:** TC-ACC-007; NFR-02; R-11
- **Date Found / Detected By:** 2026-11-08, Manual

## DEF-015

- **Defect ID:** DEF-015
- **Title:** Top navigation does not reflow at 320 CSS px (400% zoom): "Log out" is off-screen and reachable only by horizontal scrolling
- **Affected Feature:** All logged-in pages (navigation bar)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80, window 1280 px wide at 400% zoom (window.innerWidth = 320 CSS px), DevTools undocked; PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-08
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom
- **Steps to Reproduce:** 1. Set the Chrome window to 1280 px wide 2. Zoom to 400% (Cmd+= from 100%: 110, 125, 150, 175, 200, 250, 300, 400) 3. In the Console check window.innerWidth (320) 4. Look at the header on the task list 5. Scroll right to reach Log out
- **Expected Result:** At 320 CSS px content reflows without horizontal scrolling and without loss of content or function (data tables excepted) (WCAG 2.2 SC 1.4.10 Reflow, AA)
- **Actual Result:** Page content reflows into one column (filters wrap, dashboard cards stack; the task table scrolls sideways, excepted). The header does not reflow: the brand wraps to two lines directly against the nav, the nav links stay in one row and "Log out" is outside the viewport. The page scrolls horizontally; after scrolling, Log out appears beyond the dark header background as light text on the light page background. SC 1.4.4 (200%) passes. Related DEF-016.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** EV_TC-ACC-009_2026-11-08_n.png; EV_TC-ACC-009_2026-11-08_o.png; EV_TC-ACC-009_2026-11-08_p.png
- **Status:** Open
- **Linked:** TC-ACC-009; NFR-02; R-11
- **Date Found / Detected By:** 2026-11-08, Manual

## DEF-016

- **Defect ID:** DEF-016
- **Title:** No mobile layout: the page has no viewport meta tag, so at 375 px the desktop layout is shown scaled down (text unreadable without pinch-zoom in Chrome)
- **Affected Feature:** All UI pages (layout)
- **Environment:** macOS 26.5, Apple M1, Chrome 156.0.8078.80 DevTools device toolbar (Responsive, 375 x 725, Fit to window); Safari 26.5 Responsive Design Mode (375 x 725 and 768 x 725); PyTodo Pro run locally with python app.py (Flask 3.0.3 dev server, Python 3.12.15) at http://127.0.0.1:5000; tested 2026-11-08
- **Preconditions:** Logged in as qa_gui with the S0 seed tasks (runbook S0); browser window at 100% zoom
- **Steps to Reproduce:** 1. Chrome: open the task list, press Cmd+Shift+M, choose Responsive, width 375 2. Look at the task list, New task form and Dashboard 3. In the Console run window.innerWidth and document.querySelector('meta[name="viewport"]') 4. Repeat at width 768 5. Repeat steps 1-4 in Safari Responsive Design Mode (Ctrl+Cmd+R)
- **Expected Result:** At 375 and 768 px width the page fits the viewport width, text is readable without pinch-zoom, controls are usable, and there is no horizontal scrolling (data tables excepted) (STQA06, UI test checklist: "Mobile responsiveness"; NFR-03; NFR-02)
- **Actual Result:** Chrome 375 px: window.innerWidth = 980, document.querySelector('meta[name="viewport"]') = null; the desktop layout (nav in one row, all 6 table columns, filter row on one line) is scaled to about 38% of the frame, text is not readable without pinch-zoom and the Edit/Delete links are very small; no horizontal scroll, no control cut off. Safari 375 px: window.innerWidth = 512, scaled to about 73%, text smaller but readable, table cells wrap (TC-CMP-006 Pass, defect observed). 768 px: usable in both browsers. Real mobile devices not tested (limitation). Recon lead L17 confirmed. Related DEF-015.
- **Severity:** Moderate
- **Priority:** Medium
- **Evidence:** EV_TC-CMP-005_2026-11-08_a.png, _b.png, _c.png, _g.png; EV_TC-CMP-006_2026-11-08_g.png
- **Status:** Open
- **Linked:** TC-CMP-005, TC-GUI-010 (related pass: TC-CMP-006, defect observed); NFR-03, NFR-02; R-12, R-11
- **Date Found / Detected By:** 2026-11-08, Manual
## Usability summary

Full log in [04_Usability_Observations.md](04_Usability_Observations.md).

- **Observations:** UO-001..007 from S1/S2 (2026-11-07), UO-008..019 from S4 (2026-11-08); 4 are positive (UO-005, 008, 013, 014).
- **Improvements:** IMP-001 (success messages) and IMP-004 (no-cache after log out) Medium; IMP-002, 003, 005-008 Low.
- **Hallway test (P1, 2026-11-08):** H1 Y 01:48 (password refused, DEF-001), H2 Y 00:30 (EV_S4_new_2026-11-08.png), H3 Y 00:09, H4 N (assisted) 00:48 (toggle and Dashboard not found without a hint). Satisfaction 4/5. P1 suggested a confirm-password field and an eye toggle (IMP-007, IMP-008).
- **UO-012 decision (Back after Log out shows the task list):** improvement IMP-004, not a defect. REQ-06 ("log out … ends the session") is met: any click goes to /login. The page shown is the browser's cached copy, not a new server response (REQ-07 met). The relevant source would be NFR-01 (security, unauthorised access), which is Stage 7 and out of Stage 5 scope ([01_Scope_and_Approach.md](01_Scope_and_Approach.md), Out of scope); carried forward as recon lead L26.

## Review notes

- **Tools:** WAVE 3.3.1.0; axe DevTools 4.140.0 (axe-core 4.13.0, ruleset WCAG 2.2 AA, Best Practices OFF, no export without Pro); Chrome 156.0.8078.80; Safari 26.5 + VoiceOver; Firefox 159.0.1; Edge 156.0.4314.58.
- **WAVE versus axe:** axe accepts the search box placeholder as an accessible name; the empty `<th>` rule is an axe best-practice rule (OFF in our ruleset), so only WAVE reported empty headers; target size (SC 2.5.8) is checked only by axe under WCAG 2.2. The TC-ACC-001 label errors were confirmed manually in TC-ACC-007 (Chrome Accessibility pane). Details in [05_Accessibility_Review.md](05_Accessibility_Review.md).
- **Viewport finding (DEF-016):** without a viewport meta tag, Chrome device mode and Safari Responsive Design Mode behave differently at 375 px: Chrome lays the page out at 980 px (scaled to about 38%), Safari at 512 px (about 73%). So TC-CMP-005 failed and TC-CMP-006 passed with the defect observed. Real phones and tablets were not tested.
- **Date field order:** dd/mm/yyyy in Chrome, Safari, Firefox and Edge (TC-CMP-001..004).
- **Dates and seed data:** seed day D = 2026-11-07; seed task list after S0: EV_S0_tasks_2026-11-07.png. On 2026-11-08 the tester edited the seed due dates +1 day to keep the S0 urgency spread (a test-data step, not app behaviour). From S3 on, D is treated as 2026-11-08 (the CMP due date typed 18/11/2026 = D+10). 'Seed done' was deleted by mistake on 2026-11-07 (UO-007) and re-created (Work, due 2026-11-09, done); TC-ACC-003 was repeated on 2026-11-08.

## Evidence

95 screenshots in [evidence/](evidence/): S0 2, S1 14, S2 44, S3 26, S4 9 (ACC-002_g not retained). Shared screen shots follow README exception R11. Tool exports were not saved (WAVE has no export; the axe export needs Pro).

Evidence limitations:
- ACC-002_g (axe contrast detail) not retained; contrast evidenced by ACC-001_c, ACC-002_c and ACC-009_a.
- In the TC-CMP-002 screenshots the Safari address bar shows the host only (the full-URL setting was turned on from TC-CMP-006).

## Limitations

- macOS only; no Windows or Linux browsers; no real phones or tablets (responsive modes emulate the viewport only).
- VoiceOver only, checked briefly; no NVDA/JAWS.
- Tool scans find only part of the WCAG issues; findings were confirmed manually.
- One tester; usability rests on one tester walkthrough and one hallway participant (a family member of the tester, possible bias; one moderator hint in H4). Memorability not measurable in one session.
- Criteria outside the selected SC set (e.g. 2.4.1, 2.5.8, 3.2.2) were not assessed as defects (recon leads L20, L25, L27).
