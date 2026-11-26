"""Guard-only pytest config for run_perf.py: reuses the Stage 6 guard through stage7_harness.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True

from stage7_harness import s6  # noqa: E402

stage6_guard = s6.stage6_guard
