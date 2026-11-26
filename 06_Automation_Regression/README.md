# 06_Automation_Regression

Stage 8 – brief "Project Week 6 - Test Automation and Regression".

| File | Content |
|---|---|
| [00_Recon_Automation.md](00_Recon_Automation.md) | Inventory, candidate scoring of all 85 manual TCs, decisions Q1–Q11, final AT list and mapping |
| [01_Change_Log.md](01_Change_Log.md) | Frozen-Expected-Results rule, tooling and environment changes, test bugs, run record |
| [02_Automation_Report.md](02_Automation_Report.md) | Candidate justification, traceability, results of the full run and 3 regression runs, flakiness, manual vs automated time, benefits and limitations, usage |
| `run_regression.py` | **One command** for a full or regression run (see the report, Section 8) |
| `aut_harness.py`, `aut_plugin.py` | Reuse the Stage 6 guard/client/evidence log by import; one-time guard, evidence redirection, manifest, strict-xfail map (no Stage 6/7 file changed) |
| `known_defects.json` | Tests that fail for a known **Open** defect (strict xfail) |
| `regression_manifest.txt` | Referenced Stage 4/6/7 tests in the regression suite (node IDs) |
| `tests/` | 23 AT tests: `test_at_http.py` (15), `test_at_browser.py` (4, Selenium), `test_at_html_checks.py` (4 proxies) |
| `results/` | JUnit XML, console reports, xfail details, run times |
| `evidence/<run>/` | Per-test logs (cookie values redacted), Selenium failure screenshots/page source, browser versions |

Traceability: workbook sheet **Automation** (AT ID, original TC, requirement, defect, tool, result per run, runtime).
