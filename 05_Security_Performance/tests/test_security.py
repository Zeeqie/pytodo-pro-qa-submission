"""Stage 7 automated security test cases TC-SEC-### (one function per TC ID).

Expected Results come from the oracle order README/REQ/NFR -> STQA08 (quoted, s.N) -> OWASP Top
Ten as named in STQA08 s.6; code is never the oracle. Expected Results are frozen (03_Change_Log.md).
Tests for payload classes P1, P2, P4, P7 read payloads.json and skip while it is empty.
Only own test users are used; the debugger console is never requested.
"""
import time

import pytest
from support import PW, Checks, access_refused, body, internals_shown, page_text, pre, titles

from sec_support import payloads, strip_signature, tamper_last_char

pytestmark = pytest.mark.security


# ----------------------------------------------------------------------------- Spoofing

@pytest.mark.stride_s
def test_tc_sec_001_wrong_passwords_are_refused(client, user, log):
    """TC-SEC-001 (STRIDE-S / error guessing) - Ten wrong passwords for one own account are all refused.

    Expected: each of the 10 wrong-password logins returns 401 and gives no session (GET /api/tasks
    with that client → 401) (REQ-05 'wrong credentials are rejected'; STQA08 s.11 'Authentication
    flaws – weak passwords, credential stuffing'). Recorded only (OC-007), no documented lockout/
    rate-limit rule: status and time of each attempt and whether the correct password still works
    afterwards (STQA08 s.8 STRIDE mitigations - Spoofing 'Secure authentication protocols', Denial
    of Service 'Rate limiting').
    """
    pre(client("register s001_u").api_register("s001_u"), 201, "register s001_u")
    chk = Checks()
    for i in range(10):
        c = client(f"attempt {i + 1}")
        t0 = time.monotonic()
        r = c.api_login("s001_u", f"Wrong{i:02d}pass")
        log.observe(f"attempt {i + 1}: status {r.status_code}, {1000 * (time.monotonic() - t0):.0f} ms")
        chk.status(r, 401, f"wrong password attempt {i + 1}")
        chk.status(c.get("/api/tasks"), 401, f"no session after attempt {i + 1}")
    ok = client("correct password").api_login("s001_u", PW)
    log.observe(f"correct password after 10 failures: status {ok.status_code} (OC-007)")
    chk.done()


@pytest.mark.stride_s
def test_tc_sec_002_saved_cookie_after_logout(client, user):
    """TC-SEC-002 (STRIDE-S / session replay, P5) - A session cookie saved before logout no longer works.

    Expected: after GET /logout, re-sending the cookie value saved before logout gives no access:
    GET /api/tasks → 401 (REQ-06 'log out … ends the session'; REQ-07; STQA08 s.8 Spoofing example
    'Session hijacking', mitigation 'Token validation'). Lead L39.
    """
    c = user("s002_u")
    pre(c.get("/api/tasks"), 200, "logged in")
    saved = c.cookies.get("session")
    if not saved:
        pytest.skip("BLOCKED (A-6): precondition failed - no session cookie after login")
    c.get("/logout")
    chk = Checks()
    chk.status(c.get("/api/tasks"), 401, "same client after logout")
    replay = client("replay of saved cookie")
    chk.status(replay.get("/api/tasks", cookies={"session": saved}), 401, "saved pre-logout cookie re-sent")
    chk.done()


# ----------------------------------------------------------------------------- Tampering

@pytest.mark.stride_t
@pytest.mark.payload_gated
def test_tc_sec_003_search_syntax_probes(user, web_user):
    """TC-SEC-003 (STRIDE-T / error guessing, P1) - Approved P1 probes in the search text are handled safely.

    Expected: for every approved P1 payload, GET /api/tasks?q= and GET /?q= return 200 with only the
    user's own tasks whose title contains the text (README.md:25, 33; REQ-15), never 5xx (A-4) and
    never a database error (STQA08 s.11 'Injection flaws – SQL injection … attacks occur when untrusted
    data is interpreted as code'; OWASP 'Injection', STQA08 s.6). Lead L5; DEF-022.
    """
    items = payloads("P1")
    c = web_user("s003_u")
    c.create_task(title="s003 plain task")
    chk = Checks()
    for p in items:
        api = c.get("/api/tasks", params={"q": p, "per_page": 100})
        if chk.no_5xx(api, f"API search {p!r}") and chk.status(api, 200, f"API search {p!r}"):
            chk.true(all(p in t for t in titles(api)), f"API search {p!r}: a title without the text was returned")
        web = c.get("/", params={"q": p})
        chk.no_5xx(web, f"web search {p!r}")
        chk.status(web, 200, f"web search {p!r}")
    chk.done()


@pytest.mark.stride_t
@pytest.mark.payload_gated
def test_tc_sec_004_search_condition_stays_own_data(user):
    """TC-SEC-004 (STRIDE-T / error guessing, P2) - An approved P2 payload cannot widen the search.

    Expected: user A's API search with each approved P2 payload returns no task of user B (REQ-08) and
    no task whose title does not contain the search text (REQ-15); never 5xx (A-4) (STQA08 s.11
    'Injection flaws'; OWASP 'Injection', 'Broken access control', STQA08 s.6). Lead L5; DEF-022.
    """
    items = payloads("P2")
    a, b = user("s004_a"), user("s004_b")
    a.create_task(title="s004 A task")
    b.create_task(title="s004 B task")
    chk = Checks()
    for p in items:
        r = a.get("/api/tasks", params={"q": p, "per_page": 100})
        chk.no_5xx(r, f"search {p!r}")
        chk.true("s004 B task" not in titles(r), f"search {p!r}: user B's task returned to user A")
        chk.true(all(p in t for t in titles(r)), f"search {p!r}: a title without the text was returned")
    chk.done()


@pytest.mark.stride_t
def test_tc_sec_005_altered_cookie_is_rejected(client, user):
    """TC-SEC-005 (STRIDE-T / error guessing, P5) - An altered own session cookie gives no access.

    Expected: own cookie with its last character changed, with the signature removed, and empty →
    GET /api/tasks 401 and GET / refused (redirect to login) (REQ-07; STQA08 s.8 Tampering example
    'Manipulating cookies', mitigation 'Hashing and integrity checks').
    """
    c = user("s005_u")
    pre(c.get("/api/tasks"), 200, "logged in")
    own = c.cookies.get("session")
    if not own:
        pytest.skip("BLOCKED (A-6): precondition failed - no session cookie after login")
    chk = Checks()
    for label, value in (("last char changed", tamper_last_char(own)),
                         ("signature removed", strip_signature(own)), ("empty", "")):
        t = client(f"cookie {label}")
        chk.status(t.get("/api/tasks", cookies={"session": value}), 401, f"API with cookie {label}")
        chk.true(access_refused(t.get("/", cookies={"session": value})), f"web / with cookie {label} not refused")
    chk.done()


@pytest.mark.stride_t
@pytest.mark.payload_gated
def test_tc_sec_007_title_markup_shown_as_text(web_user):
    """TC-SEC-007 (STRIDE-T / error guessing, P4) - An approved inert P4 marker in a title is shown as text.

    Expected: for each approved P4 title, the task list HTML contains the title HTML-escaped and not
    as raw markup (REQ-09 title shown as entered; Stage 3 DEF-005 Expected Result; NFR-01 'injection';
    OWASP 'Injection', STQA08 s.6). Lead L7; DEF-005.
    """
    import html
    items = payloads("P4")
    c = web_user("s007_u")
    chk = Checks()
    for p in items:
        c.create_task(title=p)
        page = c.get("/")
        chk.status(page, 200, "task list")
        chk.true(p not in page.text, f"title {p!r} appears as raw markup in the page")
        chk.true(html.escape(p, quote=False) in page.text or html.escape(p) in page.text,
                 f"title {p!r} not shown escaped")
    chk.done()


# ----------------------------------------------------------------------------- Information disclosure

@pytest.mark.stride_i
def test_tc_sec_010_error_response_exposes_no_internals(user):
    """TC-SEC-010 (STRIDE-I / error guessing) - An error response shows no traceback, source or debugger.

    Expected: the response to a malformed JSON body (POST /api/tasks with a JSON list, DEF-021) shows
    no traceback, source lines, file paths or debugger (STQA08 s.11 'Configuration errors – … debug mode
    enabled'; OWASP 'Security misconfiguration', 'Sensitive data exposure', STQA08 s.6). The debugger
    console is never requested. DEF-018; lead L13.
    """
    c = user("s010_u")
    r = c.post("/api/tasks", json=["s010"])
    shown = internals_shown(r)
    assert not shown, f"status {r.status_code}: internals shown {shown}"


@pytest.mark.stride_i
def test_tc_sec_011_categories_need_login(client):
    """TC-SEC-011 (STRIDE-I / EP) - GET /api/categories without a session is refused.

    Expected: 401 (README.md:29 'session-cookie authenticated except register/login'; REQ-07; OWASP
    'Broken access control', STQA08 s.6). Lead L4; risk R-14.
    """
    r = client("logged out").get("/api/categories")
    assert r.status_code == 401, f"expected 401, actual {r.status_code}"


@pytest.mark.stride_i
def test_tc_sec_012_other_users_task_not_readable(user, web_user):
    """TC-SEC-012 (STRIDE-I / EP) - User B cannot read user A's task.

    Expected: B's GET /api/tasks/<A's id> returns 404 or 403 without A's data; B's GET
    /tasks/<A's id>/edit does not show A's title; A's task is not in B's list (REQ-08; OWASP 'Broken
    access control' – 'Users access resources beyond their permissions', STQA08 s.6, s.11). Lead L36.
    """
    a = user("s012_a")
    task = a.create_task(title="s012 A private")
    b = web_user("s012_b")
    chk = Checks()
    r = b.get(f"/api/tasks/{task['id']}")
    chk.status(r, (403, 404), "B reads A's task via API")
    chk.true("s012 A private" not in r.text, "A's title in B's API response")
    e = b.get(f"/tasks/{task['id']}/edit")
    chk.true("s012 A private" not in page_text(e), "A's title on B's edit page")
    chk.true("s012 A private" not in titles(b.get("/api/tasks", params={"per_page": 100})), "A's task in B's list")
    chk.done()


@pytest.mark.stride_i
@pytest.mark.payload_gated
def test_tc_sec_013_no_db_or_source_over_http(client, user):
    """TC-SEC-013 (STRIDE-I / error guessing, P7) - The approved P7 paths do not serve the DB or source.

    Expected: each approved P7 path (max 5, read-only GET) returns 404 for a logged-out and a
    logged-in client, never file contents (NFR-01; OWASP 'Sensitive data exposure', STQA08 s.6;
    STQA08 s.11 'Data exposure').
    """
    items = payloads("P7")[:5]
    anon, c = client("logged out"), user("s013_u")
    chk = Checks()
    for path in items:
        chk.status(anon.get(path), 404, f"logged out GET {path}")
        chk.status(c.get(path), 404, f"logged in GET {path}")
    chk.done()


# ----------------------------------------------------------------------------- Denial of service

@pytest.mark.stride_d
def test_tc_sec_015_own_pages_stay_available_after_bad_date(user):
    """TC-SEC-015 (STRIDE-D / error guessing) - One bad due date does not make the user's pages unavailable.

    Expected: after one API create with due_date '31/12/2026' (not YYYY-MM-DD, README.md:34), five
    later GET /api/tasks and GET /api/dashboard requests, 1 s apart, return 200 (STQA08 s.4
    'Availability: Guaranteeing that the system and data are available to authorized users when
    needed'; A-4). DEF-017 (availability re-rating).
    """
    c = user("s015_u")
    c.create_task(title="s015 good")
    c.post("/api/tasks", json={"title": "s015 bad date", "due_date": "31/12/2026"})
    chk = Checks()
    for i in range(5):
        chk.status(c.get("/api/tasks"), 200, f"list, check {i + 1}")
        chk.status(c.get("/api/dashboard"), 200, f"dashboard, check {i + 1}")
        time.sleep(1)
    chk.done()


@pytest.mark.stride_d
def test_tc_sec_016_large_body_no_server_error(user, log):
    """TC-SEC-016 (STRIDE-D / BVA) - A 100 KB and a 1 MB task title cause no server error.

    Expected: each request (one attempt per size) gets a non-5xx answer (A-4), and the next GET
    /api/tasks?per_page=1 returns 200 (STQA08 s.8 Denial of Service 'Resource exhaustion'; s.4
    'Availability'). Recorded: status of each oversized request (stored or refused).
    """
    c = user("s016_u")
    chk = Checks()
    for label, size in (("100 KB", 100 * 1024), ("1 MB", 1024 * 1024)):
        t0 = time.monotonic()
        r = c.post("/api/tasks", json={"title": "s" * size})
        log.observe(f"{label} title: status {r.status_code}, {1000 * (time.monotonic() - t0):.0f} ms")
        chk.no_5xx(r, f"{label} title")
        chk.status(c.get("/api/tasks", params={"per_page": 1}), 200, f"list after {label}")
    chk.done()


# ----------------------------------------------------------------------------- Elevation of privilege

@pytest.mark.stride_e
def test_tc_sec_017_api_delete_of_other_users_task(user):
    """TC-SEC-017 (STRIDE-E / EP) - User B cannot delete user A's task through the API.

    Expected: B's DELETE /api/tasks/<A's id> returns 404 or 403 and A's task still exists unchanged
    (A's GET → 200, same title) (REQ-08; REQ-14 'a user can delete a task' = own task; OWASP 'Broken
    access control', STQA08 s.6, s.11). Lead L6; risk R-02.
    """
    a, b = user("s017_a"), user("s017_b")
    task = a.create_task(title="s017 A keep")
    chk = Checks()
    chk.status(b.delete(f"/api/tasks/{task['id']}"), (403, 404), "B deletes A's task")
    after = a.task(task["id"])
    if chk.status(after, 200, "A reads own task after B's delete"):
        chk.true((body(after) or {}).get("title") == "s017 A keep", "A's task changed")
    chk.done()


@pytest.mark.stride_e
def test_tc_sec_018_other_users_task_not_changeable(user, web_user):
    """TC-SEC-018 (STRIDE-E / EP) - User B cannot change user A's task by API update or web edit/toggle/delete.

    Expected: B's PUT /api/tasks/<id> returns 404 or 403; B's POST /tasks/<id>/edit, /toggle and
    /delete change nothing; afterwards A's task exists with the same title and done=false (REQ-08;
    OWASP 'Broken access control', STQA08 s.6, s.11). Lead L36.
    """
    a = user("s018_a")
    task = a.create_task(title="s018 A keep")
    b = web_user("s018_b")
    chk = Checks()
    chk.status(b.put(f"/api/tasks/{task['id']}", json={"title": "s018 changed by B"}), (403, 404), "B API update")
    b.post(f"/tasks/{task['id']}/edit", data={"title": "s018 changed by B (web)"})
    b.post(f"/tasks/{task['id']}/toggle")
    b.post(f"/tasks/{task['id']}/delete")
    after = a.task(task["id"])
    if chk.status(after, 200, "A reads own task afterwards"):
        data = body(after) or {}
        chk.true(data.get("title") == "s018 A keep", f"title changed to {data.get('title')!r}")
        chk.true(data.get("done") is False, f"done changed to {data.get('done')!r}")
    chk.done()
