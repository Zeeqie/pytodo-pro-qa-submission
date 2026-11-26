"""Runs only the Stage 6 guard (autouse fixture). No request is sent. Used by run_perf.py."""


def test_guard_passed():
    """The guard fixture ran before this test: copy owns the port, matches the baseline, fresh DB."""
