"""Stage 7 harness: reuse the Stage 6 guard, evidence log and HTTP client by import (no copy).

Loads 04_Web_API/tests/conftest.py as the module `stage6_conftest` and redirects only
what differs in Stage 7:
  - evidence goes to 05_Security_Performance/evidence/EV_<TC-SEC-### or OC-0##>_<date>_<a|b..>.log
  - raw debug pages go to <workspace>/tools_out/stage7/ (never into the repo)
  - the disposable copy defaults to <workspace>/tools_out/stage7_app (env STAGE6_APP_DIR overrides)
The guard itself is unchanged: local base URL, port owned by the copy, copy matches the
baseline, fresh database. It runs before the first test; --collect-only never runs it.
"""
import importlib.util
import os
import re
import sys
from pathlib import Path

STAGE7_DIR = Path(__file__).resolve().parent
REPO_ROOT = STAGE7_DIR.parent
WORKSPACE = REPO_ROOT.parent
STAGE6_TESTS = REPO_ROOT / "04_Web_API" / "tests"

os.environ.setdefault("STAGE6_APP_DIR", str(WORKSPACE / "tools_out" / "stage7_app"))
if str(STAGE6_TESTS) not in sys.path:
    sys.path.insert(0, str(STAGE6_TESTS))

_spec = importlib.util.spec_from_file_location("stage6_conftest", STAGE6_TESTS / "conftest.py")
s6 = importlib.util.module_from_spec(_spec)
sys.modules["stage6_conftest"] = s6
_spec.loader.exec_module(s6)

s6.EVIDENCE_DIR = STAGE7_DIR / "evidence"
s6.OUTSIDE_DIR = WORKSPACE / "tools_out" / "stage7"

# P7 (TC-SEC-013) probes app-file paths. If the app were vulnerable the response body would be the
# database bytes or the source, so its body is NEVER written anywhere: only status, headers (cookies
# redacted) and the byte count are logged. The session cookie is redacted for every test by the Stage 6
# ExchangeLog; this subclass only changes the body handling for the one file-probe test.
P7_TC = "TC-SEC-013"


class Stage7ExchangeLog(s6.ExchangeLog):
    def add(self, label, resp):
        if self.tc_id != P7_TC:
            return super().add(label, resp)
        self.count += 1
        req = resp.request
        self.lines.append(f"--- #{self.count} [{label}] {req.method} {req.url}")
        for k, v in req.headers.items():
            if k.lower() == "cookie":
                v = "<session cookie sent, value redacted>"
            self.lines.append(f"> {k}: {v}")
        self.lines.append(f"< status: {resp.status_code} {resp.reason}")
        for k, v in resp.headers.items():
            if k.lower() == "set-cookie":
                v = s6.redact_cookie(v)
            self.lines.append(f"< {k}: {v}")
        self.lines.append(f"< body: [P7 file-probe body not saved to the repo; "
                          f"{len(resp.content)} bytes, Content-Type {resp.headers.get('Content-Type', '')!r}]")


s6.ExchangeLog = Stage7ExchangeLog


def _tc_id(node_name):
    m = re.match(r"test_tc_sec_(\d{3})", node_name)
    if m:
        return f"TC-SEC-{m.group(1)}"
    m = re.match(r"test_oc_(\d{3})", node_name)
    return f"OC-{m.group(1)}" if m else node_name


s6._tc_id = _tc_id
