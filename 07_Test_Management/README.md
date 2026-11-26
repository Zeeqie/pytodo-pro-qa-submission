# 07_Test_Management

Purpose: test plan, test strategy, master workbook (features, risks, test cases, defects, RTM, metrics), execution status, revision log, and supporting records.

## Single source of truth

**[PyTodo_QA_Master.xlsx](PyTodo_QA_Master.xlsx) is the single source of truth** for requirements, features, risks, test cases, defects, the RTM and metrics. Sheets: README, Requirements, Features, Risks, TestCases, Defects, RTM, Automation, Metrics.

Markdown documents elsewhere in the repository (for example `01_Black_Box/01_Application_Overview_and_Feature_Inventory.md` and `01_Black_Box/02_Scope_Risk_Matrix_and_Technique_Plan.md`) are readable views of the workbook. If a document and the workbook disagree, the workbook wins, and the document is corrected and logged in `revision_log.md`.

## Contents

- `PyTodo_QA_Master.xlsx` - master workbook (single source of truth)
- `01_Test_Plan.md` - test plan (brief W7, STQA0910 s.10), draft 0.2
- `02_Test_Strategy.md` - test strategy (STQA0910 s.11), draft 0.2
- `03_Execution_Status.md` - test execution and regression status
- `04_Defect_Log.md` - consolidated defect log, **generated** from the Defects sheet by `tools/gen_defect_log.py` (do not edit by hand)
- `tools/` - generator for the defect log
- `revision_log.md` - changes to earlier artefacts and the evidence behind them
- `app_baseline/` - integrity script, hash manifest, source fingerprint, integrity results
- `environment/` - environment record, pip freeze, smoke check
- `recon/` - Stage 1 read-only reconnaissance of PyTodo Pro (unverified leads, not defects)
- `reference/` - course project brief
