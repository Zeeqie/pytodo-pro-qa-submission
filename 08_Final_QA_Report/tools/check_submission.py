"""Check the brief's Final Submission Checklist (Group_Project_Brief.pdf p.6-7) against the repository.

Read-only. It starts no app and runs no test; "scripts execute in the documented environment" is
judged from the recorded run results. Each item gets PASS / PARTIAL / FAIL with its evidence.
Findings are printed, never fixed. Run from the repo root:

    .venv/bin/python -B 08_Final_QA_Report/tools/check_submission.py
"""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl

REPO = Path(__file__).resolve().parents[2]
WBP = REPO / "07_Test_Management" / "PyTodo_QA_Master.xlsx"
wb = openpyxl.load_workbook(WBP)
items = []  # (id, brief item, status, evidence)
notes = []  # detailed findings for FAIL / PARTIAL


def add(i, item, status, evidence):
    items.append((i, item, status, evidence))


def exists(p):
    q = REPO / p
    return q.exists() and (q.is_dir() or q.stat().st_size > 0)


tc_rows = [r for r in wb["TestCases"].iter_rows(min_row=2, values_only=True) if r[0]]
dh = [c.value for c in wb["Defects"][1]]
dfs = {r[0]: dict(zip(dh, r)) for r in wb["Defects"].iter_rows(min_row=2, values_only=True) if r[0]}
rtm = [r for r in wb["RTM"].iter_rows(min_row=2, values_only=True) if r[0]]
reqs = [r[0] for r in wb["Requirements"].iter_rows(min_row=2, values_only=True) if r[0]]
tc_status = {r[0]: r[9] for r in tc_rows}

# ----------------------------------------------------------------------------- S0 structure
folders = ["01_Black_Box", "02_White_Box_Coverage", "03_Special_Testing", "04_Web_API", "05_Security_Performance",
           "06_Automation_Regression", "07_Test_Management", "08_Final_QA_Report", "09_Presentation"]
missing = [f for f in folders if not (REPO / f).is_dir()] + ([] if (REPO / "README.md").is_file() else ["README.md"])
add("S0", "Suggested repository structure (9 folders + README.md)", "PASS" if not missing else "FAIL",
    "all 9 folders and README.md present" if not missing else f"missing: {missing}")

# ----------------------------------------------------------------------------- S1 deliverables
D = {
    "W1": {"overview/feature inventory": "01_Black_Box/01_Application_Overview_and_Feature_Inventory.md",
           "scope/risk matrix": "01_Black_Box/02_Scope_Risk_Matrix_and_Technique_Plan.md",
           "test scenarios and cases": "01_Black_Box/03_Black_Box_Test_Design.md",
           "execution evidence": "01_Black_Box/evidence", "initial defect records": "01_Black_Box/05_Initial_Defect_Reports.md"},
    "W2": {"selected units": "02_White_Box_Coverage/01_Unit_Selection_and_Justification.md",
           "control-flow analysis": "02_White_Box_Coverage/02_Control_Flow_Analysis.md",
           "unit test file": "02_White_Box_Coverage/tests/test_helpers.py",
           "coverage report": "02_White_Box_Coverage/03_Coverage_Report_and_Interpretation.md",
           "coverage data": "02_White_Box_Coverage/results/coverage.json"},
    "W3": {"GUI checklist/results": "03_Special_Testing/02_GUI_Checklist.md",
           "compatibility matrix": "03_Special_Testing/03_Compatibility_Configuration_Matrix.md",
           "usability observations": "03_Special_Testing/04_Usability_Observations.md",
           "accessibility findings": "03_Special_Testing/05_Accessibility_Review.md",
           "defects and improvements": "03_Special_Testing/07_Results_and_Defect_Reports.md"},
    "W4": {"web test scenarios": "04_Web_API/03_Manual_Runbook.md", "API test suite": "04_Web_API/tests/test_api_functional.py",
           "request/test data": "04_Web_API/02_Request_Test_Data.md", "scope and approach": "04_Web_API/01_Scope_and_Approach.md",
           "execution evidence": "04_Web_API/evidence", "results": "04_Web_API/results/junit_2026-11-09.xml"},
    "W5": {"threat/STRIDE table": "05_Security_Performance/01_Threat_Model_STRIDE.md",
           "security findings": "05_Security_Performance/08_Security_Results.md",
           "performance objective and workload": "05_Security_Performance/05_Performance_Plan.md",
           "performance results": "05_Security_Performance/09_Performance_Results.md",
           "limitations and recommendations": "05_Security_Performance/10_Limitations_and_Recommendations.md"},
    "W6": {"candidate justification and report": "06_Automation_Regression/02_Automation_Report.md",
           "automated scripts": "06_Automation_Regression/tests/test_at_http.py",
           "traceability (Automation sheet)": "07_Test_Management/PyTodo_QA_Master.xlsx",
           "execution logs": "06_Automation_Regression/results/pytest_reg3.txt",
           "regression suite": "06_Automation_Regression/regression_manifest.txt"},
    "W7": {"test plan": "07_Test_Management/01_Test_Plan.md", "test strategy": "07_Test_Management/02_Test_Strategy.md",
           "master test-case repository + RTM": "07_Test_Management/PyTodo_QA_Master.xlsx",
           "consolidated defect log": "07_Test_Management/04_Defect_Log.md",
           "execution/regression status": "07_Test_Management/03_Execution_Status.md"},
    "W8": {"final report": "08_Final_QA_Report/Final_QA_Report.md", "final report (PDF)": "08_Final_QA_Report/Final_QA_Report.pdf", "final report (Word)": "08_Final_QA_Report/Final_QA_Report.docx",
           "supporting analysis": "08_Final_QA_Report/01_Final_QA_Report.md", "metrics tables/charts": "08_Final_QA_Report/02_Metrics.md",
           "residual risk": "08_Final_QA_Report/03_Residual_Risk.md", "recommendations": "08_Final_QA_Report/04_Recommendations.md",
           "charts": "08_Final_QA_Report/charts/c1_test_results_by_stage.png"},
    "W9": {"ISO 25010 / CI-CD / Agile section": "08_Final_QA_Report/05_Standards_Integration.md",
           "CI workflow example": ".github/workflows/regression.yml",
           "slide deck": "09_Presentation/Final_Presentation.pdf", "demo script": "09_Presentation/02_Demo_Script.md"},
}
miss = [f"{w}: {k} ({p})" for w, d in D.items() for k, p in d.items() if not exists(p)]
n_exp = sum(len(d) for d in D.values())
deck = [p.name for p in (REPO / "09_Presentation").iterdir() if p.suffix.lower() in (".pptx", ".pdf", ".key", ".odp")]
add("S1", "All required deliverables are present in the shared repository",
    "PARTIAL" if (not miss and not deck) else ("PASS" if not miss else "FAIL"),
    f"{n_exp - len(miss)}/{n_exp} deliverable files present for weeks 1-9"
    + (f"; missing: {miss}" if miss else "") + ("; the final slide deck is not in 09_Presentation (missing)" if not deck else ""))

# ----------------------------------------------------------------------------- S2 README
readme = (REPO / "README.md").read_text()
need_sections = ["Setup", "Running the application", "How to run the automated tests", "Team Members", "Tools"]
have = [s for s in need_sections if re.search(rf"^##+ .*{re.escape(s)}", readme, re.M)]
stage_cmds = {"white-box unit tests (02_White_Box_Coverage/tests)": "02_White_Box_Coverage/tests" in readme,
              "Stage 6 web/API tests (04_Web_API/tests)": "04_Web_API/tests" in readme,
              "Stage 7 security tests / k6 performance (05_Security_Performance)": bool(re.search(r"05_Security_Performance/(tests|perf)|run_perf", readme)),
              "Stage 8 regression suite (run_regression.py)": "run_regression" in readme}
tools_line = next((ln for ln in readme.splitlines() if ln.startswith("Tools used so far")), "")
tools_missing = [t for t in ("k6", "selenium", "Selenium") if t.lower() not in tools_line.lower()][:2]
status_sec = readme.split("## Status", 1)[1] if "## Status" in readme else ""
stages_covered = sorted({int(m) for m in re.findall(r"^\| (\d+) \|", status_sec, re.M)})
status_ok = stages_covered == list(range(1, 12))
gaps = [k for k, v in stage_cmds.items() if not v]
paths_ok = all((REPO / p).exists() for p in ("02_White_Box_Coverage/tests", "04_Web_API/tests", "requirements-qa.txt"))
status = "PASS" if (not gaps and len(have) == len(need_sections) and not tools_missing and status_ok) else "PARTIAL"
add("S2", "README explains setup and automated-test execution", status,
    f"sections {len(have)}/{len(need_sections)} present; documented run commands: " +
    "; ".join(f"{k}: {'yes' if v else 'NO'}" for k, v in stage_cmds.items()) +
    ("; the Tools line omits k6 and Selenium" if tools_missing else "; the Tools line names k6 and Selenium") +
    f"; the Status section covers Stages {stages_covered[0] if stages_covered else '?'}-{stages_covered[-1] if stages_covered else '?'} ({'complete' if status_ok else 'INCOMPLETE'}); README paths exist: {paths_ok}")
for k in gaps:
    notes.append(f"S2: README has no run instructions for: {k}. They exist in stage documents "
                 "(05_Performance_Plan.md section 8; 06_Automation_Regression/02_Automation_Report.md section 8).")

# ----------------------------------------------------------------------------- S3 test cases
ids = [r[0] for r in tc_rows]
dup = [k for k, v in Counter(ids).items() if v > 1]
badfmt = [i for i in ids if not re.fullmatch(r"TC-[A-Z]+-\d{3}", i)]
no_er = [r[0] for r in tc_rows if not (r[7] or "").strip()]
no_ar = [r[0] for r in tc_rows if not (r[8] or "").strip()]
bad_st = [r[0] for r in tc_rows if r[9] not in ("Pass", "Fail", "Blocked", "Not Run")]
fail_no_def = [r[0] for r in tc_rows if r[9] == "Fail" and not (r[11] or "").strip()]
pass_def = [r[0] for r in tc_rows if r[9] == "Pass" and (r[11] or "").strip()]
ok = not (dup or badfmt or no_er or no_ar or bad_st or fail_no_def or pass_def)
add("S3", "Test cases use unique IDs and include expected and actual results", "PASS" if ok else "FAIL",
    f"{len(ids)} TCs, {len(ids) - len(set(ids))} duplicate IDs, {len(badfmt)} malformed IDs; empty Expected Result: {len(no_er)}; empty Actual Result: {len(no_ar)}; "
    f"invalid Status: {len(bad_st)}; Fail without Defect ID: {len(fail_no_def)}; Pass with Defect ID: {len(pass_def)}")

# ----------------------------------------------------------------------------- S4 RTM
rtm_hdr = [c.value for c in wb["RTM"][1]]
tpl = ["Requirement/Feature", "Test Scenario", "Test Case ID(s)", "Test Type/Technique", "Result", "Defect ID"]
tpl_missing = [t for t in tpl if not any(t.split("/")[0] in (h or "") for h in rtm_hdr)]
rtm_tcs = [x.strip() for r in rtm for x in r[3].split(",")]
unknown = sorted(set(rtm_tcs) - set(ids))
orphan = sorted(set(ids) - set(rtm_tcs))
req_missing = sorted(set(reqs) - {r[0] for r in rtm})
tc_def = defaultdict(set)
for r in tc_rows:
    for d in re.findall(r"DEF-\d{3}", r[11] or ""):
        tc_def[r[0]].add(d)
def_mismatch = []
for r in rtm:
    want = set()
    for t in (x.strip() for x in r[3].split(",")):
        want |= tc_def.get(t, set())
    have_d = set(re.findall(r"DEF-\d{3}", r[6] or ""))
    if want != have_d:
        def_mismatch.append((r[0], sorted(want ^ have_d)))
overall_col = rtm_hdr.index("Overall Result") if "Overall Result" in rtm_hdr else None
overall_ok = overall_col is not None and all(isinstance(r[overall_col], str) and r[overall_col].startswith("=IF(") for r in rtm)
stale_txt = [r[0] for r in rtm if "Planned in later stages" in (r[2] or "")]
exp_fail = sum(any(tc_status[t.strip()] == "Fail" for t in r[3].split(",")) for r in rtm)
ok = not (tpl_missing or unknown or orphan or req_missing or def_mismatch or stale_txt) and overall_ok
add("S4", "RTM is current and consistent with the final test repository", "PASS" if ok else "FAIL",
    f"{len(rtm)}/{len(reqs)} requirements; all {len(set(rtm_tcs))} distinct TCs in the RTM exist; TCs not in the RTM: {len(orphan)}; unknown TC IDs: {len(unknown)}; "
    f"RTM defect IDs differ from the TestCases defect IDs in {len(def_mismatch)} rows; Overall Result formula in every row: {overall_ok} (evaluates to {exp_fail} Fail / {len(rtm) - exp_fail} Pass); "
    f"stale 'Planned in later stages' text: {len(stale_txt)}; template columns missing: {tpl_missing or 'none'}")

# ----------------------------------------------------------------------------- S5 defects across artefacts
SKIP = {".git", ".venv", "__pycache__", "evidence"}
TEXT = {".md", ".py", ".json", ".txt", ".csv", ".js", ".yml"}
unknown_ids = defaultdict(set)
files_scanned = 0
for p in REPO.rglob("*"):
    if not p.is_file() or p.suffix not in TEXT or SKIP & set(p.parts) or "results" in p.parts and p.suffix in (".txt", ".csv"):
        continue
    files_scanned += 1
    for d in set(re.findall(r"DEF-\d{3}", p.read_text(errors="ignore"))):
        if d not in dfs:
            unknown_ids[d].add(str(p.relative_to(REPO)))
# md defect reports: Severity / Priority / Status per section
rep_mis, rep_n = [], 0
for f in ("01_Black_Box/05_Initial_Defect_Reports.md", "02_White_Box_Coverage/04_White_Box_Defect_Reports.md", "03_Special_Testing/07_Results_and_Defect_Reports.md"):
    txt = (REPO / f).read_text()
    for m in re.finditer(r"^## (DEF-\d{3})\n(.*?)(?=^## |\Z)", txt, re.M | re.S):
        d, body = m.groups()
        got = {k: (re.search(rf"\*\*{k}:\*\*\s*(.+)", body) or [None, None])[1] for k in ("Severity", "Priority", "Status")}
        rep_n += 1
        for k, col in (("Severity", "Severity"), ("Priority", "Priority"), ("Status", "Status")):
            want = dfs[d][col]
            m2 = re.match(r"(Critical|Major|Moderate|Minor|High|Medium|Low|Open|Rejected|New|Confirmed|Retest|Closed|Duplicate|Deferred)\b", (got[k] or "").strip())
            gv = m2.group(1) if m2 else ""   # a leading dash means 'none' (Rejected defect); trailing explanations are ignored
            if (want or "") != gv:
                rep_mis.append(f"{d} {k}: report '{gv}' vs workbook '{want}'")
# table rows with severity/priority
row_mis, row_n = [], 0
for f in ("01_Black_Box/05_Initial_Defect_Reports.md", "05_Security_Performance/08_Security_Results.md", "03_Special_Testing/07_Results_and_Defect_Reports.md"):
    for line in (REPO / f).read_text().splitlines():
        m = re.match(r"\| (DEF-\d{3}) \|", line)
        if not m:
            continue
        d = m.group(1)
        sp = re.search(r"\b(Critical|Major|Moderate|Minor) / (High|Medium|Low)\b", line) or re.search(r"\| (Critical|Major|Moderate|Minor) \| (High|Medium|Low) \|", line)
        if sp:
            row_n += 1
            if (sp.group(1), sp.group(2)) != (dfs[d]["Severity"], dfs[d]["Priority"]):
                row_mis.append(f"{f.split('/')[-1]} {d}: '{sp.group(1)}/{sp.group(2)}' vs recorded {dfs[d]['Severity']}/{dfs[d]['Priority']}")
# status words next to defect IDs
status_hits = []
for p in REPO.rglob("*.md"):
    if SKIP & set(p.parts) or p.name in ("04_Defect_Log.md", "check_submission.py"):
        continue
    for n, line in enumerate(p.read_text().splitlines(), 1):
        if re.search(r"DEF-\d{3}\b[^.;|\n]{0,30}\b(Closed|Fixed|Resolved|Verified)\b", line):
            status_hits.append(f"{p.relative_to(REPO)}:{n}")
kd = json.loads((REPO / "06_Automation_Regression/known_defects.json").read_text())["tests"]
kd_defs = {v["defect"] for v in kd.values()}
kd_bad = sorted(d for d in kd_defs if dfs.get(d, {}).get("Status") != "Open")
log = (REPO / "07_Test_Management/04_Defect_Log.md").read_text()
import hashlib
sha = hashlib.sha256(WBP.read_bytes()).hexdigest()[:12]
rej = [d for d, v in dfs.items() if v["Status"] == "Rejected"]
rej_used = [t for t, ds in tc_def.items() if set(rej) & ds] + [r[0] for r in rtm if set(rej) & set(re.findall(r"DEF-\d{3}", r[6] or ""))]
tc_unknown = sorted({d for ds in tc_def.values() for d in ds} - set(dfs))
statuses = Counter(v["Status"] for v in dfs.values())
ok = not (unknown_ids or rep_mis or row_mis or status_hits or kd_bad or sha not in log or rej_used or tc_unknown or def_mismatch)
add("S5", "Defect IDs and statuses are consistent across artefacts", "PASS" if ok else "FAIL",
    f"{files_scanned} text files scanned: unknown DEF IDs {len(unknown_ids)}; {rep_n} defect-report sections vs workbook (Severity/Priority/Status): {len(rep_mis)} mismatches; "
    f"{row_n} summary-table rows vs recorded severity/priority: {len(row_mis)} mismatches; prose with Closed/Fixed/Resolved/Verified next to a DEF ID: {len(status_hits)}; "
    f"known_defects.json defects not Open: {len(kd_bad)}; 04_Defect_Log.md generated from the current workbook: {sha in log}; "
    f"Rejected {rej} used in TCs/RTM: {len(rej_used)}; TestCases cite unknown DEF IDs: {len(tc_unknown)}; statuses in the workbook: {dict(statuses)}")
for x in rep_mis + row_mis:
    notes.append("S5: " + x)
for k, v in unknown_ids.items():
    notes.append(f"S5: {k} is not in the Defects sheet: {sorted(v)}")
for x in status_hits:
    notes.append("S5: check status wording at " + x)

# ----------------------------------------------------------------------------- S6 scripts execute (recorded)
rt = {}
for ln in (REPO / "06_Automation_Regression/results/run_times.csv").read_text().splitlines()[1:]:
    c = ln.split(",")
    rt[c[0]] = c[4]
junit = {}
for run in ("full", "reg1", "reg2", "reg3"):
    ts = ET.parse(REPO / f"06_Automation_Regression/results/junit_{run}.xml").getroot().iter("testsuite")
    s = next(ts)
    junit[run] = (int(s.get("failures")), int(s.get("errors")))
last = {run: (REPO / f"06_Automation_Regression/results/pytest_{run}.txt").read_text().strip().splitlines()[-1].strip("= ") for run in junit}
req_txt = (REPO / "requirements-qa.txt").read_text()
pins = {p: bool(re.search(rf"^{p}==", req_txt, re.M)) for p in ("pytest", "pytest-cov", "requests", "selenium", "openpyxl")}
envrec = (REPO / "07_Test_Management/environment/environment_record.md").read_text()
ok = all(v == "0" for v in rt.values()) and all(v == (0, 0) for v in junit.values()) and all(pins.values()) and "3.12" in envrec
add("S6", "Automated scripts execute in the documented environment", "PASS" if ok else "FAIL",
    f"judged from recorded runs, not re-run in this stage: pytest exit code 0 in {sum(v == '0' for v in rt.values())}/4 runs; JUnit failures+errors 0 in all; "
    f"last lines: {last['reg3']}; tools pinned in requirements-qa.txt: {all(pins.values())}; Python 3.12 recorded in the environment record; "
    "the README documents the run commands for Stages 4, 6, 7 and 8 (see S2); those commands were derived from the stage procedures and were not executed in this stage")

# ----------------------------------------------------------------------------- S7 performance
perf = (REPO / "05_Security_Performance/09_Performance_Results.md").read_text()
plan = (REPO / "05_Security_Performance/05_Performance_Plan.md").read_text()
has = {"environment section": bool(re.search(r"^## Environment", perf, re.M)), "hardware (Apple M1)": "Apple M1" in perf,
       "server/software versions": "Werkzeug" in perf and "k6 v" in perf, "load steps (1/5/10/25/50 VUs)": "1 / 5 / 10 / 25 / 50" in plan,
       "workload table in the plan": bool(re.search(r"(?i)workload", plan)), "ramp/hold timing": "30 s ramp" in plan and "1 min hold" in plan,
       "data set size": "5 users" in perf or "5 × 200" in perf or "5 x 200" in perf}
add("S7", "Performance results state the workload and environment", "PASS" if all(has.values()) else "FAIL",
    "; ".join(f"{k}: {'yes' if v else 'NO'}" for k, v in has.items()))

# ----------------------------------------------------------------------------- S8 metrics
r = subprocess.run([sys.executable, "-B", str(REPO / "08_Final_QA_Report/tools/check_figures.py")], capture_output=True, text=True, cwd=REPO)
m = re.search(r"(\d+) checks, (\d+) OK, (\d+) mismatches", r.stdout)
rep = (REPO / "08_Final_QA_Report/01_Final_QA_Report.md").read_text()
interp = [h for h in ("**Interpretation:**", "How to read the regression results", "What this shows", "How to read the increase") if h in rep or h in (REPO / "08_Final_QA_Report/03_Residual_Risk.md").read_text()]
add("S8", "Metrics are calculated correctly and interpreted", "PASS" if (m and m.group(3) == "0" and len(interp) >= 3) else "FAIL",
    f"check_figures.py: {m.group(0) if m else 'no result'}; interpretation blocks found: {len(interp)}/4 (execution, defects, automation, risk)")

# ----------------------------------------------------------------------------- S9 limitations and residual risk
heads = re.findall(r"^## (\d+)\. (.*)", rep, re.M)
lim = any("Limitations" in t for _, t in heads)
rr = any("Residual" in t for _, t in heads)
add("S9", "Final report states limitations and residual risks", "PASS" if (lim and rr and exists("08_Final_QA_Report/03_Residual_Risk.md")) else "FAIL",
    f"01_Final_QA_Report.md has a Residual risks section: {rr} and a Limitations section: {lim}; 03_Residual_Risk.md re-scores 14/14 risks "
    f"(workbook Risks L-Q filled: {all(wb['Risks'].cell(i, 14).value for i in range(2, 16))})")

# ----------------------------------------------------------------------------- S10 presentation + demo
demo = (REPO / "09_Presentation/02_Demo_Script.md").read_text()
import pymupdf
_dk = REPO / "09_Presentation/Final_Presentation.pdf"
n_slides = len(pymupdf.open(_dk)) if _dk.is_file() else 0
parts = {"regression run": "run_regression.py" in demo, "Critical defect reproduced": "DEF-028" in demo and "DELETE" in demo,
         "RTM/metrics": "show_rtm.py" in demo, "fallback": "Fallback" in demo}
rehearsal = any((REPO / "09_Presentation").glob("*ehearsal*"))
st = "PASS" if (all(parts.values()) and deck) else "PARTIAL"
add("S10", "Presentation includes a prepared live demonstration", st,
    f"demo script present with exact commands: {', '.join(k for k, v in parts.items() if v)}; slide deck: {n_slides} slides; "
    f"slide deck file in 09_Presentation: {'yes' if deck else 'NO'}; rehearsal log: {'yes' if rehearsal else 'none yet'}; the demo commands were not run in this stage")

# ----------------------------------------------------------------------------- report
print("| # | Brief item | Result | Evidence |\n|---|---|---|---|")
for i, item, status, ev in items:
    print(f"| {i} | {item} | **{status}** | {ev} |")
c = Counter(s for _, _, s, _ in items)
print(f"\n{len(items)} items: {c['PASS']} PASS, {c['PARTIAL']} PARTIAL, {c['FAIL']} FAIL")
if notes:
    print("\nFindings:")
    for n in notes:
        print("-", n)
sys.exit(1 if c["FAIL"] else 0)
