"""Stage 8 harness: reuse the Stage 6 guard, evidence log and HTTP client by import (no copy).

Loads 04_Web_API/tests/conftest.py as the module `stage8_s6` and changes only what differs in
Stage 8 (no Stage 6/7 file is edited):
  - evidence goes to 06_Automation_Regression/evidence/<AUT_RUN>/EV_<ID>_<date>_<a|b..>.log
  - raw debug pages go to <workspace>/tools_out/stage8/ (never into the repo)
  - the disposable copy defaults to <workspace>/tools_out/stage8_app (env STAGE6_APP_DIR overrides)
  - test IDs: test_at_### -> AT-###, plus the Stage 4/6/7 prefixes for referenced tests
"""
import importlib.util
import os
import re
import sys
from pathlib import Path

AUT_DIR = Path(__file__).resolve().parent
REPO_ROOT = AUT_DIR.parent
WORKSPACE = REPO_ROOT.parent
STAGE6_TESTS = REPO_ROOT / "04_Web_API" / "tests"

os.environ.setdefault("STAGE6_APP_DIR", str(WORKSPACE / "tools_out" / "stage8_app"))
RUN_LABEL = os.environ.get("AUT_RUN", "adhoc")
EVIDENCE_DIR = AUT_DIR / "evidence" / RUN_LABEL
OUTSIDE_DIR = WORKSPACE / "tools_out" / "stage8"

if str(STAGE6_TESTS) not in sys.path:
    sys.path.insert(0, str(STAGE6_TESTS))

if "stage8_s6" in sys.modules:
    s6 = sys.modules["stage8_s6"]
else:
    _spec = importlib.util.spec_from_file_location("stage8_s6", STAGE6_TESTS / "conftest.py")
    s6 = importlib.util.module_from_spec(_spec)
    sys.modules["stage8_s6"] = s6
    _spec.loader.exec_module(s6)

_PATTERNS = (
    (r"test_at_(\d{3})", "AT-{}"),
    (r"test_tc_api_(\d{3})", "TC-API-{}"),
    (r"test_tc_web_(\d{3})", "TC-WEB-{}"),
    (r"test_tc_sec_(\d{3})", "TC-SEC-{}"),
    (r"test_tc_wb_(\d{3})", "TC-WB-{}"),
    (r"test_oc_(\d{3})", "OC-{}"),
)


def tc_id(node_name):
    """Test-case ID from a test function name (parametrised suffix ignored)."""
    for pat, fmt in _PATTERNS:
        m = re.match(pat, node_name)
        if m:
            return fmt.format(m.group(1))
    return node_name


def retarget(module):
    """Point a loaded Stage 6-style conftest module at the Stage 8 evidence folders and IDs."""
    module.EVIDENCE_DIR = EVIDENCE_DIR
    module.OUTSIDE_DIR = OUTSIDE_DIR
    module._tc_id = tc_id


retarget(s6)
