"""Shared helpers for the Stage 6 web/API tests.

The tests talk to the app only over HTTP. Nothing from ../pytodo-pro is
imported. Expected results live in the test docstrings and in the TestCases
sheet of PyTodo_QA_Master.xlsx; these helpers only send requests and compare.
"""
import html
import re
from datetime import date, timedelta
from urllib.parse import urlsplit

import pytest

# 11 characters: valid under both readings of the password rule (DEF-001).
PW = "Passw0rd123"

REDIRECT_CODES = (301, 302, 303, 307, 308)

# Markers of a traceback or debugger page (STQA07 s.16 "no sensitive data exposed").
INTERNALS = (
    "Traceback (most recent call last)",
    "Werkzeug Debugger",
    "__debugger__",
    'File "',
    "SECRET_KEY",
)


def d(offset):
    """Date relative to today as YYYY-MM-DD (README.md:34 format)."""
    return (date.today() + timedelta(days=offset)).isoformat()


def body(resp):
    """Parsed JSON body, or None when the body is not JSON."""
    try:
        return resp.json()
    except ValueError:
        return None


def is_json(resp):
    return "application/json" in resp.headers.get("Content-Type", "")


def titles(resp):
    """Set of task titles in a JSON list response (empty set if not a list)."""
    data = body(resp)
    if not isinstance(data, list):
        return set()
    return {t.get("title") for t in data if isinstance(t, dict)}


def page_text(resp):
    """HTML response text with entities decoded (e.g. &#39; -> ')."""
    return html.unescape(resp.text)


def visible_text(resp):
    """Page text without tags, whitespace collapsed."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page_text(resp))).strip()


def _escaped_forms(value):
    """A submitted value as it may appear in HTML: raw and with the usual entity escapes."""
    v = str(value)
    forms = {v, html.escape(v, quote=False), html.escape(v, quote=True),
             html.escape(v, quote=True).replace("&#x27;", "&#39;")}
    return sorted((f for f in forms if f), key=len, reverse=True)


def _text_without(page_html, submitted):
    """Visible text of a page after removing every submitted value (raw and escaped)."""
    raw = page_html
    for value in submitted:
        for form in _escaped_forms(value):
            raw = raw.replace(form, " ")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(raw))).strip()


def message_words(refused_html, fresh_html, submitted=()):
    """Decision G5 'error shown': words on the page after a refused submit that a fresh load of the
    same page does not show. Every value the test submitted (raw and HTML-escaped) is removed from
    both pages first, so a form that only echoes the input back does not count as a message."""
    submitted = [v for v in submitted if v not in (None, "")]
    return (set(_text_without(refused_html, submitted).split())
            - set(_text_without(fresh_html, submitted).split()))


def location_path(resp):
    return urlsplit(resp.headers.get("Location", "")).path


def is_redirect(resp):
    return resp.status_code in REDIRECT_CODES


def access_refused(resp):
    """Decision G2: access is refused = 401/403 or a redirect away from the page.

    Where the redirect goes is recorded by the tests, not judged (not documented).
    """
    return resp.status_code in (401, 403) or is_redirect(resp)


def internals_shown(resp):
    return [m for m in INTERNALS if m in resp.text]


def redact_cookie(header_value):
    """Keep cookie name and attributes (flags), hide the value."""
    if not header_value:
        return "(no Set-Cookie header)"
    parts = header_value.split(";")
    name, _, value = parts[0].partition("=")
    shown = "<empty>" if value.strip() == "" else "<redacted>"
    return ";".join([f"{name.strip()}={shown}"] + parts[1:])


def dashboard_counts(data):
    """Map the API dashboard object to the five README.md:27 counters by name."""
    out = {}
    if not isinstance(data, dict):
        return out
    for key, value in data.items():
        n = str(key).lower().replace("_", " ")
        if "total" in n:
            out["total"] = value
        elif "overdue" in n:
            out["overdue"] = value
        elif "soon" in n:
            out["due_soon"] = value
        elif "complet" in n:
            out["completed"] = value
        elif "open" in n:
            out["open"] = value
    return out


_WEB_LABELS = {
    "total": r"(\d+)\s+Total Tasks",
    "open": r"(\d+)\s+Open\b",
    "overdue": r"(\d+)\s+Overdue",
    "due_soon": r"(\d+)\s+Due Soon",
    "completed": r"(\d+)\s+Completed",
}


def web_dashboard_counts(resp):
    """Read the five counters from the visible text of the web dashboard."""
    text = visible_text(resp)
    out = {}
    for key, pattern in _WEB_LABELS.items():
        m = re.search(pattern, text)
        if m:
            out[key] = int(m.group(1))
    return out


def pre(resp, status, what):
    """Precondition (setup) step. If it did not work the test is reported BLOCKED (A-6), not failed.

    Use only for setup. Steps that are part of what a test case checks use Checks or assert.
    """
    allowed = (status,) if isinstance(status, int) else tuple(status)
    if resp.status_code not in allowed:
        pytest.skip(f"BLOCKED (A-6): precondition failed - {what}: expected "
                    f"{'/'.join(map(str, allowed))}, actual {resp.status_code}")
    return resp


class Checks:
    """Collect every mismatch of a multi-value test case, then fail once with all of them."""

    def __init__(self):
        self.problems = []

    def status(self, resp, allowed, what):
        allowed = (allowed,) if isinstance(allowed, int) else tuple(allowed)
        ok = resp.status_code in allowed
        if not ok:
            self.problems.append(f"{what}: expected status {'/'.join(map(str, allowed))}, "
                                 f"actual {resp.status_code}")
        return ok

    def no_5xx(self, resp, what):
        ok = resp.status_code < 500
        if not ok:
            self.problems.append(f"{what}: server error {resp.status_code} caused by client input "
                                 f"(A-4: 5xx = defect)")
        return ok

    def true(self, condition, message):
        if not condition:
            self.problems.append(message)
        return bool(condition)

    def done(self):
        assert not self.problems, "\n".join(self.problems)
