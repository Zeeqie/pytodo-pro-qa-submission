# Accessibility Review (Stage 5)

A basic accessibility review against WCAG 2.2 Level AA (assumption A-2), as asked by the brief ("Conduct a basic accessibility review using WCAG concepts introduced in class."). Test cases TC-ACC-001..009; steps and expected results in [06_Manual_Execution_Runbook.md](06_Manual_Execution_Runbook.md). Tool scans find only part of the issues, so every tool error is confirmed manually against the success criterion (SC) it names.

## POUR overview

STQA06, WCAG: the four principles POUR (Perceivable, Operable, Understandable, Robust); "Level AA (recommended standard)"; Operable: "a user must be able to navigate the entire site using only the 'Tab' key"; contrast "at least 4.5:1 for normal text"; tools WAVE, Axe DevTools, VoiceOver (macOS/iOS). All three tools are used here (TC-ACC-001, 002, 007).

| Principle | Meaning | Selected SC | TC |
|---|---|---|---|
| Perceivable | Users can perceive the content | 1.1.1, 1.3.1, 1.4.3, 1.4.4, 1.4.10 | TC-ACC-001, 007, 009 |
| Operable | Users can operate the interface | 2.1.1, 2.1.2, 2.4.2, 2.4.3, 2.4.7 | TC-ACC-003, 004, 005, 006 |
| Understandable | Content and operation are understandable | 3.1.1, 3.3.1, 3.3.2 | TC-ACC-006, 007, 008 |
| Robust | Works with assistive technology | 4.1.2 | TC-ACC-007 |

## Success criteria in scope

| SC | Name | Level | TC |
|---|---|---|---|
| 1.1.1 | Non-text Content | A | TC-ACC-001 |
| 1.3.1 | Info and Relationships | A | TC-ACC-007 |
| 1.4.3 | Contrast (Minimum) | AA | TC-ACC-009 |
| 1.4.4 | Resize Text | AA | TC-ACC-009 |
| 1.4.10 | Reflow | AA | TC-ACC-009 (1280 px window at 400% zoom) |
| 2.1.1 | Keyboard | A | TC-ACC-003 (and TC-GUI-011) |
| 2.1.2 | No Keyboard Trap | A | TC-ACC-003 |
| 2.4.2 | Page Titled | A | TC-ACC-006 |
| 2.4.3 | Focus Order | A | TC-ACC-004 (and TC-GUI-011) |
| 2.4.7 | Focus Visible | AA | TC-ACC-005 |
| 3.1.1 | Language of Page | A | TC-ACC-006 |
| 3.3.1 | Error Identification | A | TC-ACC-008 |
| 3.3.2 | Labels or Instructions | A | TC-ACC-007 (visible labels also TC-GUI-004) |
| 4.1.2 | Name, Role, Value | A | TC-ACC-007 |
| (all A/AA rules) | Automated scans | A/AA | TC-ACC-001 (WAVE), TC-ACC-002 (axe) |

Mobile widths (TC-GUI-010, TC-CMP-005/006) are judged by STQA06, UI test checklist: "Mobile responsiveness" and NFR-03, not by SC 1.4.10; SC 1.4.10 is tested in TC-ACC-009. Issues reported by the tools for criteria outside this list (e.g. 2.4.1 Bypass Blocks, 3.2.2 On Input, 4.1.3 Status Messages) are recorded as observations (see recon leads L20, L25).

## Tool results

Full exports go to `../tools_out/stage5/` (outside the repo, not committed). Only counts and screenshots are recorded here. In the event no exports were saved (WAVE has no export; axe DevTools export needs a Pro account), so the screenshots are the record. Scans run 2026-11-07, Chrome 156.0.8078.80; screen Log out not scanned (it is the Login page). axe ruleset: WCAG 2.2 AA, Best Practices OFF.

| Screen | WAVE errors | WAVE contrast errors | WAVE alerts | axe critical | axe serious | axe moderate | axe minor | axe needs review | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| Register | 2 (Missing form label) | 0 | 3 | 2 | 0 | 0 | 0 | 0 | EV_TC-ACC-001/002_2026-11-07_a.png |
| Login | 2 (Missing form label) | 0 | 2 | 2 | 0 | 0 | 0 | 0 | _b |
| Task list | 3 (1 Missing form label, 2 Empty table header) | 1 (Very low contrast) | 5 | 2 | 13 (contrast x1, target size x12) | 0 | 0 | 0 | _c (axe target-size detail ACC-002 _h) |
| New task | 3 (Missing form label) | 0 | 6 | 4 | 0 | 0 | 0 | 0 | _d |
| Edit task | 3 (Missing form label) | 0 | 6 | 4 | 0 | 0 | 0 | 0 | _e |
| Dashboard | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | _f |

axe total: 27 issues (14 Critical, 13 Serious); Guided 0, Manual 0; no "needs review" items shown in the overview.

- Tool versions: WAVE 3.3.1.0; axe DevTools 4.140.0 (axe-core 4.13.0, ruleset WCAG 2.2 AA, no export without Pro); Chrome 156.0.8078.80; Safari 26.5 + VoiceOver; Firefox 159.0.1 and Edge 156.0.4314.58 (TestCases sheet, TC-CMP-003/004).
- Optional Lighthouse accessibility score: not run.
- Evidence limitation: ACC-002_g (axe contrast detail) not retained; contrast evidenced by ACC-001_c, ACC-002_c and ACC-009_a.

### WAVE versus axe

- **Placeholder as name:** axe accepts the search box placeholder "Search title..." as an accessible name and did not flag it; WAVE reported a Missing form label on the task list. The missing *visible* label is DEF-009 (TC-GUI-004).
- **Empty table headers:** WAVE reports them as errors; in axe the empty-header rule is a best-practice rule, OFF in our ruleset, so axe did not flag them (DEF-011 rests on WAVE and the manual check).
- **Target size (SC 2.5.8, new in WCAG 2.2):** only axe checks it (12 items); WAVE does not. SC 2.5.8 is outside the selected SC set, so the finding is an observation and recon lead L27 (DEF-013 Rejected), not a defect.
- **Label association:** the WAVE/axe "missing label" errors on Register, Login, New task and Edit task (which do show visible labels) were confirmed manually in TC-ACC-007: Chrome Accessibility pane Name "" and "From label: Not specified"; <label> without for= and input without id (DEF-010).

## Manual checks

| TC | Screen(s) | Result | Notes / DEF |
|---|---|---|---|
| TC-ACC-003 Keyboard + no trap | all | Pass | Every control reached and operated by keyboard; no trap. First run 2026-11-07 repeated 2026-11-08 after 'Seed done' was deleted by mistake (UO-007). |
| TC-ACC-004 Focus order | all | Pass | Tab order follows visual order on every screen (sequence per screen in the TestCases sheet). |
| TC-ACC-005 Focus visible | all | Pass | Blue outline ring on every focusable element. |
| TC-ACC-006 Titles + lang | all | Pass | Titles: "<Screen> — PyTodo Pro", different per screen; lang: `<html lang="en">` on all screens. |
| TC-ACC-007 Labels / name-role-value | all | Fail | DEF-010 (labels not associated), DEF-014 (toggle name is a glyph); empty headers DEF-011 linked. |
| TC-ACC-008 Error identification | Register, Login, New task | Pass | Register and Login: app message in text; empty Title: browser validation "Please fill in this field." |
| TC-ACC-009 Contrast, 200% zoom, 400% reflow | all | Fail | Ratio measured: done-task title 2.84:1 (#999999 on #FFFFFF, DEF-012). 200% passes (SC 1.4.4). 400% / 320 CSS px: nav does not reflow (DEF-015). |

## VoiceOver check (TC-ACC-007, Safari)

Turn on with Cmd+F5; move with VO (Ctrl+Option) + Right arrow, or Tab; turn off with Cmd+F5. Quote what VoiceOver says.

| Screen | Element | VoiceOver announcement (quoted) | Matches visible label/purpose? |
|---|---|---|---|
| Login | Username field | "edit text" | No: label not announced (DEF-010) |
| Login | Password field | "secure edit text" | No: label not announced (DEF-010) |
| Login | Log in button | "Log in, button" | Yes |
| New task | Title, Category, Due Date fields | Title: "required invalid data, edit text"; Category: "None, pop-up button"; Due Date: not recorded | No: labels not announced (DEF-010) |
| Task list | Done/open toggle button in a row | open: "white circle, button"; done: "check mark, button" | No: purpose not announced (DEF-014) |
| Task list | Search box | not recorded | – |

Observation: VoiceOver announces "invalid data" on the empty required Title field before any input.

## Severity rule for accessibility defects (R10, workbook README scale)

| Finding | Severity / Priority |
|---|---|
| A control cannot be reached or operated by keyboard, or a keyboard trap (SC 2.1.1, 2.1.2) | Major / High |
| A Level A failure that does not block a task (e.g. missing label association, page title, lang) | Moderate / Medium |
| An AA failure (e.g. contrast 1.4.3, focus visible 2.4.7) | Moderate / Medium |
| Cosmetic | Minor / Low |

## Findings

| Finding | SC (level) | Screen | Evidence | DEF / observation |
|---|---|---|---|---|
| Filter controls have no visible label; search box placeholder only | 3.3.2 (A) | Task list | EV_TC-GUI-004_2026-11-07_a, ACC-001_c, ACC-002_c | DEF-009 Moderate/Medium |
| Labels not programmatically associated with inputs | 1.3.1, 3.3.2, 4.1.2 (A) | Register, Login, New task, Edit task | ACC-001_a,b,d,e; ACC-002_a,b,d,e; ACC-007_a,c | DEF-010 Moderate/Medium |
| Empty table header cells (toggle, actions columns) | 1.3.1 (A) | Task list | ACC-001_c | DEF-011 Moderate/Medium |
| Done-task title contrast 2.84:1 | 1.4.3 (AA) | Task list | ACC-009_a (ratio), ACC-001_c, ACC-002_c | DEF-012 Moderate/Medium |
| Edit/Delete targets below 24 x 24 px (12 items) | 2.5.8 (AA, outside selected set) | Task list | ACC-002_c, _h | Observation, recon lead L27 (DEF-013 Rejected) |
| Toggle button name is the glyph ○ / ✓ | 4.1.2, 1.1.1 (A) | Task list | ACC-007_b | DEF-014 Moderate/Medium |
| Top nav does not reflow at 320 CSS px; Log out off-screen | 1.4.10 (AA) | All logged-in pages | ACC-009_n, _o, _p | DEF-015 Moderate/Medium |

Severities follow R10: no keyboard blocker or trap was found, so no accessibility defect is Major.
