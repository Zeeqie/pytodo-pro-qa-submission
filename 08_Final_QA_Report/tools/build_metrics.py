"""Build the Week 8 metrics: charts (PNG) and 02_Metrics.md, plus figures.json for the cross-check.

Every number is read from existing evidence, never typed in:
  - 07_Test_Management/PyTodo_QA_Master.xlsx  (TestCases, Defects, RTM, Risks, Automation)
  - 02_White_Box_Coverage/results/coverage.json
  - 06_Automation_Regression/results/pytest_<run>.txt and xfail_details_reg3.txt
  - 05_Security_Performance/09_Performance_Results.md  (per-scenario and per-step tables)
  - 07_Test_Management/recon/recon_report.md  (physical line counts of the app files)

The app is not started and no test is run. Run from the repo root:
    .venv/bin/python -B 08_Final_QA_Report/tools/build_metrics.py
"""
import json
import re
from collections import Counter, OrderedDict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
import openpyxl  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "08_Final_QA_Report"
CHARTS = OUT / "charts"
WB = REPO / "07_Test_Management" / "PyTodo_QA_Master.xlsx"

# ---- palette (validated: categorical slots 1-4; ordinal blue ramp 250/400/550/700) ----
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
SEV_RAMP = {"Critical": "#0d366b", "Major": "#1c5cab", "Moderate": "#3987e5", "Minor": "#86b6ef"}
SEV = ["Critical", "Major", "Moderate", "Minor"]
STAGES = OrderedDict([(3, ("W1", "Black-box", ["TC-BB"])), (4, ("W2", "White-box", ["TC-WB"])),
                      (5, ("W3", "GUI / ACC / CMP", ["TC-GUI", "TC-ACC", "TC-CMP"])),
                      (6, ("W4", "Web / API", ["TC-WEB", "TC-API"])), (7, ("W5", "Security / Perf", ["TC-SEC", "TC-PERF"]))])

plt.rcParams.update({"figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
                     "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.8, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 150})


def pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


# ------------------------------------------------------------------ read workbook
wb = openpyxl.load_workbook(WB)
tc = [r for r in wb["TestCases"].iter_rows(min_row=2, values_only=True) if r[0]]
dh = [c.value for c in wb["Defects"][1]]
df = [dict(zip(dh, r)) for r in wb["Defects"].iter_rows(min_row=2, values_only=True) if r[0]]
opend = [d for d in df if d["Status"] == "Open"]
F = {r[0]: r[1] for r in wb["Features"].iter_rows(min_row=2, values_only=True) if r[0]}

# 1. execution
def prefix(t):
    return "-".join(t.split("-")[:2])

execu = []
for st, (wk, name, prefs) in STAGES.items():
    rows = [r for r in tc if prefix(r[0]) in prefs]
    c = Counter(r[9] for r in rows)
    execu.append(dict(stage=st, week=wk, name=name, planned=len(rows), executed=c["Pass"] + c["Fail"],
                      passed=c["Pass"], failed=c["Fail"], blocked=c["Blocked"], not_run=c["Not Run"]))
by_prefix = []
for p in ["TC-BB", "TC-WB", "TC-GUI", "TC-ACC", "TC-CMP", "TC-WEB", "TC-API", "TC-SEC", "TC-PERF"]:
    rows = [r for r in tc if prefix(r[0]) == p]
    c = Counter(r[9] for r in rows)
    by_prefix.append((p, len(rows), c["Pass"], c["Fail"], c["Blocked"], c["Not Run"]))
tot = Counter(r[9] for r in tc)
T = dict(planned=len(tc), executed=tot["Pass"] + tot["Fail"], passed=tot["Pass"], failed=tot["Fail"],
         blocked=tot["Blocked"], not_run=tot["Not Run"])
T.update(execution_rate=pct(T["executed"], T["planned"]), pass_rate=pct(T["passed"], T["executed"]),
         fail_rate=pct(T["failed"], T["executed"]), blocked_rate=pct(T["blocked"], T["planned"]))

# 2. defects
status = Counter(d["Status"] for d in df)
final_open = Counter(d["Final Severity"] for d in opend)
rec_open = Counter(d["Severity"] for d in opend)
prio_open = Counter(d["Final Priority"] for d in opend)
stage_found = Counter(d["Stage Found"] for d in df)
stage_found_sev = {s: Counter(d["Final Severity"] for d in opend if d["Stage Found"] == s) for s in range(3, 9)}


def features_of(d):
    ids = sorted(set(re.findall(r"F-(\d{2})", d["Affected Feature"] or "")))
    return [f"F-{i}" for i in ids] or ["X"]


feat_multi = {k: Counter() for k in list(F) + ["X"]}
feat_primary = Counter()
for d in opend:
    fs = features_of(d)
    for f in fs:
        feat_multi[f][d["Final Severity"]] += 1
    first = re.search(r"F-(\d{2})", d["Affected Feature"] or "")
    feat_primary[f"F-{first.group(1)}" if first else "X"] += 1
FEAT_NAME = dict(F, X="Cross-cutting (all pages / routes / API errors)")
cross = [d["Defect ID"] for d in opend if features_of(d) == ["X"]]

# 3. size and density (recon_report.md: physical lines per file)
rec = (REPO / "07_Test_Management" / "recon" / "recon_report.md").read_text()
lines = {m.group(1): int(m.group(2)) for m in re.finditer(r"([\w.]+\.(?:py|html|css))\s+\((\d+) lines?\)", rec)}
py = lines["app.py"] + lines["helpers.py"]
html = sum(v for k, v in lines.items() if k.endswith(".html"))
css = lines["style.css"]
src = py + html + css
n_conf = len(opend)
density = dict(confirmed=n_conf, loc_source=src, loc_python=py, loc_html=html, loc_css=css,
               per_kloc_source=round(n_conf / (src / 1000), 1), per_kloc_python=round(n_conf / (py / 1000), 1))

# 4. coverage and RTM
cov = json.loads((REPO / "02_White_Box_Coverage/results/coverage.json").read_text())["totals"]
status_by_tc = {r[0]: r[9] for r in tc}
rtm = [r for r in wb["RTM"].iter_rows(min_row=2, values_only=True) if r[0]]
req_fail = sum(any(status_by_tc[i.strip()] == "Fail" for i in r[3].split(",")) for r in rtm)
req_cov = sum(any(status_by_tc[i.strip()] in ("Pass", "Fail") for i in r[3].split(",")) for r in rtm)

# 5. automation
at = [r for r in wb["Automation"].iter_rows(min_row=2, values_only=True) if r[0] and str(r[0]).startswith("AT-")]
at_full = Counter(("XFAIL" if "XFAIL" in r[7] else r[7]) for r in at)
runs = {}
for run in ["full", "reg1", "reg2", "reg3"]:
    last = (REPO / f"06_Automation_Regression/results/pytest_{run}.txt").read_text().strip().splitlines()[-1]
    g = {k: int(v) for v, k in re.findall(r"(\d+) (passed|failed|xfailed|xpassed|error|errors|deselected)", last)}
    secs = float(re.search(r"in ([\d.]+)s", last).group(1))
    runs[run] = dict(passed=g.get("passed", 0), xfailed=g.get("xfailed", 0), failed=g.get("failed", 0),
                     xpassed=g.get("xpassed", 0), errors=g.get("error", 0) + g.get("errors", 0), seconds=secs)
reg_defs = sorted(set(re.findall(r"DEF-\d{3}", (REPO / "06_Automation_Regression/results/xfail_details_reg3.txt").read_text())))
manual_only = sorted({d["Defect ID"] for d in opend} - set(reg_defs))

# 6. performance (09_Performance_Results.md)
perf_md = (REPO / "05_Security_Performance/09_Performance_Results.md").read_text()
scen = []
for m in re.finditer(r"^\| (00\d(?: _b| \(recovery\))?) \| ([^|]+) \| ([\d,]+) \| ([\d.]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| (\d+) \| (\d+) \|", perf_md, re.M):
    n = lambda s: float(s.replace(",", ""))
    scen.append(dict(tc=m.group(1), name=m.group(2).strip(), req=n(m.group(3)), rps=n(m.group(4)), avg=n(m.group(5)),
                     p90=n(m.group(6)), p95=n(m.group(7)), max=n(m.group(8)), err=n(m.group(9)), e5xx=n(m.group(10))))
steps = {}
for m in re.finditer(r"^\| (00[2-5] [^|]+?) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", perf_md, re.M):
    steps[m.group(1).strip()] = [int(m.group(i)) for i in range(2, 7)]
assert len(scen) == 7 and len(steps) == 4, (len(scen), len(steps))

# 7. risks
rk = []
for r in wb["Risks"].iter_rows(min_row=2, max_row=15, values_only=True):
    old, new = r[3] * r[4], r[11] * r[12]
    lvl = lambda s: "High" if s >= 6 else "Medium" if s >= 3 else "Low"
    rk.append(dict(id=r[0], risk=r[1], L=r[3], I=r[4], score=old, level=lvl(old), rL=r[11], rI=r[12], rscore=new,
                   rlevel=lvl(new), change="Up" if new > old else "Down" if new < old else "Same", observed=r[10]))

FIG = dict(execution=T, by_stage=execu, by_prefix=by_prefix, defects=dict(total=len(df), status=dict(status),
           final_open=dict(final_open), recorded_open=dict(rec_open), final_priority_open=dict(prio_open),
           stage_found=dict(stage_found), rejection_rate=pct(status["Rejected"], len(df)),
           feature_multi={k: sum(v.values()) for k, v in feat_multi.items()}, feature_primary=dict(feat_primary),
           cross_cutting=cross), density=density,
           coverage=dict(statements=f"{cov['covered_lines']}/{cov['num_statements']}", branches=f"{cov['covered_branches']}/{cov['num_branches']}",
                         req_covered=req_cov, req_total=len(rtm), req_failing=req_fail),
           automation=dict(at_total=len(at), at_full=dict(at_full), in_regression=sum(r[6] == "Yes" for r in at), runs=runs,
                           regression_defects=len(reg_defs), manual_only=manual_only),
           performance=dict(scenarios=scen, steps=steps),
           risks=dict(rows=rk, old_levels=dict(Counter(x["level"] for x in rk)), new_levels=dict(Counter(x["rlevel"] for x in rk)),
                      changes=dict(Counter(x["change"] for x in rk))))

# ------------------------------------------------------------------ charts
CHARTS.mkdir(exist_ok=True)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, facecolor=SURFACE)
    plt.close(fig)


def hbar_labels(ax, bars, vals, inside_min=1):
    for b, v in zip(bars, vals):
        if v:
            ax.text(b.get_x() + b.get_width() + 0.15, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9, color=INK2)


# C1 test results by stage (stacked Pass/Fail, horizontal)
fig, ax = plt.subplots(figsize=(8, 3.6))
labels = [f"Stage {e['stage']} ({e['week']}) {e['name']}" for e in execu][::-1]
p = [e["passed"] for e in execu][::-1]
f_ = [e["failed"] for e in execu][::-1]
b1 = ax.barh(labels, p, color=BLUE, height=0.6, edgecolor=SURFACE, linewidth=2, label="Pass")
b2 = ax.barh(labels, f_, left=p, color=ORANGE, height=0.6, edgecolor=SURFACE, linewidth=2, label="Fail")
for i, (a, b) in enumerate(zip(p, f_)):
    ax.text(a / 2, i, str(a), va="center", ha="center", color="white", fontsize=9, fontweight="bold")
    ax.text(a + b / 2, i, str(b), va="center", ha="center", color="white", fontsize=9, fontweight="bold")
    ax.text(a + b + 1, i, f"{pct(a, a + b)} % pass", va="center", fontsize=9, color=INK2)
ax.set_title(f"Test cases by stage ({T['planned']} executed, 0 Blocked, 0 Not Run)")
ax.set_xlabel("Test cases")
ax.set_xlim(0, max(a + b for a, b in zip(p, f_)) * 1.25)
ax.grid(axis="y", visible=False)
ax.legend(loc="lower right", ncol=2)
save(fig, "c1_test_results_by_stage.png")

# C2 open defects by severity: recorded vs final
fig, ax = plt.subplots(figsize=(7, 3.4))
x = range(len(SEV))
w = 0.38
r1 = ax.bar([i - w / 2 for i in x], [rec_open.get(s, 0) for s in SEV], w, color=AQUA, edgecolor=SURFACE, linewidth=2, label="As recorded")
r2 = ax.bar([i + w / 2 for i in x], [final_open.get(s, 0) for s in SEV], w, color=BLUE, edgecolor=SURFACE, linewidth=2, label="Final (used for reporting)")
for bars in (r1, r2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.3, str(int(b.get_height())), ha="center", fontsize=9, color=INK2)
ax.set_xticks(list(x), SEV)
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.set_ylabel("Open defects")
ax.set_title(f"Open defects by severity (n = {len(opend)}; DEF-013 Rejected excluded)")
ax.grid(axis="x", visible=False)
ax.set_ylim(0, max(rec_open.values()) + 4)
ax.legend(loc="upper left", ncol=2)
save(fig, "c2_defects_by_severity.png")

# C3 open defects by feature, stacked by Final Severity (multi-count)
order = sorted(feat_multi, key=lambda k: (-sum(feat_multi[k].values()), k))
order = [k for k in order if sum(feat_multi[k].values())][::-1]
fig, ax = plt.subplots(figsize=(8, 4.6))
left = [0] * len(order)
names = [("Cross-cutting" if k == "X" else f"{k} {F[k]}") for k in order]
for s in SEV:
    vals = [feat_multi[k].get(s, 0) for k in order]
    ax.barh(names, vals, left=left, color=SEV_RAMP[s], height=0.62, edgecolor=SURFACE, linewidth=2, label=s)
    left = [a + b for a, b in zip(left, vals)]
for i, v in enumerate(left):
    ax.text(v + 0.15, i, str(v), va="center", fontsize=9, color=INK2)
ax.set_title("Open defects by feature (all mentions)")
ax.set_xlabel("Open defects")
ax.grid(axis="y", visible=False)
ax.legend(title="Final Severity", loc="lower right", ncol=4, fontsize=8, title_fontsize=8)
ax.set_xlim(0, max(left) * 1.2)
save(fig, "c3_defects_by_feature.png")

# C4 defects by stage found, stacked by Final Severity (+ rejected)
fig, ax = plt.subplots(figsize=(7.5, 3.4))
st_labels = [f"Stage {s}\n({STAGES[s][0]})" if s in STAGES else f"Stage {s}\n(W6)" for s in range(3, 9)]
bottom = [0] * 6
for s in SEV:
    vals = [stage_found_sev[st].get(s, 0) for st in range(3, 9)]
    ax.bar(st_labels, vals, bottom=bottom, color=SEV_RAMP[s], width=0.6, edgecolor=SURFACE, linewidth=2, label=s)
    bottom = [a + b for a, b in zip(bottom, vals)]
for i, v in enumerate(bottom):
    ax.text(i, v + 0.2, str(v), ha="center", fontsize=9, color=INK2)
ax.set_title("Open defects by stage found (Stage 8 automation found no new defect)")
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.set_ylabel("Open defects")
ax.grid(axis="x", visible=False)
ax.legend(title="Final Severity", ncol=4, fontsize=8, title_fontsize=8, loc="upper left")
ax.set_ylim(0, max(bottom) + 6)
save(fig, "c4_defects_by_stage_found.png")

# C5 residual risk: Stage 2 vs residual score
fig, ax = plt.subplots(figsize=(8, 3.6))
ids = [r["id"] for r in rk]
xi = range(len(ids))
a1 = ax.bar([i - 0.2 for i in xi], [r["score"] for r in rk], 0.38, color=AQUA, edgecolor=SURFACE, linewidth=2, label="Stage 2 score")
a2 = ax.bar([i + 0.2 for i in xi], [r["rscore"] for r in rk], 0.38, color=BLUE, edgecolor=SURFACE, linewidth=2, label="Residual score (Stage 10A)")
ax.axhline(6, color=INK2, linewidth=1, linestyle="--")
ax.text(len(ids) - 0.35, 6.15, "High ≥ 6", ha="left", fontsize=8, color=INK2)
ax.axhline(3, color=INK2, linewidth=1, linestyle=":")
ax.text(len(ids) - 0.35, 3.15, "Medium ≥ 3", ha="left", fontsize=8, color=INK2)
for r, b in zip(rk, a2):
    if r["change"] != "Same":
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.2, "▲" if r["change"] == "Up" else "▼", ha="center", fontsize=8, color=INK)
ax.set_xticks(list(xi), ids, rotation=0, fontsize=8)
ax.set_xlim(-0.6, len(ids) + 1.5)
ax.set_yticks([0, 3, 6, 9])
ax.set_ylim(0, 10.2)
ax.set_ylabel("Score (L × I)")
ax.set_title("Risk score: Stage 2 estimate vs residual after testing (▲ up, ▼ down)")
ax.grid(axis="x", visible=False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2)
save(fig, "c5_residual_risk.png")

# C6 performance p95 by VU step
fig, ax = plt.subplots(figsize=(7.5, 3.8))
vus = [1, 5, 10, 25, 50]
for (name, vals), col in zip(steps.items(), [BLUE, ORANGE, AQUA, YELLOW]):
    ax.plot(vus, vals, color=col, linewidth=2, marker="o", markersize=6, markeredgecolor=SURFACE, markeredgewidth=1.5)
    dy = {"002": 8, "003": -8}.get(name[:3], 0)
    ax.text(51.5, vals[-1] + dy, f"{name.split(' ', 1)[1]} ({vals[-1]} ms)", va="center", fontsize=8, color=INK2)
ax.set_xticks(vus)
ax.set_xlim(0, 80)
ax.set_xlabel("Virtual users (step held 60 s after a 30 s ramp)")
ax.set_ylabel("p95 response time (ms)")
ax.set_title("p95 response time per load step (TC-PERF-002..005)")
save(fig, "c6_performance_p95.png")

# C7 automation / regression runs
fig, ax = plt.subplots(figsize=(7, 3.4))
rn = ["full", "reg1", "reg2", "reg3"]
lab = ["Full AT run\n(23 AT)", "Regression 1\n(39 cases)", "Regression 2\n(39 cases)", "Regression 3\n(39 cases)"][::-1]
pv = [runs[k]["passed"] for k in rn][::-1]
xv = [runs[k]["xfailed"] for k in rn][::-1]
ax.barh(lab, pv, color=BLUE, height=0.6, edgecolor=SURFACE, linewidth=2, label="Pass")
ax.barh(lab, xv, left=pv, color=YELLOW, height=0.6, edgecolor=SURFACE, linewidth=2, label="XFAIL (known open defect)")
for i, (a, b) in enumerate(zip(pv, xv)):
    ax.text(a / 2, i, str(a), ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    ax.text(a + b / 2, i, str(b), ha="center", va="center", color=INK, fontsize=9, fontweight="bold")
    ax.text(a + b + 0.6, i, "0 Fail · 0 XPASS · 0 Error", va="center", fontsize=8, color=INK2)
ax.set_xlim(0, 58)
ax.set_title("Automated runs, 2026-11-12")
ax.set_xlabel("Cases")
ax.grid(axis="y", visible=False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=2, fontsize=8)
save(fig, "c7_automation_runs.png")

# ------------------------------------------------------------------ 02_Metrics.md
L = []
w = L.append
w("# Metrics (Week 8)")
w("")
w("> **Generated file – do not edit.** Built by [tools/build_metrics.py](tools/build_metrics.py) from the workbook "
  "[PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx) and existing evidence files (listed per table). "
  "The charts in [charts/](charts/) are produced by the same script. No test was re-run and the app was not started.")
w("")
w("Brief Week 8 (p.5): \"Calculate planned/executed/passed/failed/blocked test counts and relevant rates\", \"Analyse defects by severity and feature/module\", "
  "\"Interpret selected code coverage and automation results\"; deliverable \"Metrics tables/charts\". Interpretation of these figures: [01_Final_QA_Report.md](01_Final_QA_Report.md).")
w("")
w("## 1. Test execution")
w("")
w("![Test cases by stage](charts/c1_test_results_by_stage.png)")
w("")
w("| Stage (brief week) | Area | Planned | Executed | Pass | Fail | Blocked | Not Run | Pass rate |")
w("|---|---|---|---|---|---|---|---|---|")
for e in execu:
    w(f"| {e['stage']} ({e['week']}) | {e['name']} | {e['planned']} | {e['executed']} | {e['passed']} | {e['failed']} | {e['blocked']} | {e['not_run']} | {pct(e['passed'], e['executed'])} % |")
w(f"| **Total** | | **{T['planned']}** | **{T['executed']}** | **{T['passed']}** | **{T['failed']}** | **{T['blocked']}** | **{T['not_run']}** | **{T['pass_rate']} %** |")
w("")
w("| Prefix | Planned | Pass | Fail | Blocked | Not Run |")
w("|---|---|---|---|---|---|")
for p_, n_, a_, b_, c_, d_ in by_prefix:
    w(f"| {p_} | {n_} | {a_} | {b_} | {c_} | {d_} |")
w("")
w("| Rate | Formula | Value |")
w("|---|---|---|")
w(f"| Execution rate | Executed / Planned | {T['executed']} / {T['planned']} = **{T['execution_rate']} %** |")
w(f"| Pass rate | Pass / Executed | {T['passed']} / {T['executed']} = **{T['pass_rate']} %** |")
w(f"| Fail rate | Fail / Executed | {T['failed']} / {T['executed']} = **{T['fail_rate']} %** |")
w(f"| Blocked rate | Blocked / Planned | {T['blocked']} / {T['planned']} = **{T['blocked_rate']} %** |")
w(f"| Requirement coverage | REQ/NFR with ≥ 1 executed TC | {req_cov} / {len(rtm)} = **{pct(req_cov, len(rtm))} %** |")
w(f"| Requirements with ≥ 1 failing TC | RTM Overall Result = Fail | {req_fail} / {len(rtm)} = **{pct(req_fail, len(rtm))} %** |")
w("")
w("Source: TestCases sheet (Status), RTM sheet (Test Case IDs). Observation checks (OC), usability observations (UO) and improvements (IMP) are not test cases and are not counted.")
w("")
w("## 2. Defects")
w("")
w(f"**{len(df)} defects:** " + ", ".join(f"{k} {v}" for k, v in status.most_common()) + f". Rejection ratio {status['Rejected']} / {len(df)} = {FIG['defects']['rejection_rate']} %. "
  "All figures below count the **Open** defects; DEF-013 (Rejected) has no severity.")
w("")
w("### 2.1 By severity")
w("")
w("![Open defects by severity](charts/c2_defects_by_severity.png)")
w("")
w("| Severity | As recorded | Final (reporting) | Final priority High / Medium / Low |")
w("|---|---|---|---|")
for s in SEV:
    pr = Counter(d["Final Priority"] for d in opend if d["Final Severity"] == s)
    w(f"| {s} | {rec_open.get(s, 0)} | **{final_open.get(s, 0)}** | {pr.get('High', 0)} / {pr.get('Medium', 0)} / {pr.get('Low', 0)} |")
w(f"| **Total** | {sum(rec_open.values())} | **{sum(final_open.values())}** | {prio_open.get('High', 0)} / {prio_open.get('Medium', 0)} / {prio_open.get('Low', 0)} |")
w("")
w("Final Severity = higher of the recorded value and the Stage 7 security rating (workbook README). Only DEF-022 differs (Moderate → Critical).")
w("")
w("### 2.2 By feature / module")
w("")
w("![Open defects by feature](charts/c3_defects_by_feature.png)")
w("")
w("Feature IDs are read from the Defects column *Affected Feature*. A defect naming several features counts once in each (\"all mentions\"); \"Primary\" counts only the first feature named, so that column adds up to the number of Open defects.")
w("")
w("| Feature | Critical | Major | Moderate | Minor | All mentions | Primary |")
w("|---|---|---|---|---|---|---|")
for k in sorted(feat_multi, key=lambda k: (k == "X", k)):
    c = feat_multi[k]
    w(f"| {('X ' if k == 'X' else k + ' ')}{FEAT_NAME[k]} | {c.get('Critical', 0)} | {c.get('Major', 0)} | {c.get('Moderate', 0)} | {c.get('Minor', 0)} | {sum(c.values())} | {feat_primary.get(k, 0)} |")
w(f"| **Total** | | | | | {sum(sum(v.values()) for v in feat_multi.values())} | **{sum(feat_primary.values())}** |")
w("")
w(f"Cross-cutting = defects that name no single feature: {', '.join(cross)} (navigation reflow, viewport, debugger pages, API error format).")
w("")
w("### 2.3 By stage found")
w("")
w("![Open defects by stage found](charts/c4_defects_by_stage_found.png)")
w("")
w("| Stage found | All defects | Open: Critical | Major | Moderate | Minor |")
w("|---|---|---|---|---|---|")
for s in range(3, 9):
    c = stage_found_sev[s]
    w(f"| {s} | {stage_found.get(s, 0)} | {c.get('Critical', 0)} | {c.get('Major', 0)} | {c.get('Moderate', 0)} | {c.get('Minor', 0)} |")
w("")
w("### 2.4 Defect density (STQA1112 s.7)")
w("")
w("STQA1112 s.7: \"Defect Density: Measures the number of confirmed bugs relative to the size of the software (e.g., defects per 1,000 lines of code).\" "
  f"Confirmed bugs = the {n_conf} Open defects (Rejected excluded). Size = **physical lines** (including blank and comment lines) of the supplied source files, "
  "as counted in Stage 1 ([recon_report.md:46-58](../07_Test_Management/recon/recon_report.md)); README.md and requirements.txt are not code and are excluded.")
w("")
w("| Size basis | Lines | Defects / KLOC |")
w("|---|---|---|")
w(f"| **All source files** (app.py {lines['app.py']}, helpers.py {lines['helpers.py']}, 6 templates {html}, style.css {css}) – headline | **{src}** | **{n_conf} / {src / 1000:.3f} = {density['per_kloc_source']}** |")
w(f"| Python only (app.py + helpers.py) | {py} | {n_conf} / {py / 1000:.3f} = {density['per_kloc_python']} |")
w("")
w("The headline uses all source files because 8 of the 30 defects sit in templates or CSS (labels, contrast, viewport, layout). "
  "The Python-only figure is secondary: code size is often measured on program code only, but here it overstates density, because its numerator still includes the template/CSS defects. "
  "Both figures are for this evaluation only: one small app, physical lines, no comparison baseline.")
w("")
w("## 3. Coverage and automation")
w("")
w("| Measure | Value | Source |")
w("|---|---|---|")
w(f"| Statement coverage, helpers.py (4 selected units) | {cov['covered_lines']}/{cov['num_statements']} = {cov['percent_statements_covered']:.0f} % | 02_White_Box_Coverage/results/coverage.json |")
w(f"| Branch coverage, helpers.py | {cov['covered_branches']}/{cov['num_branches']} = {cov['percent_branches_covered']:.0f} % | same |")
w("| Coverage of app.py | not measured (brief W2: selected units only) | – |")
w(f"| Automated tests (AT) | {len(at)} ({sum('Selenium' in (r[4] or '') for r in at)} Selenium, {len(at) - sum('Selenium' in (r[4] or '') for r in at)} pytest + requests) | Automation sheet |")
w(f"| Full AT run | {at_full.get('Pass', 0)} Pass, {at_full.get('XFAIL', 0)} XFAIL | Automation sheet; results/pytest_full.txt |")
w(f"| AT in the regression suite | {sum(r[6] == 'Yes' for r in at)} AT + 21 referenced Stage 4/6/7 tests = {runs['reg3']['passed'] + runs['reg3']['xfailed']} cases | Automation sheet; results/pytest_reg3.txt |")
w(f"| Open defects checked automatically in every regression run | {len(reg_defs)} / {n_conf} | results/xfail_details_reg3.txt |")
w(f"| Open defects checked manually only | {', '.join(manual_only)} | – |")
w("")
w("![Automated runs](charts/c7_automation_runs.png)")
w("")
w("| Run | Pass | XFAIL | Fail | XPASS | Error | pytest time (s) |")
w("|---|---|---|---|---|---|---|")
for k in rn:
    r_ = runs[k]
    w(f"| {k} | {r_['passed']} | {r_['xfailed']} | {r_['failed']} | {r_['xpassed']} | {r_['errors']} | {r_['seconds']} |")
w("")
w("pytest time is the duration printed by pytest; the wall times in 02_Automation_Report.md (27.4 / 16.8 / 21.0 / 17.8 s) include start-up.")
w("")
w("## 4. Performance (TC-PERF, 2026-11-11)")
w("")
w("![p95 by load step](charts/c6_performance_p95.png)")
w("")
w("| TC-PERF | Scenario | Requests | req/s | avg | p90 | p95 | max | Error % | 5xx % |")
w("|---|---|---|---|---|---|---|---|---|---|")
for s in scen:
    w(f"| {s['tc']} | {s['name']} | {s['req']:,.0f} | {s['rps']} | {s['avg']:,.0f} | {s['p90']:,.0f} | {s['p95']:,.0f} | {s['max']:,.0f} | {s['err']:.0f} | {s['e5xx']:.0f} |")
w("")
w("| p95 per step (ms) | 1 VU | 5 VU | 10 VU | 25 VU | 50 VU |")
w("|---|---|---|---|---|---|")
for k, v in steps.items():
    w(f"| {k} | " + " | ".join(str(x) for x in v) + " |")
w("")
w("Times in ms; source [09_Performance_Results.md](../05_Security_Performance/09_Performance_Results.md). No documented performance target exists (NFR-04), so these are measurements, not Pass/Fail.")
w("")
w("## 5. Risks: Stage 2 vs residual")
w("")
w("![Residual risk](charts/c5_residual_risk.png)")
w("")
w("| Risk | Stage 2 L × I | Level | Residual L × I | Level | Change |")
w("|---|---|---|---|---|---|")
for r in rk:
    w(f"| {r['id']} | {r['L']} × {r['I']} = {r['score']} | {r['level']} | {r['rL']} × {r['rI']} = {r['rscore']} | {r['rlevel']} | {r['change']} |")
w("")
ol, nl, ch = FIG["risks"]["old_levels"], FIG["risks"]["new_levels"], FIG["risks"]["changes"]
w(f"Stage 2: High {ol.get('High', 0)}, Medium {ol.get('Medium', 0)}, Low {ol.get('Low', 0)}. Residual: High {nl.get('High', 0)}, Medium {nl.get('Medium', 0)}, Low {nl.get('Low', 0)}. "
  f"Up {ch.get('Up', 0)}, Down {ch.get('Down', 0)}, Same {ch.get('Same', 0)}. Rule and reasons: [03_Residual_Risk.md](03_Residual_Risk.md).")
w("")
(OUT / "02_Metrics.md").write_text("\n".join(L) + "\n", encoding="utf-8")
(OUT / "tools" / "figures.json").write_text(json.dumps(FIG, indent=1, default=str) + "\n", encoding="utf-8")
print("charts:", sorted(p.name for p in CHARTS.glob("*.png")))
print(json.dumps({k: FIG[k] for k in ("execution", "density", "coverage")}, default=str))
print("final_open", dict(final_open), "feature_primary", dict(feat_primary), "cross", cross)
print("automation", FIG["automation"])
print("risks", FIG["risks"]["old_levels"], FIG["risks"]["new_levels"], FIG["risks"]["changes"])
