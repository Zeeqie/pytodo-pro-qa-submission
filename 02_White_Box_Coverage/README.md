# 02_White_Box_Coverage

White-box testing and coverage (brief: "Project Week 2 – White-Box Testing and Coverage"). The units under test are the four functions in `pytodo-pro/helpers.py`. The app is read-only; its source is not copied here (single lines are quoted with file:line).

**Result (2026-11-06):** 32 pytest tests, 28 pass, 4 fail (DEF-006, DEF-001, DEF-007, DEF-008); helpers.py statement coverage 100% (31/31), branch coverage 100% (18/18).

## Files

| File | What it is |
|---|---|
| [01_Unit_Selection_and_Justification.md](01_Unit_Selection_and_Justification.md) | The 4 selected units, linked REQ/Risk IDs, defects and recon leads, and why app.py routes are not unit-tested here |
| [02_Control_Flow_Analysis.md](02_Control_Flow_Analysis.md) | Per unit: node table, ASCII control flow graph, decisions, V(G) three ways, basis paths, data flow, spec-vs-code differences, assumptions (A-1) |
| [03_Coverage_Report_and_Interpretation.md](03_Coverage_Report_and_Interpretation.md) | Run command, environment, results per TC, statement/branch coverage with formulas, interpretation |
| [04_White_Box_Defect_Reports.md](04_White_Box_Defect_Reports.md) | New defects DEF-007, DEF-008 found by the unit tests |
| [pytest.ini](pytest.ini) | pytest settings and markers for this folder only |
| [tests/conftest.py](tests/conftest.py) | Puts the app folder on `sys.path` (`PYTODO_APP_DIR`, default `../pytodo-pro`) and switches off bytecode writing |
| [tests/test_helpers.py](tests/test_helpers.py) | One test function per TC-WB-001..032 (`test_tc_wb_###_<short>`) |
| [results/](results/) | `pytest_run_<date>.txt` (console output incl. term-missing coverage), `junit_<date>.xml`, `coverage.json`, `coverage.xml`. No app source in these files. |
| [code_inventory.csv](code_inventory.csv) | Function list with line ranges and decision counts for app.py and helpers.py (from `tools/code_inventory.py`) |
| [tools/code_inventory.py](tools/code_inventory.py) | Read-only, ast-based code inventory script |
| [tools/verify_node_lines.py](tools/verify_node_lines.py) | Checks every node/decision table row in 02_Control_Flow_Analysis.md against the text of helpers.py (reads it as text, never imports it) |

The test cases are also in the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx), with results, and linked in its RTM sheet.

## How to run

From the repo root `pytodo-pro-qa/` (setup once: `.venv/bin/pip install -r requirements-qa.txt`):

```bash
COVERAGE_FILE=/tmp/.coverage_pytodo PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest 02_White_Box_Coverage/tests \
  -p no:cacheprovider -v \
  --junitxml=02_White_Box_Coverage/results/junit_<YYYY-MM-DD>.xml \
  --cov=helpers --cov-branch --cov-report=term-missing \
  --cov-report=json:02_White_Box_Coverage/results/coverage.json \
  --cov-report=xml:02_White_Box_Coverage/results/coverage.xml \
  --cov-report=html:../tools_out/coverage_html
```

- `-B`, `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` keep pytest from writing anything into `../pytodo-pro`.
- The HTML coverage report shows the full app source, so it goes outside the repo and is never committed.
- A non-zero exit code is expected while the app defects make tests fail.

Check the node tables (from the workspace root):

```bash
python3 -I -B pytodo-pro-qa/02_White_Box_Coverage/tools/verify_node_lines.py
```
