# Source Fingerprint - PyTodo Pro as Received

Recorded 2026-11-04.

The lecturer's package arrived in `inputs/` as an **already-extracted folder** `inputs/pytodo_pro_student/`, not as a `.zip`. With the team's agreement, a folder fingerprint is recorded instead of a zip SHA-256.

| Item | Value |
|---|---|
| Received as | folder `pytodo_pro_student/` (no zip present) |
| App files | 11 (excluding macOS `.DS_Store`, which was created by Finder on 2026-11-04 16:00 and is not part of the app) |
| Total size | 32,397 bytes (app files only) |
| App file timestamps | 2026-09-19 14:36 (all 11 files) |
| **Folder fingerprint (SHA-256)** | `c90370946c94ce8a901913d1ad90c1315165b08dd2face4739e653075ba1a3ab` |
| Brief `inputs/Group Project.pdf` SHA-256 | `d11dfa9f85a6671d5ee5730f94a9eb7d29c5744a4c5b9294fddb91fc826ae5d8` (173,453 bytes) |

## How the fingerprint is computed (macOS/Linux)

```bash
cd inputs/pytodo_pro_student     # or: cd pytodo-pro (before first run)
find . -type f ! -name .DS_Store ! -path './__pycache__/*' ! -name pytodo_pro.db | LC_ALL=C sort | xargs shasum -a 256 | shasum -a 256
```
It is the SHA-256 of the sorted list of `<sha256>  ./<path>` lines. Per-file hashes are in `app_hash_manifest_before.txt`.

## Copy into the workspace

```bash
mkdir pytodo-pro
rsync -a --exclude .DS_Store inputs/pytodo_pro_student/ pytodo-pro/
```
The fingerprint of `pytodo-pro/` after the copy was identical (`c9037094...a3ab`, 11 files). The original folder in `inputs/` was left untouched.
