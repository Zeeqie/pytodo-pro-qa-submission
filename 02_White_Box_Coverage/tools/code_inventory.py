#!/usr/bin/env python3
"""Read-only code inventory of PyTodo Pro using Python's ast module.

Usage (from the workspace root):
    python3 -I pytodo-pro-qa/02_White_Box_Coverage/tools/code_inventory.py [--app PATH] [--out PATH]

For every function/method in every .py file of the app, writes one CSV row:
    file, function, start_line, end_line, span_lines, loc, decision_points, decision_breakdown

- start_line: line of the `def` keyword (decorators not included)
- span_lines: end_line - start_line + 1
- loc: non-blank lines in the span that are not comment-only lines
- decision_points counts: if/elif (ast.If), conditional expression (ast.IfExp),
  for, while, try (1 per try statement), except (1 per handler),
  boolean operators (and/or: number of operands - 1), comprehension `if` clauses.
  Nested functions are counted separately, not in their parent.
  Approximate cyclomatic complexity = decision_points + 1.

The script parses source files as text only. It never imports or executes app code
and never writes inside the app folder.
"""
import argparse
import ast
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_APP = os.path.normpath(os.path.join(HERE, "..", "..", "..", "pytodo-pro"))
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, "..", "code_inventory.csv"))
SKIP_DIRS = {".git", "venv", ".venv", "__pycache__", "node_modules"}
FUNC_TYPES = (ast.FunctionDef, ast.AsyncFunctionDef)


def count_decisions(func_node):
    counts = {"if": 0, "ifexp": 0, "for": 0, "while": 0, "try": 0,
              "except": 0, "boolop": 0, "comp_if": 0}

    def visit(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, FUNC_TYPES + (ast.Lambda, ast.ClassDef)):
                continue  # nested scopes are reported on their own
            if isinstance(child, ast.If):
                counts["if"] += 1
            elif isinstance(child, ast.IfExp):
                counts["ifexp"] += 1
            elif isinstance(child, (ast.For, ast.AsyncFor)):
                counts["for"] += 1
            elif isinstance(child, ast.While):
                counts["while"] += 1
            elif isinstance(child, ast.Try) or type(child).__name__ == "TryStar":
                counts["try"] += 1
            elif isinstance(child, ast.ExceptHandler):
                counts["except"] += 1
            elif isinstance(child, ast.BoolOp):
                counts["boolop"] += len(child.values) - 1
            elif isinstance(child, ast.comprehension):
                counts["comp_if"] += len(child.ifs)
            visit(child)

    visit(func_node)
    return counts


def iter_functions(tree):
    """Yield (qualified_name, node) for every function, including methods and nested ones."""
    def walk(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, FUNC_TYPES):
                name = f"{prefix}{child.name}"
                yield name, child
                yield from walk(child, name + ".")
            elif isinstance(child, ast.ClassDef):
                yield from walk(child, f"{prefix}{child.name}.")
            else:
                yield from walk(child, prefix)
    yield from walk(tree, "")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--app", default=DEFAULT_APP)
    p.add_argument("--out", default=DEFAULT_OUT)
    args = p.parse_args()
    app_dir = os.path.abspath(args.app)

    rows = []
    for root, dirs, files in os.walk(app_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fname in sorted(files):
            if not fname.endswith(".py"):
                continue
            path = os.path.join(root, fname)
            rel = os.path.relpath(path, app_dir).replace(os.sep, "/")
            with open(path, encoding="utf-8") as f:
                source = f.read()
            lines = source.splitlines()
            tree = ast.parse(source, filename=rel)
            for name, node in iter_functions(tree):
                start, end = node.lineno, node.end_lineno
                span = lines[start - 1:end]
                loc = sum(1 for ln in span if ln.strip() and not ln.strip().startswith("#"))
                c = count_decisions(node)
                total = sum(c.values())
                breakdown = ";".join(f"{k}={v}" for k, v in c.items() if v)
                rows.append([rel, name, start, end, end - start + 1, loc, total, breakdown])

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["file", "function", "start_line", "end_line", "span_lines", "loc",
                    "decision_points", "decision_breakdown"])
        w.writerows(rows)
    print(f"Wrote {len(rows)} functions to {args.out}")


if __name__ == "__main__":
    main()
