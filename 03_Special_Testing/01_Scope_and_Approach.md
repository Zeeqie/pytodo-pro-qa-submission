# Scope and Approach – Special Testing (Stage 5)

Stage 5 covers the brief's "Project Week 3 – GUI, Compatibility, Usability and Accessibility Testing". This document fixes scope, oracle, assumptions and environment **before** execution. Execution is manual (Stage 5B), following [06_Manual_Execution_Runbook.md](06_Manual_Execution_Runbook.md).

## Special testing types (STQA06)

STQA06, GUI testing: GUI testing verifies visual elements, user interactions, layout consistency, responsiveness, accessibility and usability.

| Type | What we check | How | Artefact |
|---|---|---|---|
| GUI testing | Forms, buttons, links, labels, navigation, messages, visual consistency, spelling, images, responsiveness, keyboard | Checklist walkthrough of every screen, one pass per screen (TC-GUI-001..011) | [02_GUI_Checklist.md](02_GUI_Checklist.md) |
| Compatibility testing | The main flow works the same on the available browsers | 7-step sanity flow on 4 browsers (TC-CMP-001..004) | [03_Compatibility_Configuration_Matrix.md](03_Compatibility_Configuration_Matrix.md) |
| Configuration testing | Layout and use at other viewport sizes and zoom, compared against the "Baseline Configuration" (STQA06, Configuration) | 375 / 768 px on Chrome and Safari (TC-CMP-005/006); 200% and 1280 px / 400% zoom (TC-ACC-009) | [03_Compatibility_Configuration_Matrix.md](03_Compatibility_Configuration_Matrix.md) |
| Usability testing | Ease of navigation, feedback, consistency, error prevention, understandability; Nielsen's 5 dimensions: Learnability, Efficiency, Memorability, Errors, Satisfaction (STQA06, Usability) | Observation log UO-### and one hallway test (P1), not pass/fail | [04_Usability_Observations.md](04_Usability_Observations.md) |
| Accessibility testing | WCAG 2.2 Level AA concepts | Tools (WAVE, axe), keyboard, VoiceOver, manual checks (TC-ACC-001..009) | [05_Accessibility_Review.md](05_Accessibility_Review.md) |

## Screens in scope

Register (`/register`), Login (`/login`), Task list (`/`, with filters and search), New task (`/tasks/new`), Edit task (`/tasks/<id>/edit`), Dashboard (`/dashboard`), Log out (`/logout`, back to login). These are all web UI pages listed in the app README (README.md:24-27).

## Out of scope (and why)

| Item | Reason |
|---|---|
| JSON REST API | No user interface; tested in Stage 6 (Web/API). |
| Security (XSS, CSRF, injection) | Stage 7 (Security). DEF-005 (HTML in title) is already logged and only linked here. |
| Real mobile devices, Windows, Linux | Not available to the team (see Limitations). |
| Screen readers other than VoiceOver (NVDA, JAWS) | Need Windows; not available. |
| WCAG Level AAA, and A/AA criteria outside the selected set (e.g. 2.4.1 Bypass Blocks, 3.2.2 On Input, 4.1.3 Status Messages) | "Basic accessibility review" (brief W3) with the concepts from class. Tool scans (WAVE, axe) still report such issues; they are recorded as observations or recon leads (L20, L25). |
| Re-testing urgency labels | "Due Today" shown as "Overdue" is DEF-006 (linked, not re-tested). No Stage 5 Expected Result depends on urgency label text, so sessions can run on different days. |
| Long titles and HTML in titles | Already DEF-004 and DEF-005 (linked, not duplicated). Seed data has no long titles. |

## Oracle (R1)

Expected Results come from these sources, in this order. Every Expected Result cites its source.

1. **App spec / non-functional requirements:** app README and UI messages, REQ-##, NFR-02 ("The UI should be easy to navigate, give clear feedback and error messages, and meet basic WCAG concepts (labels, keyboard access, contrast).") and NFR-03 ("The app should behave consistently on the available browsers (Chrome, Safari, Firefox, Edge on macOS).").
2. **WCAG 2.2 Level AA:** the success criterion number, name and level are cited (assumption A-2).
3. **Brief Week 3 lines and the STQA06 UI checklist:** e.g. "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency." The STQA06 UI test checklist (under "Best Practices → Maintain UI test checklist") is quoted exactly: "All buttons clickable", "Proper error messages", "Consistent fonts", "No spelling errors", "Mobile responsiveness", "Accessible via keyboard", "Proper tab order", "No broken images" (cited as "STQA06, UI test checklist"). The slides themselves are not copied into the repository; only these short items are quoted.

Expected Results are **never** taken from what the code currently does. The template inventory (recon leads L17-L25 in [recon_report.md](../07_Test_Management/recon/recon_report.md)) was used only to list screens and elements and to write the runbook steps.

## Assumptions

| ID | Assumption | Basis |
|---|---|---|
| A-2 | WCAG 2.2 Level AA is the accessibility oracle. | STQA06, WCAG: "Level AA (recommended standard)". |
| A-3 | Baseline configuration = Chrome 156, desktop window, 100% zoom. A cross-browser difference is a defect only if function or layout breaks compared with the baseline. Differences in how native widgets look (e.g. date pickers) are observations, not defects. | NFR-03 asks for consistent behaviour, not identical rendering; STQA06, Configuration: results are compared against a "Baseline Configuration". |

(A-1 is the Stage 4 assumption about age 0, in [02_Control_Flow_Analysis.md](../02_White_Box_Coverage/02_Control_Flow_Analysis.md).)

## Defects versus improvements (R4)

- An observation that fails a cited source (spec, NFR, WCAG SC, brief/STQA06 item) → **DEF-###** in the Defects sheet, rated with the workbook README severity scale. Accessibility severities follow R10 (see 05_Accessibility_Review.md).
- A subjective usability point that fails no source → **IMP-###** improvement recommendation in [04_Usability_Observations.md](04_Usability_Observations.md). Not a defect and not in the Defects sheet.
- Existing defects are linked, not duplicated: DEF-004 (long title layout), DEF-005 (HTML in title), DEF-006 (due today shown as Overdue).

## Environment matrix

Versions from [environment_record.md](../07_Test_Management/environment/environment_record.md) (read 2026-11-04). Browsers auto-update, so the versions actually used are re-read and recorded in each session.

| Item | Value |
|---|---|
| Machine | macOS 26.5 (build 25F71), Apple M1, 8 GB RAM |
| App | PyTodo Pro (fingerprint c9037094...a3ab), Flask 3.0.3 dev server, Python 3.12.15, http://127.0.0.1:5000 |
| Google Chrome | 156.0.8078.80 (baseline, A-3) |
| Safari | 26.5 (21624.2.5.11.4) |
| Mozilla Firefox | 159.0.1 |
| Microsoft Edge | 156.0.4314.58 |
| Accessibility tools | WAVE Evaluation Tool and axe DevTools (Chrome extensions, installed in S0; versions recorded then), Chrome Lighthouse (optional), Chrome DevTools Accessibility pane, macOS VoiceOver (Safari) |
| Configurations | Desktop 100% (baseline); 375 px and 768 px wide (Chrome device mode, Safari Responsive Design Mode); 200% zoom (Chrome) |
| Test account | qa_gui / Gui1234567 (10 characters because of DEF-001), clean account with UI-created seed tasks (runbook S0) |

## Risk links

| Risk | Text (Risks sheet) | Covered by |
|---|---|---|
| R-11 | "Usability or accessibility barriers on forms and pages." (L2 x I2 = Medium) | TC-GUI-001..011, TC-ACC-001..009, TC-CMP-005/006, UO log, hallway test |
| R-12 | "Inconsistent behaviour across browsers (date input, layout)." (L2 x I2 = Medium) | TC-CMP-001..006, TC-GUI-010 |

## Lean, checklist-based design

Each GUI test case is one checklist item checked on **all** screens in one walkthrough per screen. This avoids 7 screens × 11 items = 77 near-identical cases. The Expected Result of each TC lists the screens it covers, and [02_GUI_Checklist.md](02_GUI_Checklist.md) has a results grid (TC × screen), so every screen/item cell still gets a result. One screenshot per screen per session can serve several passing TCs (README exception R11). Every Fail and every tool result has its own screenshot.

**Shared keyboard evidence:** TC-GUI-011 (checklist view: "accessible via keyboard + proper tab order") and TC-ACC-003/004 (WCAG view: SC 2.1.1, 2.1.2, 2.4.3) use the same keyboard session (S2). TC-GUI-011 is judged from that evidence. If keyboard access fails, both TC-GUI-011 and the ACC case fail and link the **same** DEF, so the problem is counted once as a defect but traced from both viewpoints. The same applies to TC-GUI-010 and TC-CMP-005/006 (responsiveness).

## Limitations

- macOS only; no Windows or Linux browsers.
- No real phones or tablets: responsive modes emulate the viewport width but not real device rendering, touch input or mobile browser engines exactly.
- No Windows screen readers (NVDA, JAWS); VoiceOver only, checked briefly.
- Tool scans (WAVE, axe) find only part of the WCAG issues; their results are confirmed manually.
- Single tester for the TCs; usability rests on one tester walkthrough and one hallway participant (P1), so findings are indicative, not statistically representative.

## Brief coverage (Week 3)

| Brief item | Where | Test cases / records |
|---|---|---|
| Activity: "Evaluate forms, buttons, links, labels, navigation, messages and visual consistency." | 02_GUI_Checklist.md | TC-GUI-001 forms, 002 buttons, 003 links, 004 labels, 005 navigation, 006 messages, 007 visual consistency (+008 spelling, 009 images) |
| Activity: "Test selected browser/configuration combinations available to the group." | 03_Compatibility_Configuration_Matrix.md | TC-CMP-001..004 (browsers), TC-CMP-005/006 (375/768), TC-ACC-009 (200% zoom), TC-GUI-010 |
| Activity: "Evaluate ease of navigation, feedback, consistency, error prevention and understandability." | 04_Usability_Observations.md | UO-### (each tagged with one of these five categories), hallway test P1, IMP-### |
| Activity: "Conduct a basic accessibility review using WCAG concepts introduced in class." | 05_Accessibility_Review.md | TC-ACC-001..009, TC-GUI-011 |
| Activity: "Document issues with screenshots and reproducible evidence." | 06_Manual_Execution_Runbook.md, evidence/ | Evidence rule R11; every Fail has its own screenshot; DEF reports with steps |
| Deliverable: "GUI testing checklist/results." | 02_GUI_Checklist.md + TestCases sheet | TC-GUI-001..011 |
| Deliverable: "Compatibility/configuration matrix." | 03_Compatibility_Configuration_Matrix.md | TC-CMP-001..006, TC-ACC-009 |
| Deliverable: "Usability observations." | 04_Usability_Observations.md | UO-###, hallway test |
| Deliverable: "Basic accessibility findings." | 05_Accessibility_Review.md | TC-ACC-001..009 |
| Deliverable: "Defects and improvement recommendations." | Defects sheet (DEF-###); 04_Usability_Observations.md (IMP-###) | R4 rule above |
