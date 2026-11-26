# 08_Final_QA_Report

Brief Week 8 "SQA, Metrics and Final Quality Evaluation" (Stage 10A/10B) and the Week 9 standards integration (Stage 11A).

| File | Content |
|---|---|
| [Final_QA_Report.md](Final_QA_Report.md) | **The final report (academic format)**: cover, contents, list of tables and figures, group membership and roles, Chapters 1–7, APA 7 references and Appendices A–D. Written from 01–05 and the workbook; every figure in it is checked by `tools/check_figures.py` |
| [Final_QA_Report.docx](Final_QA_Report.docx), [Final_QA_Report.pdf](Final_QA_Report.pdf) | The same report as Word and PDF: A4, Times New Roman 12 pt, numbered uppercase chapter headings and numbered sub-sections, dot-leader contents, roman page numbers for the front matter and arabic from Chapter 1, numbered tables and figures, 7 embedded charts, no author or tool metadata. **Generated** by `tools/build_final_report.py` (pandoc for the .docx, Microsoft Word for the contents and the PDF); do not edit by hand |
| [01_Final_QA_Report.md](01_Final_QA_Report.md) | Supporting analysis (source of the report): integrated findings: counts and rates, defects by severity and feature, coverage and automation, API/usability/security/performance evidence, residual risk, prevention, overall assessment, limitations |
| [02_Metrics.md](02_Metrics.md) | Metrics tables and charts, including defect density per KLOC (STQA1112 s.7). **Generated** by `tools/build_metrics.py`; do not edit by hand |
| [03_Residual_Risk.md](03_Residual_Risk.md) | Re-score of every risk (Stage 2 vs residual), with the rule, the reasons and the untested areas |
| [04_Recommendations.md](04_Recommendations.md) | Prioritised product fixes, process improvements and future testing |
| [05_Standards_Integration.md](05_Standards_Integration.md) | Week 9: ISO/IEC 25010 characteristics evaluated and not adequately evaluated, standards and maturity context, regression suite in CI/CD, Agile/DevOps improvements |
| `charts/` | PNG charts c1–c7, produced by `tools/build_metrics.py` (no manual images) |
| `assets/utp_logo.png` | University logo used on the cover page |
| `tools/build_metrics.py` | Reads the workbook and existing evidence; writes `charts/*.png`, `02_Metrics.md` and `tools/figures.json` |
| `tools/check_figures.py` | Recounts every figure from the workbook and checks it against `figures.json`, the text of the final report (tables 3.1–7.2, appendices A and B, citations, numbering) and of 01–05; prints mismatches, changes nothing |
| `tools/build_final_report.py` | Builds the .docx and .pdf from `Final_QA_Report.md` and checks them (`docx`, `pdf`, `pages`, `check` steps; `check --render DIR` also writes page images). The check confirms: every word inside the margins, 7 charts embedded and inside the margins, no table cell text lost, roman and arabic page numbers correct, contents entries and the list of tables and figures equal to the real pages, metadata empty |
| `tools/show_rtm.py` | Prints RTM rows with the linked defects and the derived Overall Result (read-only; used in the live demo) |
| `tools/check_submission.py` | Checks the brief's Final Submission Checklist (p.6-7) against the repository: PASS / PARTIAL / FAIL per item with evidence (read-only) |

Rebuild and check (from the repo root; the app is not started and no test is run). The report build needs pandoc and, for the PDF, Microsoft Word on macOS:

```bash
.venv/bin/python -B 08_Final_QA_Report/tools/build_metrics.py
.venv/bin/python -B 08_Final_QA_Report/tools/check_figures.py
.venv/bin/python -B 08_Final_QA_Report/tools/build_final_report.py   # docx, pdf, pages, check
```

The CI workflow example is [../.github/workflows/regression.yml](../.github/workflows/regression.yml) (manual trigger only, not yet run). Presentation material: [../09_Presentation/](../09_Presentation/).
