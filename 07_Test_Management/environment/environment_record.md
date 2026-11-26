# Test Environment Record (Stage 1)

Recorded: 2026-11-04 16:06:31 +08 (UTC+8, local time zone of the machine). Recorded on the team's test machine.

| Item | Value | How obtained |
|---|---|---|
| OS | macOS 26.5 (build 25F71), Darwin 25.5.0 | `sw_vers`, `uname -r` |
| Architecture | arm64 | `uname -m` |
| CPU | Apple M1, 8 cores | `sysctl -n machdep.cpu.brand_string hw.ncpu` |
| RAM | 8.0 GiB (8,589,934,592 bytes) | `sysctl -n hw.memsize` |
| Python (project venv) | 3.12.15 (Homebrew `/opt/homebrew/bin/python3.12`) | `.venv/bin/python --version` |
| pip (project venv) | 26.2.2 | `.venv/bin/pip --version` |
| Flask / Werkzeug | 3.0.3 / 3.1.9 | `importlib.metadata.version` |
| Other installed packages | see `pip_freeze_app.txt` | `pip freeze` |
| Git | 2.39.5 (Apple Git-154) | `git --version` |
| GitHub CLI | 2.102.0 (2026-09-30) | `gh --version` |
| Homebrew | 7.0.10 | `brew --version` |
| Other Pythons present (not used) | 3.15.0 (`python3` default), 3.10, 3.11 (`/usr/local/bin`, Intel builds) | `ls /opt/homebrew/bin /usr/local/bin` |
| Database | SQLite via Python 3.12 `sqlite3` module; file `pytodo-pro/pytodo_pro.db` | app.py:30 |
| QA tooling (added 2026-11-06, Stage 4) | pytest 9.2.0, pytest-cov 7.1.0 (pulls in coverage 7.17.2), openpyxl 3.1.5 (workbook editing; installed 2026-11-06 during Stage 4A); pinned in `requirements-qa.txt` | `.venv/bin/pip freeze` |

Why Python 3.12: the app does not state a Python version; Flask 3.0.3 needs >=3.8. Python 3.12 was chosen over the newer 3.15 already installed because it is a mature release that Flask 3.0.3 is known to support.

## Browsers (for compatibility testing)

Versions read on 2026-11-04 16:26 +08 with `defaults read "/Applications/<App>.app/Contents/Info" CFBundleShortVersionString` (and `CFBundleVersion` for the build).

| Browser | Version | Build | How installed |
|---|---|---|---|
| Google Chrome | 156.0.8078.80 | 8078.80 | already present before Stage 1 |
| Safari | 26.5 | 21624.2.5.11.4 | bundled with macOS 26.5 |
| Mozilla Firefox | 159.0.1 | 15926.11.2 | `brew install --cask firefox` (2026-11-04) |
| Microsoft Edge | 156.0.4314.58 | 156.0.4314.58 | `brew install --cask microsoft-edge` (2026-11-04) |

Browsers auto-update. Re-read the versions on the day of each compatibility test run and record them with the results.

## Commands used (worked on this machine, run from the workspace root `STQA_Project/`)

```bash
# venv + dependencies (venv lives in the QA repo, NOT in the app folder)
/opt/homebrew/bin/python3.12 -m venv pytodo-pro-qa/.venv
pytodo-pro-qa/.venv/bin/pip install -r pytodo-pro/requirements.txt
pytodo-pro-qa/.venv/bin/pip freeze > pytodo-pro-qa/07_Test_Management/environment/pip_freeze_app.txt
# QA tooling (Stage 4, 2026-11-06)
pytodo-pro-qa/.venv/bin/pip install -r pytodo-pro-qa/requirements-qa.txt
```

### Start the app (README.md:13 `python app.py`, run from inside the app folder)
```bash
cd pytodo-pro
../pytodo-pro-qa/.venv/bin/python app.py
# Serves http://127.0.0.1:5000 ; first start creates pytodo_pro.db
```
In Stage 1 it was started in the background with
`nohup ../pytodo-pro-qa/.venv/bin/python app.py > <scratch>/server.log 2>&1 &`.

### Stop the app
- Foreground: press **Ctrl+C** in that terminal.
- Background (as done in Stage 1): debug mode runs a reloader parent and a child process, both listening on port 5000. Send SIGTERM to both:
  ```bash
  lsof -nP -iTCP:5000 -sTCP:LISTEN     # shows the PIDs
  kill -TERM <child_pid> <parent_pid>
  ```
  Note: `kill -INT` did not stop background-started processes (shell background jobs ignore SIGINT); `kill -TERM` stopped them. Verified with `curl` (no response) and `lsof` (port free).
