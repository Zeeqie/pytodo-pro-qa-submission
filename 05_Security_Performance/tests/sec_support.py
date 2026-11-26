"""Stage 7 helpers. Payloads are never written in test code: they come from payloads.json."""
import json
import os
from pathlib import Path

import pytest

PAYLOAD_FILE = Path(__file__).with_name("payloads.json")
GATED = ("P1", "P2", "P4", "P7")


def payloads(cls):
    """Approved payloads of one class, or skip.

    Two gates: the class list in payloads.json must be non-empty (supplied by the SQA lead),
    and SEC_PAYLOADS_APPROVED=1 must be set for the run (approval recorded in 03_Change_Log.md).
    """
    assert cls in GATED, cls
    data = json.loads(PAYLOAD_FILE.read_text(encoding="utf-8"))
    items = data.get(cls) or []
    if not items:
        pytest.skip(f"payloads pending SQA lead ({cls} list in payloads.json is empty)")
    if os.environ.get("SEC_PAYLOADS_APPROVED") != "1":
        pytest.skip(f"payloads pending SQA lead approval (SEC_PAYLOADS_APPROVED not set for {cls})")
    return items


def tamper_last_char(value):
    """P5: change the last character of the own cookie value (invalidates the signature)."""
    if not value:
        return "x"
    return value[:-1] + ("A" if value[-1] != "A" else "B")


def strip_signature(value):
    """P5: drop the part after the last '.' (the signature) of the own cookie value."""
    return value.rsplit(".", 1)[0] if value and "." in value else ""
