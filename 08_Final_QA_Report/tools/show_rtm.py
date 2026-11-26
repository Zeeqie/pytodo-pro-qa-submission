"""Print RTM rows (and the linked defects) from the workbook, for the live demo. Read-only.

    .venv/bin/python 08_Final_QA_Report/tools/show_rtm.py REQ-08 NFR-01

The workbook stores Overall Result as a formula without a cached value, so it is derived here
with the same rule as the formula: Fail if any listed TC has Status Fail; Incomplete if any is
Blocked or Not Run; otherwise Pass. No app is started and no test is run.
"""
import sys
from pathlib import Path

import openpyxl

WB = Path(__file__).resolve().parents[2] / "07_Test_Management" / "PyTodo_QA_Master.xlsx"


def main(req_ids):
    wb = openpyxl.load_workbook(WB)
    tc = {r[0]: r for r in wb["TestCases"].iter_rows(min_row=2, values_only=True) if r[0]}
    dfx = {r[0]: r for r in wb["Defects"].iter_rows(min_row=2, values_only=True) if r[0]}
    h = [c.value for c in wb["Defects"][1]]
    fs, fp, st = h.index("Final Severity"), h.index("Final Priority"), h.index("Status")
    rtm = {r[0]: r for r in wb["RTM"].iter_rows(min_row=2, values_only=True) if r[0]}
    for rid in req_ids or sorted(rtm)[:3]:
        if rid not in rtm:
            print(f"{rid}: not in the RTM")
            continue
        r = rtm[rid]
        ids = [x.strip() for x in r[3].split(",")]
        stat = [tc[i][9] for i in ids]
        overall = "Fail" if "Fail" in stat else "Incomplete" if any(s in ("Blocked", "Not Run") for s in stat) else "Pass"
        print(f"{rid}  {r[1][:110]}")
        print(f"  Test cases ({len(ids)}): {stat.count('Pass')} Pass, {stat.count('Fail')} Fail  ->  Overall Result: {overall}")
        print(f"  Failing TCs: {', '.join(i for i, s in zip(ids, stat) if s == 'Fail') or '-'}")
        print(f"  Result history: {r[5]}")
        for d in [x.strip() for x in (r[6] or "").split(",") if x.strip()]:
            row = dfx[d]
            print(f"  {d}  {row[fs]}/{row[fp]}  {row[st]}  {row[1][:80]}")
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
