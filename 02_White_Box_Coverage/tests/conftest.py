"""Make the app's helpers.py importable without touching the app folder.

The app directory comes from the environment variable PYTODO_APP_DIR, or
defaults to <repo>/../pytodo-pro. helpers.py is only imported (read), never
changed. Bytecode writing is switched off so no __pycache__ file is created
inside the app folder (run Python with -B / PYTHONDONTWRITEBYTECODE=1 as well).
"""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parents[2]
APP_DIR = Path(os.environ.get("PYTODO_APP_DIR", REPO_ROOT.parent / "pytodo-pro")).resolve()

if not (APP_DIR / "helpers.py").is_file():
    raise RuntimeError(f"helpers.py not found in {APP_DIR}; set PYTODO_APP_DIR to the app folder")

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
