"""Check the node tables in 02_Control_Flow_Analysis.md against helpers.py.

For every node-table row "| node | line | `anchor` | ... |" and every
decision-table row "| D# | line | `predicate` | ... |" the quoted text must
appear on that line of pytodo-pro/helpers.py. helpers.py is read as plain text; it is never imported or run.

Run from the workspace root (the folder containing pytodo-pro/ and pytodo-pro-qa/):
    python3 pytodo-pro-qa/02_White_Box_Coverage/tools/verify_node_lines.py
Exit code 0 = all rows match.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "pytodo-pro" / "helpers.py"
DOC = ROOT / "pytodo-pro-qa" / "02_White_Box_Coverage" / "02_Control_Flow_Analysis.md"

ROW = re.compile(r"^\| (\w+) \| (\d+) \| `(.+?)` \|")


def main():
    src = SOURCE.read_text(encoding="utf-8").splitlines()
    unit = "?"
    checked = failed = 0
    for text in DOC.read_text(encoding="utf-8").splitlines():
        if text.startswith("## U"):
            unit = text[3:].split()[0] + " " + text.split("`")[1]
        m = ROW.match(text)
        if not m:
            continue
        node, line, code = m.group(1), int(m.group(2)), m.group(3)
        actual = src[line - 1].strip() if 0 < line <= len(src) else "<no such line>"
        ok = code in actual
        checked += 1
        failed += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {unit:32} node {node:3} line {line:3}  {actual}")
    print(f"\nChecked {checked} rows (node + decision tables): {checked - failed} match, {failed} mismatch.")
    return 1 if failed or not checked else 0


if __name__ == "__main__":
    sys.exit(main())
