"""Stage 7 security tests: fixtures and guard come from the Stage 6 harness (imported, not copied).

See ../stage7_harness.py. Safety rules: 05_Security_Performance/02_Scope_and_Approach.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True

from stage7_harness import s6  # noqa: E402

stage6_guard = s6.stage6_guard
log = s6.log
client = s6.client
user = s6.user
web_user = s6.web_user
pytest_runtest_makereport = s6.pytest_runtest_makereport
