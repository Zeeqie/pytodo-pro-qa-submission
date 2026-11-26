# Compatibility and Configuration Matrix (Stage 5)

Which browser and configuration combinations are tested, why, and the results grid. Test cases: TC-CMP-001..006 (and TC-ACC-009 for 200% zoom and 1280 px / 400% reflow). Steps and expected results: [06_Manual_Execution_Runbook.md](06_Manual_Execution_Runbook.md).

## Selection (R9)

Testing every combination of browser × version × operating system × window size × zoom × device is impossible (STQA06, Configuration: "Combinatorial Explosion"). Following the STQA06 compatibility best practice "Apply risk-based selection", we test:

- **Browsers:** all four browsers available on the team's machine (NFR-03 names exactly these: Chrome, Safari, Firefox, Edge on macOS). Chrome is the baseline (A-3), so it runs first.
- **Flow:** one 7-step **sanity flow** covering the main features, run first in each browser (STQA06, Compatibility: "Sanity Testing" performed first). It covers log in, create, edit, complete/reopen, delete, filter/search, dashboard and log out.
- **Configurations:** 375 px (phone) and 768 px (tablet) widths on **Chrome and Safari only**. These are the two engines (Blink, WebKit) most used on phones and tablets; Firefox and Edge are not repeated because Edge shares Chrome's engine and the responsive risk is layout, not browser-specific code. Plus **200% zoom** and **1280 px / 400% zoom** in Chrome (TC-ACC-009, WCAG SC 1.4.4 and 1.4.10). All results are compared against the "Baseline Configuration" (STQA06, Configuration), here Chrome 156, desktop, 100% zoom (A-3). Bugs that appear only in one browser or configuration are reported as "environment-specific" defects (STQA06, Compatibility: Defect Reporting), with the browser/configuration in the Environment field.
- The date field is the main browser-specific risk (R-12 "date input"). It is exercised in step 2 of every browser run; differences in how the date picker looks are observations (A-3).

If the scope grew (more browsers, versions, operating systems or devices), **All-Pairs Testing** (or **Orthogonal Array Testing**; STQA06, Configuration) would be used to choose a small set of combinations that still covers every pair of parameter values.

## Browser matrix (7-step sanity flow)

Fill in P / F (with DEF-ID) / B (blocked) per cell. Versions as read on the test day.

| Step | TC-CMP-001 Chrome (baseline) | TC-CMP-002 Safari | TC-CMP-003 Firefox | TC-CMP-004 Edge |
|---|---|---|---|---|
| Version used | 156.0.8078.80 | 26.5 | 159.0.1 | 156.0.4314.58 |
| 1 Log in | P | P | P | P |
| 2 Create task with due date (typed dd/mm/yyyy) and category | P | P | P | P |
| 3 Edit it | P | P | P | P |
| 4 Complete, then reopen | P | P | P | P |
| 5 Delete it | P | P | P | P |
| 6 Filter + search | P | P | P | P |
| 7 Dashboard + log out | P | P | P | P |
| Date field order shown (observation) | dd/mm/yyyy | dd/mm/yyyy | dd/mm/yyyy | dd/mm/yyyy |
| **TC result** | **Pass** | **Pass** | **Pass** | **Pass** |

Executed 2026-11-08. Task 'CMP <browser> task' saved as Work, 2026-11-18 (typed 18/11/2026 = D+10); filter Work + Open + 'Seed' listed only Seed no date and Seed overdue; dashboard 6/5/2/1/1 in every browser. Observations (A-3, not failures): Safari renders native selects as macOS pop-ups and its address bar showed the host only; Firefox renders the toggle glyph larger; Edge showed no visible difference from the Chrome baseline. DEF-006 observed in the Chrome run (Seed due today counted Overdue), linked only. Evidence: EV_TC-CMP-00x_2026-11-08_a (create), _b (filter), _c (dashboard).

## Configuration rows

| TC | Browser | Configuration | Screens | Result |
|---|---|---|---|---|
| TC-CMP-005 | Chrome 156 (device toolbar, Responsive) | 375 px wide | Task list, New task, Dashboard | **F** (DEF-016): laid out at 980 px (no viewport meta tag), scaled to about 38%, text not readable without pinch-zoom; _a, _b, _c, _g |
| TC-CMP-005 | Chrome 156 | 768 px wide | Task list, New task, Dashboard | P: fits, readable, no horizontal scroll; _d, _e, _f |
| TC-CMP-006 | Safari 26.5 (Responsive Design Mode) | 375 px wide | Task list, New task, Dashboard | P (DEF-016 observed, linked only): laid out at 512 px, scaled to about 73%, readable; table cells wrap; _a, _b, _c, _g |
| TC-CMP-006 | Safari 26.5 | 768 px wide | Task list, New task, Dashboard | P: fits, readable, no horizontal scroll; _d, _e, _f |
| TC-ACC-009 | Chrome 156 | 200% zoom (desktop window) | All screens | P (SC 1.4.4): all text and controls visible, no overlap; _b to _g |
| TC-ACC-009 | Chrome 156 | Window 1280 px wide, 400% zoom (320 CSS px reflow) | All screens | **F** (DEF-015): content reflows but the nav does not; Log out off-screen, horizontal scroll; _h to _p |

TC-GUI-010 (mobile responsiveness, checklist view) is judged from the TC-CMP-005/006 rows: Fail (DEF-016). TC-CMP result: 005 Fail, 006 Pass. Chrome device mode and Safari Responsive Design Mode treat a page without a viewport meta tag differently (980 px vs 512 px layout width).

## Limitations

Responsive modes change the viewport width only. They do not reproduce real device rendering, touch input, mobile browser UI or performance. No real phones or tablets were available.
