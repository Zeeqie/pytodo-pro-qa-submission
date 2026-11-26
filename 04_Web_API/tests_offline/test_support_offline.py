"""Offline self-tests of the Stage 6 helper functions (tests/support.py).

These are checks of the TEST CODE, not test cases of the app: they use hand-written
HTML strings and fake responses, send no request and need no running app. They are
kept outside tests/ so the Stage 6 guard (tests/conftest.py) does not apply to them.

Run: .venv/bin/python -B -m pytest 04_Web_API/tests_offline -q
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))

import support as s  # noqa: E402

FRESH_FORM = ("<h1>Create an account</h1><form><label>Username</label>"
              "<input name=username><label>Password</label><input type=password name=password></form>")


class FakeResponse:
    def __init__(self, status_code, headers=None, text=""):
        self.status_code = status_code
        self.headers = headers or {}
        self.text = text


def test_echoed_username_alone_is_not_a_message():
    """G5: a refused page that only echoes the submitted username back is NOT an error message."""
    refused = FRESH_FORM.replace("<input name=username>", "<input name=username value=\"w004 bad!\">") + "<p>w004 bad!</p>"
    assert s.message_words(refused, FRESH_FORM, ["w004 bad!", "Passw0rd123"]) == set()


def test_html_escaped_echo_is_not_a_message():
    """G5: the HTML-escaped form of a submitted value (e.g. Mum&#39;s) is removed as well."""
    refused = FRESH_FORM + "<p>Mum&#39;s &lt;b&gt;</p>"
    assert s.message_words(refused, FRESH_FORM, ["Mum's <b>"]) == set()


def test_real_error_text_is_a_message():
    """G5: text that is on the refused page but not on a fresh load counts as a message."""
    refused = FRESH_FORM.replace("<form>", "<p class=error>Password too short.</p><form>")
    assert s.message_words(refused, FRESH_FORM, ["w004_pw7", "Abcdefg"]) == {"too", "short."}  # "Password" is also a label on the fresh form


def test_echo_plus_error_counts_only_the_error():
    refused = FRESH_FORM.replace("<form>", "<p>Username w004 bad! is invalid</p><form>")
    assert s.message_words(refused, FRESH_FORM, ["w004 bad!"]) == {"is", "invalid"}  # "Username" is also a label on the fresh form


@pytest.mark.parametrize("status, headers, expected", [
    (401, {}, True), (403, {}, True), (302, {"Location": "/login"}, True),
    (303, {"Location": "/elsewhere"}, True), (200, {}, False), (404, {}, False),
])
def test_access_refused(status, headers, expected):
    """G2: refused = 401/403 or any redirect; the destination is not judged."""
    assert s.access_refused(FakeResponse(status, headers)) is expected


def test_dashboard_counts_by_meaning():
    data = {"total": 6, "open": 5, "overdue": 1, "due_soon": 2, "completed_this_week": 1}
    assert s.dashboard_counts(data) == {"total": 6, "open": 5, "overdue": 1, "due_soon": 2, "completed": 1}


def test_web_dashboard_counts_from_visible_text():
    page = ('<div class="stat-value">3</div><div class="stat-label">Total Tasks</div>'
            '<div class="stat-value">2</div><div class="stat-label">Open</div>'
            '<div class="stat-value">1</div><div class="stat-label">Overdue</div>'
            '<div class="stat-value">0</div><div class="stat-label">Due Soon</div>'
            '<div class="stat-value">1</div><div class="stat-label">Completed (last 7 days)</div>')
    assert s.web_dashboard_counts(FakeResponse(200, text=page)) == {
        "total": 3, "open": 2, "overdue": 1, "due_soon": 0, "completed": 1}


def test_redact_cookie_keeps_flags_hides_value():
    assert s.redact_cookie("session=eyJabc.def; HttpOnly; Path=/") == "session=<redacted>; HttpOnly; Path=/"
    assert s.redact_cookie("session=; Max-Age=0; Path=/").startswith("session=<empty>")


def test_internals_detected():
    assert s.internals_shown(FakeResponse(500, text="Traceback (most recent call last):"))
    assert not s.internals_shown(FakeResponse(404, text="<h1>Not Found</h1>"))


def test_pre_reports_blocked_not_failed():
    """A-6: a failed setup step is reported as skipped with BLOCKED, not as a failure."""
    with pytest.raises(pytest.skip.Exception, match="BLOCKED"):
        s.pre(FakeResponse(500), 201, "register")
