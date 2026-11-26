# 03_Special_Testing

GUI, compatibility/configuration, usability and accessibility testing (brief: "Project Week 3 – GUI, Compatibility, Usability and Accessibility Testing").

**Status:** Stage 5B executed 2026-11-07/08: 26 test cases, 19 Pass, 7 Fail; new defects DEF-009..016 (DEF-013 Rejected); 19 usability observations, 8 improvements. Results: [07_Results_and_Defect_Reports.md](07_Results_and_Defect_Reports.md).

| File | What it is |
|---|---|
| [01_Scope_and_Approach.md](01_Scope_and_Approach.md) | Testing types, scope, oracle (R1), assumptions A-2/A-3, environment, risks, limitations, brief coverage |
| [02_GUI_Checklist.md](02_GUI_Checklist.md) | Checklist mapping (brief/STQA06 → TC-GUI) and results grid (TC × screen) |
| [03_Compatibility_Configuration_Matrix.md](03_Compatibility_Configuration_Matrix.md) | Browser matrix (7-step sanity flow × 4 browsers) and configuration rows (375/768, 200% zoom) |
| [04_Usability_Observations.md](04_Usability_Observations.md) | UO-### observation log, IMP-### recommendations, hallway test protocol and results |
| [05_Accessibility_Review.md](05_Accessibility_Review.md) | WCAG 2.2 AA: POUR table, SC list, tool results, VoiceOver, severity rule |
| [06_Manual_Execution_Runbook.md](06_Manual_Execution_Runbook.md) | Sessions S0-S4 with steps, expected results, evidence names and "Evidence to send" lists |
| [07_Results_and_Defect_Reports.md](07_Results_and_Defect_Reports.md) | Stage 5B results per TC, defect reports DEF-009..016, usability summary, review notes, evidence limitations |
| `evidence/` | Screenshots (naming: README rule + shared-shot exception R11) |

Test cases TC-GUI-001..011, TC-ACC-001..009, TC-CMP-001..006 are in the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx), linked to NFR-02 / NFR-03 in the RTM. Full tool exports (WAVE, axe, Lighthouse) go to `../tools_out/stage5/` and are never committed.
