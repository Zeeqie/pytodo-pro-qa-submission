#!/usr/bin/env python3
"""Read-only integrity check for the PyTodo Pro application folder.

Usage (run from the workspace root, i.e. the folder that contains pytodo-pro/ and pytodo-pro-qa/):

    python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py baseline
    python3 pytodo-pro-qa/07_Test_Management/app_baseline/verify_app_integrity.py verify

Options:
    --app PATH       folder to check (default: ../../../pytodo-pro relative to this script)
    --manifest PATH  manifest file (default: app_hash_manifest_before.txt next to this script)

The script only READS files inside the app folder. It never writes there.
Files named in IGNORED_FILE_NAMES (macOS Finder metadata) are skipped in both modes.
"""
import argparse
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_APP = os.path.normpath(os.path.join(HERE, "..", "..", "..", "pytodo-pro"))
DEFAULT_MANIFEST = os.path.join(HERE, "app_hash_manifest_before.txt")
EXCLUDE_DIRS = {".git"}
# OS metadata files, not part of the app. macOS Finder creates .DS_Store when a folder is opened.
IGNORED_FILE_NAMES = {".DS_Store"}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def scan(app_dir):
    """Return {relative_path: (size_bytes, sha256)} for every file under app_dir."""
    result = {}
    for root, dirs, files in os.walk(app_dir):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS)
        for name in files:
            if name in IGNORED_FILE_NAMES:
                continue
            full = os.path.join(root, name)
            if not os.path.isfile(full):
                continue
            rel = os.path.relpath(full, app_dir).replace(os.sep, "/")
            result[rel] = (os.path.getsize(full), sha256_of(full))
    return result


def write_manifest(entries, manifest_path, app_dir):
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write("# PyTodo Pro hash manifest (baseline)\n")
        f.write(f"# app folder: {os.path.basename(app_dir)}\n")
        f.write(f"# files: {len(entries)}\n")
        f.write("# relative_path\tsize_bytes\tsha256\n")
        for rel in sorted(entries):
            size, digest = entries[rel]
            f.write(f"{rel}\t{size}\t{digest}\n")


def read_manifest(manifest_path):
    entries = {}
    with open(manifest_path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            rel, size, digest = line.split("\t")
            entries[rel] = (int(size), digest)
    return entries


def main():
    p = argparse.ArgumentParser(description="PyTodo Pro read-only integrity baseline/verify")
    p.add_argument("mode", choices=["baseline", "verify"])
    p.add_argument("--app", default=DEFAULT_APP)
    p.add_argument("--manifest", default=DEFAULT_MANIFEST)
    args = p.parse_args()

    app_dir = os.path.abspath(args.app)
    if not os.path.isdir(app_dir):
        print(f"ERROR: app folder not found: {app_dir}")
        return 2

    print(f"Ignored file names (OS metadata, both modes): {', '.join(sorted(IGNORED_FILE_NAMES))}")
    current = scan(app_dir)

    if args.mode == "baseline":
        if os.path.exists(args.manifest):
            print(f"ERROR: manifest already exists, refusing to overwrite: {args.manifest}")
            return 2
        write_manifest(current, args.manifest, app_dir)
        print(f"Baseline written: {args.manifest}")
        print(f"Total files: {len(current)}")
        return 0

    before = read_manifest(args.manifest)
    unchanged = sorted(r for r in before if r in current and current[r] == before[r])
    modified = sorted(r for r in before if r in current and current[r] != before[r])
    deleted = sorted(r for r in before if r not in current)
    new = sorted(r for r in current if r not in before)

    print(f"App folder: {app_dir}")
    print(f"Manifest:   {args.manifest}")
    print(f"Baseline files: {len(before)}  Current files: {len(current)}")
    print(f"UNCHANGED: {len(unchanged)}")
    print(f"MODIFIED:  {len(modified)}")
    print(f"DELETED:   {len(deleted)}")
    print(f"NEW:       {len(new)}")
    for label, items in (("UNCHANGED", unchanged), ("MODIFIED", modified),
                         ("DELETED", deleted), ("NEW", new)):
        print(f"\n[{label}]")
        for r in items:
            print(f"  {r}")
        if not items:
            print("  (none)")
    return 1 if (modified or deleted) else 0


if __name__ == "__main__":
    sys.exit(main())
