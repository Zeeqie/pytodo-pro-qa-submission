"""pytest plugin for Stage 8 runs (loaded with -p aut_plugin by run_regression.py).

1. Manifest: referenced Stage 4/6/7 tests listed in regression_manifest.txt get the
   `regression` marker at collection (their files are not changed).
2. Known open defects: tests listed in known_defects.json get
   xfail(strict=True, raises=AssertionError, reason="DEF-xxx") - but only while that defect's
   Status in the Defects sheet is Open. A fixed defect makes the test XPASS, which strict
   turns into a failure ("update DEF-xxx to Retest").
3. Evidence redirection: every loaded Stage 6-style conftest module (04_Web_API/tests,
   05 stage6_conftest, stage8_s6) writes to 06_Automation_Regression/evidence/<AUT_RUN>/.
4. Guard once: the Stage 6 guard (local URL, port owned by the disposable copy, copy matches
   the baseline, fresh DB) runs once before the first test. The per-folder guards then still
   check the URL, port and copy, but their fresh-DB check is replaced by "verified once at
   session start" (tests of one folder create users before the next folder's guard runs).
Nothing runs on --collect-only except the marker/xfail bookkeeping.
"""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

import pytest

AUT_DIR = Path(__file__).resolve().parent
REPO_ROOT = AUT_DIR.parent
MANIFEST = AUT_DIR / "regression_manifest.txt"
KNOWN = AUT_DIR / "known_defects.json"
WORKBOOK = REPO_ROOT / "07_Test_Management" / "PyTodo_QA_Master.xlsx"

import aut_harness  # noqa: E402  (sets STAGE6_APP_DIR default, loads stage8_s6)


def _manifest():
    if not MANIFEST.exists():
        return set()
    return {ln.strip() for ln in MANIFEST.read_text().splitlines() if ln.strip() and not ln.startswith("#")}


def _open_defects():
    import openpyxl
    ws = openpyxl.load_workbook(WORKBOOK, read_only=True)["Defects"]
    rows = ws.iter_rows(values_only=True)
    head = list(next(rows))
    si = head.index("Status")
    return {r[0] for r in rows if r and r[0] and r[si] == "Open"}


def _stage6_modules():
    return [m for m in list(sys.modules.values())
            if m is not None and hasattr(m, "ExchangeLog") and hasattr(m, "_check_fresh_db")
            and hasattr(m, "stage6_guard")]


def _guard_once(config):
    s6 = aut_harness.s6
    url = urlsplit(s6.BASE_URL)
    if url.hostname not in ("127.0.0.1", "localhost"):
        s6._stop(f"base URL {s6.BASE_URL} is not local")
    mods = _stage6_modules()
    dirs = {str(m.APP_DIR) for m in mods}
    if len(dirs) != 1:
        s6._stop(f"loaded harness modules point at different copies: {sorted(dirs)}")
    if not s6.APP_DIR.is_dir():
        s6._stop(f"app copy folder {s6.APP_DIR} does not exist")
    if s6.APP_DIR == s6.LIVE_APP or s6.LIVE_APP in s6.APP_DIR.parents:
        s6._stop("STAGE6_APP_DIR points at the live app folder")
    pids = s6._listening_pids(url.port or 80)
    if not pids:
        s6._stop(f"nothing is listening on port {url.port}; start the app copy first")
    for pid in pids:
        if s6._cwd(pid) != s6.APP_DIR:
            s6._stop(f"process {pid} on port {url.port} does not run from the copy {s6.APP_DIR}")
    s6._check_copy_integrity()
    s6._check_fresh_db()
    for m in mods:
        m._check_fresh_db = lambda: None  # verified once above, before any test ran


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(session, config, items):
    manifest = _manifest()
    known = json.loads(KNOWN.read_text())["tests"] if KNOWN.exists() else {}
    open_defs = _open_defects() if known else set()
    config._aut_xfail = {}
    for item in items:
        if item.nodeid in manifest:
            item.add_marker(pytest.mark.regression)
        tid = aut_harness.tc_id(getattr(item, "originalname", item.name))
        entry = known.get(tid)
        if entry and entry["defect"] in open_defs:
            item.add_marker(pytest.mark.xfail(strict=True, raises=AssertionError,
                                              reason=f"{entry['defect']} (known open defect)"))
            config._aut_xfail[item.nodeid] = entry["defect"]
    for m in _stage6_modules():
        aut_harness.retarget(m)
    if not config.option.collectonly:
        _guard_once(config)


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and hasattr(rep, "wasxfail"):
        # header of the evidence log: show the known defect instead of a bare "skipped"
        item.stage6_outcome = (f"xfailed ({rep.wasxfail})" if rep.skipped
                               else f"XPASS - known defect no longer reproduces ({rep.wasxfail})")
        # an xfail hides the assertion text; record it so each run shows WHY it failed
        msg = str(call.excinfo.value) if call.excinfo else "(no failure - XPASS)"
        out = AUT_DIR / "results" / f"xfail_details_{aut_harness.RUN_LABEL}.txt"
        out.parent.mkdir(exist_ok=True)
        with out.open("a", encoding="utf-8") as f:
            f.write(f"{item.nodeid}\n  reason: {rep.wasxfail}\n  outcome: {item.stage6_outcome}\n"
                    f"  assertion: {' | '.join(msg.splitlines())[:900]}\n")


def pytest_report_header(config):
    s6 = aut_harness.s6
    return [f"Stage 8 run {aut_harness.RUN_LABEL}: copy {s6.APP_DIR}, evidence {aut_harness.EVIDENCE_DIR}"]
