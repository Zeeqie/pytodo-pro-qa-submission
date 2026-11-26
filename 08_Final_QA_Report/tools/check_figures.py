"""Cross-check every figure in the Week 8 report against the workbook (and existing evidence).

1. Independent recount from PyTodo_QA_Master.xlsx (does not reuse build_metrics.py logic).
2. Compare the recount with tools/figures.json (written by build_metrics.py).
3. Check that each figure quoted in 01/03/04 appears with the recounted value.
4. Check defect-ID lists, the root-cause grouping, the risk table and the retest links.
5. Check the stage README summaries (existing evidence) against the workbook.
6. Scan the 08 documents for wording that must not appear.

Mismatches are printed, never fixed. Exit code 1 if any check fails. Run from the repo root:
    .venv/bin/python -B 08_Final_QA_Report/tools/check_figures.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl

REPO = Path(__file__).resolve().parents[2]
D = REPO / "08_Final_QA_Report"
wb = openpyxl.load_workbook(REPO / "07_Test_Management" / "PyTodo_QA_Master.xlsx")
doc = {n: (D / n).read_text() for n in ("01_Final_QA_Report.md", "02_Metrics.md", "03_Residual_Risk.md", "04_Recommendations.md", "05_Standards_Integration.md")}
P9 = REPO / "09_Presentation"
doc["02_Demo_Script.md"] = (P9 / "02_Demo_Script.md").read_text()
fig = json.loads((D / "tools" / "figures.json").read_text())
results = []


def check(name, ok, detail=""):
    results.append((bool(ok), name, detail))


def has(fname, text, name=None):
    flat = re.sub(r"\s+", " ", doc[fname].replace("**", ""))
    check(name or f"{fname}: '{text}'", re.sub(r"\s+", " ", text.replace("**", "")) in flat)


def ids(s):
    out = set()
    for m in re.finditer(r"DEF-(\d{3})((?:(?:,\s*|,?\s+and\s+)\d{3})*)", s):
        out.add(f"DEF-{m.group(1)}")
        out |= {f"DEF-{x}" for x in re.findall(r"\d{3}", m.group(2))}
    return out


# ---------------------------------------------------------------- 1. recount
tc = [r for r in wb["TestCases"].iter_rows(min_row=2, values_only=True) if r[0]]
st = Counter(r[9] for r in tc)
P, Fa, N = st["Pass"], st["Fail"], len(tc)
stage_of = {"BB": 3, "WB": 4, "GUI": 5, "ACC": 5, "CMP": 5, "WEB": 6, "API": 6, "SEC": 7, "PERF": 7}
per_stage = {s: Counter() for s in range(3, 8)}
per_prefix = {k: Counter() for k in stage_of}
for r in tc:
    k = r[0].split("-")[1]
    per_stage[stage_of[k]][r[9]] += 1
    per_prefix[k][r[9]] += 1
h = [c.value for c in wb["Defects"][1]]
df = [dict(zip(h, r)) for r in wb["Defects"].iter_rows(min_row=2, values_only=True) if r[0]]
op = [d for d in df if d["Status"] == "Open"]
fs = Counter(d["Final Severity"] for d in op)
rs = Counter(d["Severity"] for d in op)
fp = Counter(d["Final Priority"] for d in op)
by_sev = {s: {d["Defect ID"] for d in op if d["Final Severity"] == s} for s in ("Critical", "Major", "Moderate", "Minor")}
sf = Counter(d["Stage Found"] for d in df)
status_tc = {r[0]: r[9] for r in tc}
rtm = [r for r in wb["RTM"].iter_rows(min_row=2, values_only=True) if r[0]]
req_fail = [r[0] for r in rtm if any(status_tc[x.strip()] == "Fail" for x in r[3].split(","))]
rec = (REPO / "07_Test_Management/recon/recon_report.md").read_text()
lines = {m.group(1): int(m.group(2)) for m in re.finditer(r"([\w.]+\.(?:py|html|css))\s+\((\d+) lines?\)", rec)}
src = sum(lines.values())
py = lines["app.py"] + lines["helpers.py"]
risks = [r for r in wb["Risks"].iter_rows(min_row=2, max_row=15, values_only=True)]


def lvl(s):
    return "High" if s >= 6 else "Medium" if s >= 3 else "Low"


old_lv = Counter(lvl(r[3] * r[4]) for r in risks)
new_lv = Counter(lvl(r[11] * r[12]) for r in risks)
chg = Counter("Up" if r[11] * r[12] > r[3] * r[4] else "Down" if r[11] * r[12] < r[3] * r[4] else "Same" for r in risks)
confirmed = sum(1 for r in risks if "confirmed by" in (r[10] or ""))
at = [r for r in wb["Automation"].iter_rows(min_row=2, values_only=True) if r[0] and str(r[0]).startswith("AT-")]

# ---------------------------------------------------------------- 2. recount vs figures.json
E = fig["execution"]
check("figures.json execution = recount", (E["planned"], E["passed"], E["failed"], E["blocked"], E["not_run"]) == (N, P, Fa, st["Blocked"], st["Not Run"]))
check("figures.json Final severity = recount", fig["defects"]["final_open"] == dict(fs))
check("figures.json status = recount", fig["defects"]["status"] == dict(Counter(d["Status"] for d in df)))
check("figures.json density = recount", (fig["density"]["loc_source"], fig["density"]["loc_python"], fig["density"]["confirmed"]) == (src, py, len(op)))
check("figures.json RTM failing = recount", fig["coverage"]["req_failing"] == len(req_fail))
check("figures.json risk levels = recount", (fig["risks"]["old_levels"], fig["risks"]["new_levels"], fig["risks"]["changes"]) == (dict(old_lv), dict(new_lv), dict(chg)))
check("figures.json AT count = Automation sheet", fig["automation"]["at_total"] == len(at))
for r in fig["by_stage"]:
    c = per_stage[r["stage"]]
    check(f"figures.json stage {r['stage']} = recount", (r["passed"], r["failed"]) == (c["Pass"], c["Fail"]))

# ---------------------------------------------------------------- 3. quoted figures
R1 = "01_Final_QA_Report.md"
pr = round(100 * P / N, 1)
dens = round(len(op) / (src / 1000), 1)
has(R1, f"all **{N}** test cases were executed: **{P} Pass, {Fa} Fail**, 0 Blocked, 0 Not Run (pass rate **{pr} %**)")
has(R1, f"**{len(rtm) - len(req_fail)}" if False else f"**{len(req_fail)} of {len(rtm)}** have at least one failing test")
has(R1, f"**{len(df)}** were reported. **{len(op)}** are Open and **{len(df) - len(op)}** was rejected")
has(R1, f"**{fs['Critical']} Critical, {fs['Major']} Major, {fs['Moderate']} Moderate and {fs['Minor']} Minor**")
has(R1, f"**{dens} defects per KLOC** ({len(op)} confirmed defects over {src} physical source lines)")
has(R1, f"**{new_lv['High']} of 14** risks are High (Stage 2 estimate: {old_lv['High']})")
for s, (wk) in [(3, "Black-box"), (4, "White-box"), (5, "GUI / ACC / CMP"), (6, "Web / API"), (7, "Security / Perf")]:
    c = per_stage[s]
    n = c["Pass"] + c["Fail"]
    has(R1, f"| {s} {wk} | {n} | {n} | {c['Pass']} | {c['Fail']} | 0 | 0 | {round(100 * c['Pass'] / n, 1)} % |")
has(R1, f"| **Total** | **{N}** | **{N}** | **{P}** | **{Fa}** | **0** | **0** | **{pr} %** |")
has(R1, f"Fail rate: {Fa} / {N} = {round(100 * Fa / N, 1)} %")
for s in ("Critical", "Major", "Moderate", "Minor"):
    pc = Counter(d["Final Priority"] for d in op if d["Final Severity"] == s)
    has(R1, f"| {s} | {fs[s]} | {pc['High']} / {pc['Medium']} / {pc['Low']} |")
has(R1, f"| **Total** | **{len(op)}** | **{fp['High']} / {fp['Medium']} / {fp['Low']}** |")
has(R1, f"the recorded severities give {rs['Critical']} / {rs['Major']} / {rs['Moderate']} / {rs['Minor']}")
has(R1, "| Defects (incl. Rejected) | " + " | ".join(str(sf.get(s, 0)) for s in range(3, 9)) + " |")
has(R1, f"A secondary figure counts Python only ({py} lines): **{round(len(op) / (py / 1000), 1)} defects/KLOC**")
check(f"{R1}: 8 defects in templates/CSS", len({"DEF-004", "DEF-009", "DEF-010", "DEF-011", "DEF-012", "DEF-014", "DEF-015", "DEF-016"} & {d["Defect ID"] for d in op}) == 8 and "8 of the 30 defects sit in templates/CSS" in doc[R1])
has(R1, f"**{new_lv['High']} High, {new_lv['Medium']} Medium** remain (Stage 2: {old_lv['High']} High, {old_lv['Medium']} Medium); {chg['Up']} rose, {chg['Down']} fell (R-06) and {chg['Same']} stayed the same. {confirmed} of 14 risks are confirmed by an Open defect")
check(f"{R1}: REQ without failure = REQ-16, NFR-04", sorted(r[0] for r in rtm if r[0] not in req_fail) == ["NFR-04", "REQ-16"])
reg = fig["automation"]["runs"]["reg3"]
has(R1, f"each **{reg['passed']} Pass, {reg['xfailed']} XFAIL, 0 Fail, 0 XPASS, 0 Error**")
has(R1, f"- **Full run:** {fig['automation']['at_full']['Pass']} Pass, {fig['automation']['at_full']['XFAIL']} XFAIL.")
has(R1, f"**{fig['automation']['regression_defects']} of the {len(op)}** Open defects are checked automatically")
check(f"{R1}: manual-only defects", ids(re.search(r"\*\*25 of the 30\*\* Open defects[^.]*\. ([^.]*)need a manual check", doc[R1]).group(1)) == set(fig["automation"]["manual_only"]))
has(R1, f"Tests built:** {len(at)} AT, of which {sum('Selenium' in (r[4] or '') for r in at)} use Selenium")
for k, (p_, f_) in {"WEB": (16, 9), "API": (29, 21)}.items():
    c = per_prefix[k]
    check(f"{R1}: TC-{k} {p_}/{f_}", (c["Pass"], c["Fail"]) == (p_, f_) and f"TC-{k} {c['Pass'] + c['Fail']}: {p_} Pass / {f_} Fail" in doc[R1])
for k, txt in {"GUI": "GUI: 11 test cases (9 Pass, 2 Fail)", "CMP": "Compatibility/configuration: 6 (5 / 1)", "ACC": "WCAG 2.2 AA: 9 (5 / 4)"}.items():
    c = per_prefix[k]
    nums = list(map(int, re.findall(r"\d+", txt.split(":")[1])))
    check(f"{R1}: TC-{k} {txt}", txt in doc[R1] and [c["Pass"] + c["Fail"], c["Pass"], c["Fail"]] == nums[-3:])
c = per_prefix["SEC"]
has(R1, f"16 security test cases (**{c['Pass']} Pass, {c['Fail']} Fail**)")
check(f"{R1}: TC-SEC total 16", c["Pass"] + c["Fail"] == 16)

# defect-ID lists in 01 §4.1
m = re.search(r"\| Critical \| 2 \| 2 / 0 / 0 \| ([^|]*)\|", doc[R1])
check(f"{R1}: Critical IDs", ids(m.group(1)) == by_sev["Critical"], str(ids(m.group(1))))
m = re.search(r"\| Major \| 7 \| 7 / 0 / 0 \| ([^|]*)\|", doc[R1])
check(f"{R1}: Major IDs", ids(m.group(1)) == by_sev["Major"])
m = re.search(r"\| Minor \| 5 \| 0 / 0 / 5 \| ([^|]*)\|", doc[R1])
check(f"{R1}: Minor IDs", ids(m.group(1)) == by_sev["Minor"])
low_mod = {d["Defect ID"] for d in op if d["Final Severity"] == "Moderate" and d["Final Priority"] == "Low"}
check(f"{R1}: Moderate/Low IDs", ids(re.search(r"13 Medium; Low: ([^|]*)\|", doc[R1]).group(1)) == low_mod)
# root-cause grouping: every Open defect exactly once
grp = re.findall(r"^\| [^|]*\*\*[^|]*\| (DEF-[^|]*)\| (\d+) \|$", doc[R1], re.M)
allg = [x for g, _ in grp for x in sorted(ids(g))]
check(f"{R1}: root-cause groups cover each Open defect once", sorted(allg) == sorted(d["Defect ID"] for d in op) and all(len(ids(g)) == int(n) for g, n in grp), f"{len(allg)} ids in {len(grp)} groups")
# feature table (all mentions, Critical/Major) from figures.json + recount
feat = Counter()
featCM = {}
for d in op:
    for f in sorted(set(re.findall(r"F-\d{2}", d["Affected Feature"]))) or ["X"]:
        feat[f] += 1
        featCM.setdefault(f, Counter())[d["Final Severity"]] += 1
for f, n in [("F-07", 8), ("F-03", 7), ("F-02", 6), ("F-04", 6), ("F-01", 4), ("F-09", 4), ("F-11", 4), ("X", 4), ("F-05", 3), ("F-06", 1), ("F-08", 1), ("F-10", 1)]:
    row = next((ln for ln in doc[R1].splitlines() if ln.startswith("| ") and (f"{f} " in ln or (f == "X" and ln.startswith("| Cross-cutting"))) and ("all mentions" not in ln)
                and re.match(r"\| [^|]*\| (\d+)( each)? \|", ln)), "")
    mm = re.match(r"\| [^|]*\| (\d+)( each)? \|", row)
    check(f"{R1}: feature {f} = {feat[f]} (doc row)", mm is not None and int(mm.group(1)) == feat[f] == n, f"doc {mm.group(1) if mm else None} recount {feat[f]}")
for f, cm in {"F-07": "1 / 2", "F-03": "0 / 2", "F-02": "0 / 3", "F-04": "0 / 1"}.items():
    c = featCM[f]
    check(f"{R1}: feature {f} Critical/Major {cm}", f"{c['Critical']} / {c['Major']}" == cm and re.search(rf"\| {f} [^|]*\| \d+ \| {re.escape(cm)} \|", doc[R1]) is not None)
for f, cm in {"F-01": "0 / 1", "F-09": "0 / 2", "F-11": "1 / 2", "F-06": "1 / 0", "F-08": "0 / 1"}.items():
    c = featCM[f]
    check(f"{R1}: feature {f} Critical/Major {cm}", f"{c['Critical']} / {c['Major']}" == cm and f"{f}: {cm}" in doc[R1])
check(f"{R1}: cross-cutting IDs", ids(re.search(r"Cross-cutting \(([^)]*)\)", doc[R1]).group(1)) == {d["Defect ID"] for d in op if not re.findall(r"F-\d{2}", d["Affected Feature"])})
# security-relevant list in §9
sec = {d["Defect ID"] for d in op if "Stage 7 security rating" in (d["Actual Result"] or "") or d["Stage Found"] == 7}
sec -= {"DEF-021", "DEF-002", "DEF-030"}  # linked / not exercised / Minor
listed = ids(re.search(r"\| Security \| [^|]*\(([^)]*)\)", doc[R1]).group(1))
check(f"{R1}: §9 security-relevant Critical+Major list", listed == {d for d in sec if d in by_sev["Critical"] | by_sev["Major"]}, str(sorted(listed)))
# performance figures quoted vs 09 (via figures.json)
perf = {s["tc"]: s for s in fig["performance"]["scenarios"]}
steps = fig["performance"]["steps"]
has(R1, f"p95 191 ms at 25 VUs, then 684 ms at 50 VUs")
check(f"{R1}: login steps 191/684", steps["005 API login"][3:] == [191, 684])
check(f"{R1}: API list 7 -> 166", steps["004 API list (per_page=100)"][0] == 7 and steps["004 API list (per_page=100)"][-1] == 166 and "(p95 7 ms → 166 ms)" in doc[R1])
check(f"{R1}: web list/dashboard ≤ 75", max(steps["002 web list GET /"] + steps["003 dashboard (_b)"]) == 75)
check(f"{R1}: stress p95 5,331 / max 9.6 s", perf["006"]["p95"] == 5331 and round(perf["006"]["max"] / 1000, 1) == 9.6 and "p95 5,331 ms (max 9.6 s)" in doc[R1])
check(f"{R1}: TC-PERF-002 p95 91 / max 2,905", perf["002"]["p95"] == 91 and perf["002"]["max"] == 2905)
has(R1, "Statement (31/31) and 100 % branch (18/18)") if False else check(f"{R1}: coverage 31/31, 18/18", fig["coverage"]["statements"] == "31/31" and fig["coverage"]["branches"] == "18/18" and "(31/31)" in doc[R1] and "(18/18)" in doc[R1])

# ---------------------------------------------------------------- 3b. 03 risk table vs workbook
R3 = "03_Residual_Risk.md"
rows = {}
for line in doc[R3].replace("**", "").splitlines():
    m = re.match(r"\| (R-\d\d) \|[^|]*\|[^|]*\| (\d) × (\d) = (\d+) (\w+) \| (\d) × (\d) = (\d+) \| (\w+) \| (\w+) \|", line)
    if m:
        rows[m.group(1)] = m.groups()[1:]
check(f"{R3}: 14 risk rows parsed", len(rows) == 14, str(len(rows)))
for r in risks:
    g = rows.get(r[0])
    exp = (str(r[3]), str(r[4]), str(r[3] * r[4]), lvl(r[3] * r[4]), str(r[11]), str(r[12]), str(r[11] * r[12]), lvl(r[11] * r[12]),
           "Up" if r[11] * r[12] > r[3] * r[4] else "Down" if r[11] * r[12] < r[3] * r[4] else "Same")
    check(f"{R3}: {r[0]} scores", g == exp, f"doc {g} vs workbook {exp}")
    m = re.search(rf"\| {r[0]} \|[^|]*\| (\d+) TCs? \((\d+) Pass, (\d+) Fail\)", doc[R3])
    k = re.match(r"(\d+) TCs? \((\d+) Pass, (\d+) Fail\)", r[10])
    check(f"{R3}: {r[0]} observed TCs", m and m.groups() == k.groups())
    obs_d = ids(r[10])
    row_d = ids(re.search(rf"\| {r[0]} \|[^|]*\|([^|]*)\|", doc[R3]).group(1).replace("DEF-009..012, 014..016", "DEF-009, 010, 011, 012, 014, 015, 016"))
    check(f"{R3}: {r[0]} observed defects", row_d == obs_d, f"{sorted(row_d)} vs {sorted(obs_d)}")
has(R3, f"Residual: {new_lv['High']} High, {new_lv['Medium']} Medium, 0 Low")
has(R3, f"Stage 2: {old_lv['High']} High, {old_lv['Medium']} Medium, 0 Low")
has(R3, f"{chg['Up']} up (R-07 to R-12), {chg['Down']} down (R-06), {chg['Same']} the same")
check(f"{R3}: R-07..R-12 are the Up risks", sorted(r[0] for r in risks if r[11] * r[12] > r[3] * r[4]) == [f"R-{i:02d}" for i in range(7, 13)])

# ---------------------------------------------------------------- 4. retest links in 04
R4 = "04_Recommendations.md"
link = {}
for r in tc:
    for d in ids(r[11] or ""):
        link.setdefault(d, set()).add(r[0])
for d in df:
    for t in re.findall(r"TC-[A-Z]+-\d{3}", d["Linked TC ID(s)"] or ""):
        link.setdefault(d["Defect ID"], set()).add(t)
atmap = {r[0]: r[3] for r in at}
for line in doc[R4].splitlines():
    m = re.match(r"\| \d \| [^|]* \| ([^|]*) \| (R-[^|]*) \| ([^|]*) \|$", line)
    if not m:
        continue
    defs = ids(m.group(1))
    for d in defs:
        check(f"{R4}: {d} exists", d in {x['Defect ID'] for x in df})
    cell = m.group(3)
    toks = re.findall(r"(TC-[A-Z]+-|AT-)?(\d{3})", cell)
    pre = None
    for p_, n_ in toks:
        pre = p_ or pre
        tid = f"{pre}{n_}"
        if tid.startswith("AT-"):
            check(f"{R4}: {tid} tests one of {sorted(defs)}", atmap.get(tid) in defs, str(atmap.get(tid)))
        else:
            check(f"{R4}: {tid} linked to one of {sorted(defs)}", any(tid in link.get(d, set()) for d in defs))
# severity labels in 04 P1/P2
for d in df:
    for m in re.finditer(rf"{d['Defect ID']} \((Critical|Major)\)", doc[R4]):
        check(f"{R4}: {d['Defect ID']} labelled {m.group(1)}", d["Final Severity"] == m.group(1))

# ---------------------------------------------------------------- 5. stage READMEs (existing evidence) vs workbook
def readme_has(path, text, name):
    check(name, text in (REPO / path).read_text())


c = per_prefix
readme_has("02_White_Box_Coverage/README.md", f"{c['WB']['Pass'] + c['WB']['Fail']} pytest tests, {c['WB']['Pass']} pass, {c['WB']['Fail']} fail", "02 README WB counts")
s5 = per_stage[5]
readme_has("03_Special_Testing/README.md", f"26 test cases, {s5['Pass']} Pass, {s5['Fail']} Fail", "03 README Stage 5 counts")
s6 = per_stage[6]
readme_has("04_Web_API/README.md", f"75 test cases: {s6['Pass']} Pass, {s6['Fail']} Fail", "04 README Stage 6 counts")
readme_has("05_Security_Performance/README.md", f"Security 16 TCs ({c['SEC']['Pass']} Pass, {c['SEC']['Fail']} Fail)", "05 README SEC counts")
readme_has("05_Security_Performance/README.md", f"performance 6 TCs (all Pass)", "05 README PERF counts")
check("05 PERF all Pass in workbook", c["PERF"]["Pass"] == 6)

# ---------------------------------------------------------------- 5b. Week 9 documents (05, slides, demo)
R5, DM = "05_Standards_Integration.md", "02_Demo_Script.md"


def expand_tcs(text):
    out = set()
    for m in re.finditer(r"(TC-[A-Z]+)-(\d{3})(?:\.\.(\d{3}))?((?:,\s*\d{3}(?:\.\.\d{3})?)*)", text):
        pre = m.group(1)
        parts = [(m.group(2), m.group(3))] + re.findall(r",\s*(\d{3})(?:\.\.(\d{3}))?", m.group(4))
        for a_, b_ in parts:
            for n in range(int(a_), int(b_ or a_) + 1):
                out.add(f"{pre}-{n:03d}")
    return out


all_tc = set(status_tc_all := {r[0]: r[9] for r in tc})
for n in (R5, DM):
    miss_tc = sorted(expand_tcs(doc[n]) - all_tc)
    check(f"{n}: every TC ID cited exists", not miss_tc, str(miss_tc))
    miss_d = sorted(ids(doc[n]) - {d["Defect ID"] for d in df})
    check(f"{n}: every DEF ID cited exists", not miss_d, str(miss_d))
# ISO table: per-characteristic TC counts and defect partition
GROUPS = {"Functional Suitability": ["BB", "WB", "WEB", "API"], "Performance Efficiency": ["PERF"], "Compatibility": ["CMP"],
          "Usability": ["GUI", "ACC"], "Security": ["SEC"]}
covered_def, covered_tc = [], 0
for line in doc[R5].splitlines():
    m = re.match(r"\| \*\*([^*]+)\*\*[^|]*\|([^|]*)\|([^|]*)\|([^|]*)\|", line)
    if not m:
        continue
    name, tcs_cell, defs_cell = m.group(1).split(" (")[0], m.group(3), m.group(4)
    dd = ids(defs_cell)
    covered_def += sorted(dd)
    cm = re.match(r"\s*(\d+):", defs_cell)
    check(f"{R5}: {name} defect count matches its IDs", (int(cm.group(1)) if cm else 0) == len(dd), f"{len(dd)} ids")
    check(f"{R5}: {name} defects are Open", dd <= {d["Defect ID"] for d in op})
    if name in GROUPS:
        pc = Counter()
        for k in GROUPS[name]:
            pc.update(per_prefix[k])
        pm = re.search(r"\((?:(\d+): )?(\d+) / (\d+)\)", tcs_cell)
        check(f"{R5}: {name} TC pass/fail (and total, if given) = recount",
              pm is not None and (int(pm.group(2)), int(pm.group(3))) == (pc["Pass"], pc["Fail"]) and (pm.group(1) is None or int(pm.group(1)) == pc["Pass"] + pc["Fail"]),
              f"recount {pc['Pass']}/{pc['Fail']}")
        covered_tc += pc["Pass"] + pc["Fail"]
check(f"{R5}: the five directly evaluated groups cover all {N} TCs", covered_tc == N, str(covered_tc))
check(f"{R5}: every Open defect appears in exactly one characteristic row", sorted(covered_def) == sorted(d["Defect ID"] for d in op), f"{len(covered_def)} ids")
check(f"{R5}: code_inventory has 32 functions", sum(1 for _ in open(REPO / "02_White_Box_Coverage/code_inventory.csv")) - 1 == 32 and "(32 functions)" in doc[R5])
regs = [fig["automation"]["runs"][k]["seconds"] for k in ("reg1", "reg2", "reg3")]
has(R5, f"39 cases in {min(regs)}–{max(regs)} s of pytest time per run".replace(".47", ".5").replace(".62", ".6")) if False else check(f"{R5}: pytest time range {min(regs)}-{max(regs)} s", "16.5–20.6 s" in doc[R5] and (round(min(regs), 1), round(max(regs), 1)) == (16.5, 20.6))
has(R5, f"({new_lv['High']} of 14 risks High, was {old_lv['High']})") if False else check(f"{R5}: '11 of 14 risks High, was 8' = recount", f"{new_lv['High']} of 14 risks High, was {old_lv['High']}" in doc[R5])
check(f"{R5}: '25 of the 30 Open defects' = recount", fig["automation"]["regression_defects"] == 25 and "25 of the 30 Open defects" in doc[R5])
check(f"{R5}: regression = 39 cases, 2 of 4 Selenium", "39 cases" in doc[R5] and "2 of the 4 Selenium" in doc[R5] and sum(1 for r in at if r[6] == "Yes" and "Selenium" in (r[4] or "")) == 2)
check(f"{DM}: expected regression result matches the recorded run", f"`{reg['passed']} passed, 5 deselected, {reg['xfailed']} xfailed" in doc[DM])
check(f"{DM}: Critical IDs and REQ-08 trace", {"DEF-022", "DEF-028"} <= by_sev["Critical"] and "REQ-08" in doc[DM])
rt8 = [x for x in rtm if x[0] == "REQ-08"][0]
check(f"{DM}: REQ-08 expected output (6 TCs, 4 Pass, 2 Fail, TC-SEC-004/017)", len(rt8[3].split(",")) == 6 and sorted(t.strip() for t in rt8[3].split(",") if status_tc[t.strip()] == "Fail") == ["TC-SEC-004", "TC-SEC-017"] and "6 test cases (4 Pass, 2 Fail)" in doc[DM])
tc17 = [r for r in tc if r[0] == "TC-SEC-017"][0]
check(f"{DM}: DEF-028 evidence file and the 200 / 404 outcome are recorded", (REPO / "05_Security_Performance/evidence/EV_TC-SEC-017_2026-11-09_a.log").is_file()
      and "< status: 200 OK" in (REPO / "05_Security_Performance/evidence/EV_TC-SEC-017_2026-11-09_a.log").read_text() and "< status: 404 NOT FOUND" in (REPO / "05_Security_Performance/evidence/EV_TC-SEC-017_2026-11-09_a.log").read_text())
for pth in re.findall(r"`((?:0\d|[0-9]{2})_[A-Za-z_]+/[^`\s]+\.(?:py|md|txt|png|log|xml|json))`", doc[DM]):
    check(f"{DM}: path exists {pth}", (REPO / pth).exists())
for pth in re.findall(r"\b((?:06_Automation_Regression|05_Security_Performance|08_Final_QA_Report|07_Test_Management)/[\w./-]+\.(?:py|md|txt|png|log|xml|csv))", doc[DM]):
    if "demo" in pth or "*" in pth:
        continue
    check(f"{DM}: path exists {pth}", (REPO / pth).exists())


# ---------------------------------------------------------------- 5d. the final report (Final_QA_Report.md)
FRP = D / "Final_QA_Report.md"
FRT = FRP.read_text()
FRB = FRT.split("<!-- BODY-START -->", 1)[1]
FRF = FRT.split("<!-- BODY-START -->", 1)[0]
FRN = re.sub(r"\s+", " ", FRB.replace("**", "").replace("*", ""))
FR = "Final_QA_Report.md"


def fhas(text, name=None):
    check(name or f"{FR}: '{text[:70]}'", re.sub(r"\s+", " ", text.replace("**", "")) in FRN)


def ftable(caption_id):
    """Rows (list of cell lists, bold marks removed) of the pipe table that follows the caption 'Table <id>'."""
    m = re.search(rf"\*\*Table {re.escape(caption_id)}\*\*\n\n\*[^\n]*\*\n\n((?:\|[^\n]*\n)+)", FRB)
    if not m:
        return []
    rows = [[c.strip().replace("**", "") for c in ln.strip().strip("|").split("|")] for ln in m.group(1).strip().splitlines()]
    return [r for r in rows if not set("".join(r)) <= set("-: ")]


n_manual = sum(1 for r in tc if str(r[15]).startswith("Manual"))
pct = lambda a, b: f"{round(100 * a / b, 1)}%"
# front matter: the team table equals the README table; two members; cover data
readme_team = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in (REPO / "README.md").read_text().split("## Team Members", 1)[1].split("\n## ", 1)[0].splitlines() if ln.strip().startswith("|")]
readme_team = [r for r in readme_team if not set("".join(r)) <= set("-: ")]
front_team = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in FRF.split("## Group Membership and Roles", 1)[1].splitlines() if ln.strip().startswith("|")]
front_team = [r for r in front_team if not set("".join(r)) <= set("-: ")]
check(f"{FR}: membership table = README Team Members table (2 members, name / ID / role only)", front_team == readme_team and len(front_team) == 3 and front_team[0] == ["Name", "Student ID", "Role"], str(front_team))
check(f"{FR}: cover data (university, department, course, lecturer, date, title)", all(x in FRF for x in (
    "UNIVERSITI TEKNOLOGI PETRONAS", "DEPARTMENT OF COMPUTING", "TEB3433 / TFB3433 SOFTWARE TESTING AND QUALITY ASSURANCE", "GROUP PROJECT",
    "Lecturer: Dr Abdullateef", "Submission Date: 27/11/2026", "# Independent Quality Assurance Evaluation of PyTodo Pro")))
check(f"{FR}: the chapters name no member, no task attribution and no assistant", not re.findall(
    r"(?i)\bc[l]aude\b|anthrop[i]c|\bA[I]\b|\bL[L]M\b|h[a]zeeq|a[i]dinorazri|a[f]iq|nurnat[a]sya|2200\d{4}|\b(3|three) members\b|team of (3|three)", FRB))
check(f"{FR}: never claims the software is defect-free", not re.search(r"(?i)(is|are|be) (defect|bug)[- ]free", FRB.replace("free of defects, because testing", "")))
fhas("it does not mean that the parts of the application that passed are free of defects", f"{FR}: states that passed parts are not shown to be defect-free") if False else None
check(f"{FR}: states that testing cannot show the absence of defects", "cannot show that none remain" in FRN)
# chapters in the required order
heads = re.findall(r"^# (.+)$", FRB, re.M)
check(f"{FR}: chapter headings in the required order", heads == ["1. INTRODUCTION", "2. TEST APPROACH AND METHODOLOGY", "3. TEST EXECUTION RESULTS", "4. DEFECT ANALYSIS AND METRICS",
                                                                "5. RESIDUAL RISK ASSESSMENT", "6. STANDARDS AND PROCESS INTEGRATION", "7. CONCLUSION, LIMITATIONS AND RECOMMENDATIONS", "REFERENCES", "APPENDICES"], str(heads))
subs = re.findall(r"^## (.+)$", FRB, re.M)
okn = all(re.match(r"\d\.\d+ ", h) or h.startswith("Appendix ") for h in subs) and sum(h.startswith("Appendix ") for h in subs) == 4
check(f"{FR}: numbered sub-sections (1.1, 1.2 ...) and appendices A-D", okn, str(subs[:3]))
# caption numbering is sequential inside each chapter and every cited table/figure exists
capt = re.findall(r"\*\*(Table|Figure) ([A-Z0-9]+)\.(\d+)\*\*", FRB)
seq = {}
for k, ch, n in capt:
    seq.setdefault((k, ch), []).append(int(n))
check(f"{FR}: {len(capt)} captions numbered 1, 2, 3 ... inside each chapter", all(v == list(range(1, len(v) + 1)) for v in seq.values()), str(seq))
have = {f"{k} {ch}.{n}" for k, ch, n in capt}
cited = set(re.findall(r"\b(Table|Figure) ([A-Z0-9]+\.\d+)", FRN))
check(f"{FR}: every table and figure cited in the text exists", all(f"{k} {i}" in have for k, i in cited), str([c for c in cited if f"{c[0]} {c[1]}" not in have]))
check(f"{FR}: every table and figure is cited in the text", all(f"{k} {i}" in {f"{a} {b}" for a, b in cited} for k, ch, n in capt for i in [f"{ch}.{n}"]), "")
# images exist
for im in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", FRB):
    check(f"{FR}: image exists {im}", (D / im).is_file())
# every DEF ID cited exists; Critical/Major labels agree
check(f"{FR}: every DEF ID cited exists", not (ids(FRB) - {d["Defect ID"] for d in df}), str(sorted(ids(FRB) - {d["Defect ID"] for d in df})))
# 3.1 / Table 3.1
fhas(f"All {N} designed test cases were executed. Of these, {P} passed and {Fa} failed, with none blocked and none left unexecuted, giving a pass rate of {pct(P, N)} and a fail rate of {pct(Fa, N)}")
t31 = {r[0]: r for r in ftable("3.1")}
for wk, s_, area in (("W1", 3, "Black-box"), ("W2", 4, "White-box"), ("W3", 5, ""), ("W4", 6, ""), ("W5", 7, "")):
    c = per_stage[s_]
    n_ = c["Pass"] + c["Fail"]
    check(f"{FR}: Table 3.1 {wk} = recount", t31.get(wk, [])[2:] == [str(n_), str(n_), str(c["Pass"]), str(c["Fail"]), pct(c["Pass"], n_)], str(t31.get(wk)))
tot = [r for r in ftable("3.1") if r[1] == "Total"]
check(f"{FR}: Table 3.1 total = recount", tot and tot[0][2:] == [str(N), str(N), str(P), str(Fa), pct(P, N)], str(tot))
fhas(f"Twenty-three of the 25 have at least one failing test case; only REQ-16 (pagination) and NFR-04 (performance) have none") if len(req_fail) == 23 else check(f"{FR}: failing requirements", False)
for tid, prefs in (("3.2", {"GUI (TC-GUI)": None}), ):
    pass
t32 = {r[0]: r for r in ftable("3.2")}
for label, k in (("GUI", "GUI"), ("Compatibility and configuration", "CMP"), ("Accessibility (WCAG 2.2 AA)", "ACC")):
    c = per_prefix[k]
    check(f"{FR}: Table 3.2 {label} = recount", t32.get(label, [])[1:] == [str(c["Pass"] + c["Fail"]), str(c["Pass"]), str(c["Fail"])], str(t32.get(label)))
t33 = {r[0]: r for r in ftable("3.3")}
for label, k in (("Web (TC-WEB)", "WEB"), ("API (TC-API)", "API")):
    c = per_prefix[k]
    check(f"{FR}: Table 3.3 {label} = recount", t33.get(label, [])[1:] == [str(c["Pass"] + c["Fail"]), str(c["Pass"]), str(c["Fail"])], str(t33.get(label)))
check(f"{FR}: Table 3.2 and 3.3 totals = Stage 5 and Stage 6 totals", [r for r in ftable("3.2") if r[0] == "Total"][0][1:] == ["26", str(per_stage[5]["Pass"]), str(per_stage[5]["Fail"])]
      and [r for r in ftable("3.3") if r[0] == "Total"][0][1:] == ["75", str(per_stage[6]["Pass"]), str(per_stage[6]["Fail"])])
fhas(f"Seven security test cases passed and nine failed") if (per_prefix["SEC"]["Pass"], per_prefix["SEC"]["Fail"]) == (7, 9) else check(f"{FR}: SEC counts", False)
fhas("(spoofing 6, tampering 5, repudiation 2, information disclosure 9, denial of service 4 and elevation of privilege 4)")
fhas(f"The four functions reached 100% statement coverage (31 of 31 statements) and 100% branch coverage (18 of 18 branches)")
check(f"{FR}: coverage figures = coverage.json", fig["coverage"]["statements"] == "31/31" and fig["coverage"]["branches"] == "18/18")
fhas(f"Twenty-eight tests passed and four failed") if (per_prefix["WB"]["Pass"], per_prefix["WB"]["Fail"]) == (28, 4) else check(f"{FR}: WB counts", False)
fhas(f"Forty-one test cases passed and 11 failed") if (per_prefix["BB"]["Pass"], per_prefix["BB"]["Fail"]) == (41, 11) else check(f"{FR}: BB counts", False)
# Table 3.4 performance
t34 = [r for r in ftable("3.4") if r[0] != "ID"]
sc = fig["performance"]["scenarios"]
check(f"{FR}: Table 3.4 has the 7 k6 rows of figures.json", len(t34) == len(sc) == 7)
for r_, s_ in zip(t34, sc):
    exp = [s_["tc"].replace(" _b", ""), None, f"{int(s_['req']):,}", f"{s_['rps']}", f"{int(s_['p95']):,}", f"{int(s_['max']):,}", "0"]
    ok_ = r_[0] == exp[0].split()[0] and r_[2:] == exp[2:] and s_["err"] == 0 and s_["e5xx"] == 0
    check(f"{FR}: Table 3.4 scenario {exp[0]} ({r_[1][:28]}) = k6 results", ok_, f"{r_} vs {exp}")
base = sc[0]
fhas(f"It sent {int(base['req'])} requests at {base['rps']} requests per second with a mean of {int(base['avg'])} ms, a 95th percentile (p95) of {int(base['p95'])} ms, a maximum of {int(base['max'])} ms and no errors")
rec_ = sc[-1]
fhas(f"gave the same p95 of {int(rec_['p95'])} ms and a maximum of {int(rec_['max'])} ms")
steps_ = fig["performance"]["steps"]
fhas(f"p95 was {steps_['005 API login'][3]} ms at 25 users and {steps_['005 API login'][4]} ms at 50 users")
fhas(f"rising from {steps_['004 API list (per_page=100)'][0]} ms at one user to {steps_['004 API list (per_page=100)'][4]} ms at 50 users")
fhas(f"stress scenario p95 reached {int(sc[5]['p95']):,} ms with a maximum of 9.6 seconds")
# Table 3.5 automation runs
t35 = {r[0]: r for r in ftable("3.5")}
for lab, key, cases in (("Full", "full", 23), ("Regression 1", "reg1", 39), ("Regression 2", "reg2", 39), ("Regression 3", "reg3", 39)):
    a_ = fig["automation"]["runs"][key]
    check(f"{FR}: Table 3.5 {lab} = automation runs", t35.get(lab, [])[1:] == [str(cases), str(a_["passed"]), str(a_["xfailed"]), str(a_["failed"]), str(a_["xpassed"]), str(a_["errors"]), f"{a_['seconds']:.1f}"], str(t35.get(lab)))
fhas("Twenty-five of the 30 Open defects are checked automatically in every regression run")
check(f"{FR}: manual-only defects DEF-004, 009, 012, 015, 031", ids(re.search(r"The other five \(([^)]*)\)", FRN).group(1)) == set(fig["automation"]["manual_only"]) and fig["automation"]["regression_defects"] == 25)
fhas(f"Nineteen were automated, 28 were already covered by an existing automated test, 12 were feasible but deferred, and 26 were kept manual")
fhas(f"Four HTML checks were added, giving {len(at)} automated tests, of which four drive a real browser")
check(f"{FR}: 85 manual TCs reviewed = Manual rows of the workbook", n_manual == 85, str(n_manual))
# 4.1 severity
fhas(f"Thirty-one defects were reported. Thirty are Open and one was rejected (DEF-013)") if (len(df), len(op)) == (31, 30) else check(f"{FR}: defect counts", False)
fhas(f"there are two Critical, seven Major, 16 Moderate and five Minor defects") if (fs["Critical"], fs["Major"], fs["Moderate"], fs["Minor"]) == (2, 7, 16, 5) else check(f"{FR}: severity counts", False)
t41 = {r[0]: r for r in ftable("4.1")}
for sv in ("Critical", "Major", "Moderate", "Minor"):
    pc = Counter(d["Final Priority"] for d in op if d["Final Severity"] == sv)
    r_ = t41.get(sv, ["", "", ""])
    check(f"{FR}: Table 4.1 {sv} count, priorities and IDs", r_[1] == str(fs[sv]) and r_[2] == f"{pc['High']} / {pc['Medium']} / {pc['Low']}"
          and (sv != "Moderate" or ids(r_[3]) == low_mod) and (sv == "Moderate" or ids(r_[3]) == by_sev[sv]), str(r_))
check(f"{FR}: Table 4.1 total", [r for r in ftable("4.1") if r[0] == "Total"][0][1:3] == [str(len(op)), f"{fp['High']} / {fp['Medium']} / {fp['Low']}"])
fhas(f"With the severities as first recorded the counts would be {rs['Critical']}, {rs['Major']}, {rs['Moderate']} and {rs['Minor']}; only DEF-022 was re-rated")
# 4.2 feature table
t42 = {r[0]: r for r in ftable("4.2")}
for key, name_ in (("F-07", "F-07 View"), ("F-03", "F-03 Create"), ("F-02", "F-02 Login"), ("F-04", "F-04 Edit"), ("F-01", "F-01 Reg"), ("F-09", "F-09 Dash"), ("F-11", "F-11 Access"),
                   ("X", "Cross-cutting"), ("F-05", "F-05 Compl"), ("F-06", "F-06 Del"), ("F-08", "F-08 Urg"), ("F-10", "F-10 Cat")):
    row = next((r for r in ftable("4.2") if r[0].startswith(name_)), None)
    c = featCM.get(key, Counter())
    check(f"{FR}: Table 4.2 {key} = recount", row is not None and row[1] == str(feat[key]) and row[2] == f"{c['Critical']} / {c['Major']}", f"{row} vs {feat[key]} {dict(c)}")
cc = next(r for r in ftable("4.2") if r[0].startswith("Cross-cutting"))
check(f"{FR}: cross-cutting IDs", ids(cc[0]) == {d["Defect ID"] for d in op if not re.findall(r"F-\d{2}", d["Affected Feature"])})
# 4.3 root-cause groups
t43 = [r for r in ftable("4.3") if r[0] != "Root-cause group"]
allg = [x for r in t43 for x in sorted(ids(r[1]))]
check(f"{FR}: Table 4.3 covers each Open defect once, counts match", sorted(allg) == sorted(d["Defect ID"] for d in op) and all(len(ids(r[1])) == int(r[2]) for r in t43), f"{len(allg)} ids")
# 4.4 stage found
t44 = ftable("4.4")
check(f"{FR}: Table 4.4 defects by week found = workbook Stage Found", [int(x) for x in t44[1][1:]] == [sf.get(s_, 0) for s_ in range(3, 9)], str(t44))
# 4.5 density
t45 = ftable("4.5")
check(f"{FR}: Table 4.5 density rows = recount ({src} lines, {py} Python lines)", t45[1][1:] == [str(src), f"{len(op)} / {src / 1000:.3f} = {dens}"] and t45[2][1:] == [str(py), f"{len(op)} / {py / 1000:.3f} = {round(len(op) / (py / 1000), 1)}"], str(t45))
fhas(f"The density of {dens} defects per KLOC")
check(f"{FR}: line counts app.py 482, helpers.py 75, templates 169, style.css 79", (lines["app.py"], lines["helpers.py"], fig["density"]["loc_html"], fig["density"]["loc_css"]) == (482, 75, 169, 79) and "app.py (482 lines), helpers.py (75), six templates (169) and style.css (79)" in FRN)
# 5 residual risk
t51 = {r[0]: r for r in ftable("5.1")}
for r in risks:
    exp = (f"{r[3]} × {r[4]} = {r[3] * r[4]} {lvl(r[3] * r[4])}", f"{r[11]} × {r[12]} = {r[11] * r[12]} {lvl(r[11] * r[12])}",
           "Up" if r[11] * r[12] > r[3] * r[4] else "Down" if r[11] * r[12] < r[3] * r[4] else "Same")
    got = t51.get(r[0], ["", "", "", "", ""])
    check(f"{FR}: Table 5.1 {r[0]} scores = workbook", tuple(got[2:]) == exp, f"{got[2:]} vs {exp}")
check(f"{FR}: Table 5.1 has 14 risks", len(t51) - 1 == 14)
fhas(f"After testing, {new_lv['High']} of the 14 risks are High, compared with eight in the original estimate. Six risks rose (R-07 to R-12), one fell (R-06) and seven stayed the same, and 13 of the 14 risks are confirmed") if (new_lv["High"], old_lv["High"], chg["Up"], chg["Down"], chg["Same"], confirmed) == (11, 8, 6, 1, 7, 13) else check(f"{FR}: risk totals", False)
fhas(f"Original totals were {old_lv['High']} High, {old_lv['Medium']} Medium and 0 Low; residual totals are {new_lv['High']} High, {new_lv['Medium']} Medium and 0 Low")
# 6 ISO table
t61 = {r[0]: r for r in ftable("6.1")}
pcs = {"Functional suitability": ["BB", "WB", "WEB", "API"], "Performance efficiency": ["PERF"], "Compatibility": ["CMP"], "Usability, including accessibility": ["GUI", "ACC"], "Security": ["SEC"]}
tot_tc = 0
for nm_, ks in pcs.items():
    c = Counter()
    for k in ks:
        c.update(per_prefix[k])
    tot_tc += c["Pass"] + c["Fail"]
    check(f"{FR}: Table 6.1 {nm_} test cases = recount", t61[nm_][2] == f"{c['Pass'] + c['Fail']} ({c['Pass']} / {c['Fail']})", f"{t61[nm_][2]} vs {c}")
check(f"{FR}: Table 6.1 directly evaluated rows cover all {N} test cases", tot_tc == N)
r5rows = {}
for line in doc[R5].splitlines():
    mm = re.match(r"\| \*\*([^*]+)\*\*[^|]*\|([^|]*)\|([^|]*)\|([^|]*)\|", line)
    if mm:
        cm_ = re.match(r"\s*(\d+):", mm.group(4))
        r5rows[mm.group(1).split(" (")[0]] = int(cm_.group(1)) if cm_ else 0
want_def = {"Functional suitability": "Functional Suitability", "Performance efficiency": "Performance Efficiency", "Compatibility": "Compatibility", "Usability, including accessibility": "Usability",
            "Security": "Security", "Reliability": "Reliability", "Maintainability": "Maintainability", "Portability": "Portability"}
check(f"{FR}: Table 6.1 Open-defect counts = 05_Standards_Integration.md and sum to {len(op)}",
      all(t61[k][3] == str(r5rows[v]) for k, v in want_def.items()) and sum(int(t61[k][3]) for k in want_def) == len(op), str({k: (t61[k][3], r5rows[v]) for k, v in want_def.items()}))
fhas("(39 cases in 16.5 to 20.6 seconds)") if False else fhas("rapid feedback (39 cases in 16.5 to 20.6 seconds)")
# 7 recommendations: defect IDs exist; labelled severities
for tid in ("7.1", "7.2"):
    for r in ftable(tid)[1:]:
        for d_ in ids(r[-2]):
            check(f"{FR}: Table {tid} cites {d_} (exists, Open)", d_ in {d["Defect ID"] for d in op})
t71 = {r[0]: r for r in ftable("7.1")}
check(f"{FR}: Table 7.1 Priority 1 = the 9 Critical and Major defects", set().union(*[ids(r[2]) for r in ftable("7.1")[1:]]) == by_sev["Critical"] | by_sev["Major"], str(sorted(set().union(*[ids(r[2]) for r in ftable("7.1")[1:]]))))
fhas(f"The group executed {N} test cases, {P} of which passed and {Fa} of which failed, and reported {len(df)} defects, of which {len(op)} are Open and one was rejected")
fhas(f"at a density of {dens} defects per thousand lines of source")
# Appendix A and B against the workbook
tA = {r[0]: r for r in ftable("A.1")}
check(f"{FR}: Table A.1 lists all {len(df)} defects", set(tA) - {"ID"} == {d["Defect ID"] for d in df})
for d in df:
    feats = ", ".join(sorted(set(re.findall(r"F-\d{2}", d["Affected Feature"])))) or "All"
    exp = [feats, d["Final Severity"] or "–", d["Final Priority"] or "–", d["Status"]]
    check(f"{FR}: Table A.1 {d['Defect ID']} = workbook", tA[d["Defect ID"]][2:] == exp, f"{tA[d['Defect ID']][2:]} vs {exp}")
tB = {r[0]: r for r in ftable("B.1")}
check(f"{FR}: Table B.1 lists all {len(rtm)} requirements", set(tB) - {"Req ID"} == {r[0] for r in rtm})
for r in rtm:
    lst = [x.strip() for x in r[3].split(",")]
    f_ = sum(status_tc[x] == "Fail" for x in lst)
    dl = sorted(set(re.findall(r"DEF-\d{3}", r[6] or "")))
    got = tB[r[0]]
    check(f"{FR}: Table B.1 {r[0]} = RTM", got[2:5] == [str(len(lst)), str(f_), "Fail" if f_ else "Pass"] and (ids(got[5]) == set(dl)), f"{got[2:]} vs {len(lst)} {f_} {dl}")
# C: tool versions against requirements-qa.txt
reqs = (REPO / "requirements-qa.txt").read_text()
for tool, ver in (("pytest", "9.2.0"), ("pytest-cov", "7.1.0"), ("requests", "2.34.2"), ("selenium", "4.52.0"), ("openpyxl", "3.1.5"), ("matplotlib", "3.11.2")):
    check(f"{FR}: Appendix C {tool} {ver} = requirements-qa.txt", f"{tool}=={ver}" in reqs and f"| {tool if tool != 'selenium' else 'Selenium'} | {ver} |" in FRB)
# references: APA 7 shape and in-text citations resolve
refs_block = FRB.split("# REFERENCES", 1)[1].split("# APPENDICES", 1)[0]
refs_list = [p_.strip() for p_ in refs_block.strip().split("\n\n") if p_.strip()]
check(f"{FR}: {len(refs_list)} references, each with a year or n.d. and in alphabetical order",
      all(re.search(r"\((\d{4}[a-z]?|n\.d\.)\)\.", r_) for r_ in refs_list) and [re.sub(r"[^a-z0-9 ]", "", r_.lower()) for r_ in refs_list] == sorted(re.sub(r"[^a-z0-9 ]", "", r_.lower()) for r_ in refs_list),
      "; ".join(r_[:25] for r_ in refs_list))
body_wo_refs = FRB.split("# REFERENCES", 1)[0]
cites = re.findall(r"\(([^()]*?(?:\d{4}[a-z]?|n\.d\.)[^()]*)\)", body_wo_refs)
text_cites = " ".join(cites)
for r_ in refs_list:
    first = r_.split(".")[0] if not r_.startswith("International") else "ISO/IEC"
    yr = re.search(r"\((\d{4}[a-z]?|n\.d\.)\)\.", r_).group(1)
    key_ = {"Abdullateef": "Abdullateef", "Deque Systems": "Deque Systems", "Grafana Labs": "Grafana Labs", "ISO/IEC": "ISO/IEC", "OWASP Foundation": "OWASP Foundation", "Pallets": "Pallets",
            "pytest development team": "pytest development team", "pytest-dev": "pytest-dev", "Reitz, K": "Reitz", "Selenium Project": "Selenium Project", "WebAIM": "WebAIM", "World Wide Web Consortium": "W3C"}[first]
    check(f"{FR}: reference '{key_} {yr}' is cited in the text", f"{key_}, {yr}" in text_cites or (key_ == "Abdullateef" and re.search(rf"Abdullateef, {yr}", text_cites)) or (key_ == "ISO/IEC" and "ISO/IEC], 2011" in text_cites) or (key_ == "W3C" and "W3C" in text_cites), yr)
for who, yr in re.findall(r"\((Abdullateef), (\d{4}[a-z]?)[,;)]", body_wo_refs):
    check(f"{FR}: citation Abdullateef {yr} has a reference entry", f"Abdullateef. ({yr})." in refs_block)

# ---------------------------------------------------------------- 6. wording scan
# The words are written with character classes so that this file does not itself contain them.
bad = re.compile(r"(?i)\bc[l]aude\b|anthrop[i]c|\bA[I]\b|\bL[L]M\b|h[a]zeeq|a[i]dinorazri|a[f]iq|nurnat[a]sya|reviewed by [A-Z]")
for n, t in doc.items():
    hits = bad.findall(t)
    check(f"{n}: no attribution/assistant wording", not hits, str(hits))
brief_quote = '"without claiming that testing proves the software is defect-free"'
check("01: brief quote present once", doc[R1].count(brief_quote) == 1)
check("01: never claims defect-free (outside the brief quote)", not re.search(r"(?i)(is|are) (defect|bug)[- ]free", doc[R1].replace(brief_quote, "")))

# ---------------------------------------------------------------- report
fails = [r for r in results if not r[0]]
for ok, name, detail in results:
    if not ok:
        print("MISMATCH:", name, detail)
print(f"{len(results)} checks, {len(results) - len(fails)} OK, {len(fails)} mismatches")
sys.exit(1 if fails else 0)
