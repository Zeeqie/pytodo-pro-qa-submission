"""Assumption A-5 smoke test TC-WEB-001. Runs first (file name); if it does not pass, web-login tests are reported Blocked (A-6).

Generated from the Stage 6 test design; one test function per automated test case,
named after its ID. Expected results come from the oracle (A-4: README -> STQA07 ->
RFC 9110), never from the app code. A failing test is a finding about the app;
expected values are never adjusted to the code.
"""
import pytest

from support import (PW, Checks, access_refused, body, d, dashboard_counts, internals_shown, is_json,
                     is_redirect, page_text, pre, redact_cookie, titles, visible_text, web_dashboard_counts)



@pytest.mark.web
@pytest.mark.api
@pytest.mark.smoke
def test_tc_web_001_one_session_cookie_from_the_web_login(client, log):
    """TC-WEB-001 (Smoke test (A-5 precondition)) - One session cookie from the web login authorises both a
    web page and an API call.

    Expected: Web login succeeds (no 4xx/5xx), / returns 200 and /api/tasks returns 200 with a JSON list
    (README.md:24 web login, README.md:29 API is session-cookie authenticated; assumption A-5). Runs
    first; if it fails, every test that logs in through the web form is reported Blocked (A-6).
    """
    c = Checks()
    pre(client("register").api_register("w001_u"), 201, "register w001_u")
    cl = client("w001")
    c.true(cl.web_login("w001_u").status_code < 400, "web login refused")
    c.status(cl.get("/"), 200, "web page after web login")
    r = cl.get("/api/tasks")
    c.status(r, 200, "API call with the web session cookie")
    c.true(isinstance(body(r), list), "API task list is not a JSON list")
    c.done()
