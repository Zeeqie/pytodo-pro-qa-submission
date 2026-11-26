# Change Log – Test Automation and Regression (Stage 8)

**Frozen Expected Results:** every AT test checks the Expected Result of its original manual test case, copied verbatim into the test docstring from the TestCases sheet. No new oracle is introduced. A failing AT is a finding about the app; expected values are never adjusted to the app. Known open defects are handled with strict xfail from `known_defects.json` (decision Q7), never by editing an expected value.

## Tooling changes

| Date | File | Change | Reason | Expected Result changed? |
|---|---|---|---|---|
| 2026-11-12 (after the full run, before regression run 1) | aut_plugin.py | Each xfail/XPASS now appends its node ID, defect, outcome and the **assertion message** to `results/xfail_details_<run>.txt` | An xfail hides the assertion text in the console and JUnit report, so a test could fail for a reason other than its defect unnoticed. For the full run each of the 10 xfails was verified manually from its evidence log (all matched their defect, see 02_Automation_Report.md) | No |

## Environment changes during the stage

| Date | Item | Change |
|---|---|---|
| 2026-11-12 | Chrome | Auto-updated from 156 (Stages 5–7) and 157.0.8103.39 (recon, 2026-11-11) to **157.0.8103.51**; Selenium Manager supplied chromedriver **157.0.8103.50** |

## Test bugs fixed after execution

| Date | Test | Fix | Reason | Re-run |
|---|---|---|---|---|

## Run record

| Run | Date | Scope | Result | Wall time |
|---|---|---|---|---|
| full | 2026-11-12 | 23 AT, fresh copy | 13 Pass, 10 XFAIL (known open defects), 0 Fail/XPASS/Error; every xfail verified from its evidence log | 27.4 s |
| reg1 | 2026-11-12 | 39 regression cases, fresh copy | 9 Pass, 30 XFAIL, 0 Fail/XPASS/Error | 16.8 s |
| reg2 | 2026-11-12 | 39 regression cases, fresh copy | 9 Pass, 30 XFAIL, 0 Fail/XPASS/Error | 21.0 s |
| reg3 | 2026-11-12 | 39 regression cases, fresh copy | 9 Pass, 30 XFAIL, 0 Fail/XPASS/Error | 17.8 s |

No test bugs were found, so no test was changed or re-run.
