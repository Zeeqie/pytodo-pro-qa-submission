"""Client-server validation: server halves of browser/server pairs (TC-WEB-004..011) and UI-vs-API comparisons (TC-API-042..046).

Generated from the Stage 6 test design; one test function per automated test case,
named after its ID. Expected results come from the oracle (A-4: README -> STQA07 ->
RFC 9110), never from the app code. A failing test is a finding about the app;
expected values are never adjusted to the code.
"""
import pytest

from support import (PW, Checks, access_refused, body, d, dashboard_counts, internals_shown, is_json,
                     is_redirect, page_text, pre, redact_cookie, titles, visible_text, web_dashboard_counts)



@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_004_registration_form_data_that_the_browser_would(client, log):
    """TC-WEB-004 (Client-server validation (EP, invalid)) - Registration form data that the browser would
    block or that breaks the username rule is refused by the server when sent directly.

    Expected: Each request is refused: data not saved and an error message shown (decision G5; STQA07
    s.16 'Form Validation Testing … server-side validation', 'proper error messages'); the status code
    (200 or 400) and any redirect target are recorded only (L34). The account is not created (API login
    as that name returns 401, STQA07 s.13); no 5xx (A-4). The server enforces the username rule itself
    (REQ-02, /register UI hint '(3-20 chars, letters/numbers/underscore)', Stage 3 TC-BB-002..008; STQA07 s.8 'client-side validation can be bypassed', s.10 'Validate at
    server level').

    Trace: REQ-01, REQ-02; leads L34
    """
    c = Checks()
    for what, form, name in [
        ("username missing", {"password": PW}, None),
        ("2-character username", {"username": "cd", "password": PW}, "cd"),
        ("invalid characters", {"username": "w004 bad!", "password": PW}, "w004 bad!"),
        ("password missing", {"username": "w004_nopw"}, "w004_nopw"),
    ]:
        cl = client(what)
        r = cl.post("/register", data=form)
        c.no_5xx(r, what)
        log.observe(f"{what}: status {r.status_code}, Location {r.headers.get('Location')!r} (G5/L34, recorded)")
        c.true(cl.message_added(r, form.values()), f"{what}: no error message shown")
        if name:
            c.status(client("login check").api_login(name), 401, f"{what}: account {name!r} must not exist")
    c.done()


@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_005_the_registration_form_route_applies_the_minimum(client, log):
    """TC-WEB-005 (BVA (password 7/8/9); Client-server validation (web form channel)) - The registration
    form route applies the minimum password length of 8 at its boundary (7/8/9) when sent directly.

    Expected: 7 → refused: data not saved and an error message shown (decision G5; STQA07 s.16 'Form
    Validation Testing … server-side validation', 'proper error messages'); the status code (200 or 400)
    and any redirect target are recorded only (L34), API login 401. 8 and 9 → account created, API login
    200 (REQ-03, /register UI hint '(min 8 characters)', Stage 3 TC-BB-010..012; STQA07 s.13). No 5xx (A-4). Same boundary
    through the API: TC-API-014; browser half: TC-WEB-002 (pair for DEF-001).

    Trace: REQ-03; leads L2; related DEF-001
    """
    c = Checks()
    for name, pw, valid in [("w005_pw7", "Abcdefg", False), ("w005_pw8", "Abcdefgh", True), ("w005_pw9", "Abcdefghi", True)]:
        cl = client(name)
        r = cl.post("/register", data={"username": name, "password": pw})
        c.no_5xx(r, f"password length {len(pw)}")
        login = client("login check").api_login(name, pw)
        if valid:
            c.status(login, 200, f"password length {len(pw)}: API login")
        else:
            c.status(login, 401, f"password length {len(pw)}: account must not exist")
            c.true(cl.message_added(r, (name, pw)), f"password length {len(pw)}: no error message shown")
    c.done()


@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_006_a_task_without_a_title_sent_directly(web_user, log):
    """TC-WEB-006 (Client-server validation (EP, missing title)) - A task without a title, sent directly to
    the create form route, is refused by the server.

    Expected: Both requests are refused: data not saved and an error message shown (decision G5; STQA07
    s.16 'Form Validation Testing … server-side validation', 'proper error messages'); the status code
    (200 or 400) and any redirect target are recorded only (L34); the task count is unchanged; no 5xx
    (A-4). Title is required: API create refuses a blank title (TC-API-028), so web create, web edit and
    API update must refuse it too (STQA07 s.10 'Maintain consistent validation rules', primary source,
    decision G6); REQ-10 and DEF-003 are secondary. The server must check the title itself because
    browser checks can be bypassed (STQA07 s.8, s.10 'Never trust client input').

    Trace: REQ-10; leads L10; related DEF-003
    """
    c = Checks()
    wc = web_user("w006_u")
    before = len(wc.tasks())
    for what, form in [
        ("title field missing", {"description": "w006 a", "category_id": "", "due_date": ""}),
        ("empty title", {"title": "", "description": "w006 b", "category_id": "", "due_date": ""}),
    ]:
        r = wc.post("/tasks/new", data=form)
        c.no_5xx(r, what)
        c.true(wc.message_added(r, form.values()), f"{what}: no error message shown")
    lst = wc.get("/api/tasks", params={"per_page": 100})
    if c.status(lst, 200, "task list after the requests"):
        c.true(len(body(lst)) == before, f"task count changed from {before} to {len(body(lst))}: a task without title was stored")
    c.done()


@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_007_a_due_date_in_a_wrong_format(web_user, log):
    """TC-WEB-007 (Client-server validation (EP, invalid date)) - A due date in a wrong format, sent
    directly to the create form route, is refused and does not break later pages.

    Expected: The task is refused: data not saved and an error message shown (decision G5; STQA07 s.16
    'Form Validation Testing … server-side validation', 'proper error messages'); the status code (200
    or 400) and any redirect target are recorded only (L34); it is not in the list; the API list, web
    list and dashboard still return 200 (STQA07 s.16 'graceful failure'); no 5xx at any step (A-4). Due
    dates use YYYY-MM-DD (README.md:34; REQ-11) and must be real dates; the server validates because
    browser checks can be bypassed (STQA07 s.8, s.10).

    Trace: REQ-11; leads L11
    """
    c = Checks()
    for i, value in enumerate(["31/12/2026", "2026-02-29", "next week"], start=1):
        wc = web_user(f"w007_{i}")
        title = f"w007 {i}"
        r = wc.post("/tasks/new", data={"title": title, "description": "", "category_id": "", "due_date": value})
        c.no_5xx(r, f"create with due_date {value!r}")
        c.true(wc.message_added(r, (title, value)), f"due_date {value!r}: no error message shown")
        lst = wc.get("/api/tasks", params={"per_page": 100})
        c.no_5xx(lst, f"API task list after {value!r}")
        c.status(lst, 200, f"API task list after {value!r}")
        c.true(title not in titles(lst), f"task with due_date {value!r} was stored")
        c.status(wc.get("/"), 200, f"web task list after {value!r}")
        c.status(wc.get("/dashboard"), 200, f"dashboard after {value!r}")
    c.done()


@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_008_a_category_id_that_is_not_one(web_user, log):
    """TC-WEB-008 (Client-server validation (EP, unknown category)) - A category id that is not one of the
    seeded categories, sent directly to the create form route, is refused.

    Expected: The task is refused: data not saved and an error message shown (decision G5; STQA07 s.16
    'Form Validation Testing … server-side validation', 'proper error messages'); the status code (200
    or 400) and any redirect target are recorded only (L34); it is not in the list; no 5xx (A-4); the
    list still loads (200). Categories are the four seeded ones (README.md:42; REQ-18); the server
    enforces this business rule (STQA07 s.9 'Business rule enforcement', 'Database constraint
    validation').

    Trace: REQ-09, REQ-18; leads L12
    """
    c = Checks()
    wc = web_user("w008_u")
    for value in ["999", "abc"]:
        title = f"w008 {value}"
        r = wc.post("/tasks/new", data={"title": title, "description": "", "category_id": value, "due_date": ""})
        c.no_5xx(r, f"create with category_id {value!r}")
        c.true(wc.message_added(r, (title, value)), f"category_id {value!r}: no error message shown")
        lst = wc.get("/api/tasks", params={"per_page": 100})
        c.status(lst, 200, f"API task list after category_id {value!r}")
        c.true(title not in titles(lst), f"task with category_id {value!r} was stored")
    c.status(wc.get("/"), 200, "web task list at the end")
    c.done()


@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_009_editing_a_task_with_a_badly_formatted(web_user, log):
    """TC-WEB-009 (Client-server validation (EP, invalid date on edit)) - Editing a task with a badly
    formatted due date through the edit form route is refused and keeps the saved date.

    Expected: The change is refused: data not saved and an error message shown (decision G5; STQA07 s.16
    'Form Validation Testing … server-side validation', 'proper error messages'); the status code (200
    or 400) and any redirect target are recorded only (L34); the task keeps due date D+4 (GET 200 with
    the old date); the list still loads (200); no 5xx (A-4). Due date format YYYY-MM-DD (README.md:34;
    REQ-11); server-side validation is mandatory (STQA07 s.9, s.10).

    Trace: REQ-11, REQ-12; leads L11
    """
    c = Checks()
    wc = web_user("w009_u")
    t = wc.create_task(title="w009 task", due_date=d(4))
    r = wc.post(f"/tasks/{t['id']}/edit", data={"title": "w009 task", "description": "", "category_id": "", "due_date": "31/12/2026"})
    c.no_5xx(r, "edit with due_date 31/12/2026")
    c.true(wc.message_added(r, ("w009 task", "31/12/2026")), "no error message shown")
    g = wc.task(t["id"])
    if c.status(g, 200, "read the task after the edit"):
        c.true(body(g).get("due_date") == d(4), f"due date changed to {body(g).get('due_date')!r}")
    c.status(wc.get("/"), 200, "web task list after the edit")
    c.done()


@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_010_an_edit_form_post_without_a_title(web_user, log):
    """TC-WEB-010 (Client-server validation (EP, missing title on edit)) - An edit form POST without a
    title field is refused and keeps the original title.

    Expected: The change is refused: data not saved and an error message shown (decision G5; STQA07 s.16
    'Form Validation Testing … server-side validation', 'proper error messages'); the status code (200
    or 400) and any redirect target are recorded only (L34); the title stays 'w010 original'; no 5xx
    (A-4). Title is required: API create refuses a blank title (TC-API-028), so web create, web edit and
    API update must refuse it too (STQA07 s.10 'Maintain consistent validation rules', primary source,
    decision G6); REQ-10 and DEF-003 are secondary.

    Trace: REQ-10, REQ-12; leads L10; related DEF-003
    """
    c = Checks()
    wc = web_user("w010_u")
    t = wc.create_task(title="w010 original")
    r = wc.post(f"/tasks/{t['id']}/edit", data={"description": "x", "category_id": "", "due_date": ""})
    c.no_5xx(r, "edit without title field")
    c.true(wc.message_added(r, ("x",)), "no error message shown")
    g = wc.task(t["id"])
    if c.status(g, 200, "read the task after the edit"):
        c.true(body(g).get("title") == "w010 original", f"title changed to {body(g).get('title')!r}")
    c.done()


@pytest.mark.web
@pytest.mark.client_server
def test_tc_web_011_login_form_posts_with_missing_or_empty(client, log):
    """TC-WEB-011 (Client-server validation (EP, missing fields)) - Login form posts with missing or empty
    fields are refused and create no session.

    Expected: Each login is refused: no session exists afterwards (GET /api/tasks returns 401; REQ-05;
    README.md:29; STQA07 s.13) and an error message is shown (decision G5; STQA07 s.16 'proper error
    messages'); no 5xx (A-4). Status codes are recorded only.
    """
    c = Checks()
    pre(client("register").api_register("w011_u"), 201, "register w011_u")
    for what, form in [("both missing", {}), ("password missing", {"username": "w011_u"}),
                       ("username missing", {"password": PW}), ("both empty", {"username": "", "password": ""})]:
        cl = client(what)
        r = cl.post("/login", data=form)
        c.no_5xx(r, what)
        c.true(cl.message_added(r, form.values()), f"{what}: no error message shown")
        c.status(cl.get("/api/tasks"), 401, f"{what}: session check")
    c.done()


@pytest.mark.api
@pytest.mark.web
@pytest.mark.client_server
def test_tc_api_042_a_whitespace_only_title_is_refused_the(web_user, log):
    """TC-API-042 (Client-server validation (UI vs API comparison)) - A whitespace-only title is refused
    the same way by web create, API create and API update.

    Expected: All three channels refuse the blank title (API: 400): no task with a blank title exists
    and 'a042 keep' keeps its title; no 5xx. Title is required: API create refuses a blank title (TC-
    API-028), so web create, web edit and API update must refuse it too (STQA07 s.10 'Maintain
    consistent validation rules', primary source, decision G6); REQ-10 and DEF-003 are secondary.

    Trace: REQ-10; leads L10; related DEF-003
    """
    c = Checks()
    wc = web_user("a042_u")
    keep = wc.create_task(title="a042 keep")
    r_web = wc.post("/tasks/new", data={"title": "   ", "description": "", "category_id": "", "due_date": ""})
    c.no_5xx(r_web, "web create")
    log.observe(f"web create with blank title -> {r_web.status_code}")
    c.status(wc.post("/api/tasks", json={"title": "   "}), 400, "API create")
    c.status(wc.put(f"/api/tasks/{keep['id']}", json={"title": "   "}), 400, "API update")
    lst = wc.get("/api/tasks", params={"per_page": 100})
    if c.status(lst, 200, "list after the requests"):
        blank = [t for t in body(lst) if not str(t.get("title") or "").strip()]
        c.true(not blank, f"{len(blank)} task(s) with a blank title stored")
    c.true((body(wc.task(keep["id"])) or {}).get("title") == "a042 keep", "API update blanked the title of 'a042 keep'")
    c.done()


@pytest.mark.api
@pytest.mark.web
@pytest.mark.client_server
def test_tc_api_043_the_same_description_sent_through_the_web(web_user, log):
    """TC-API-043 (Client-server validation (UI vs API comparison)) - The same description sent through the
    web form and the API is stored the same way.

    Expected: Both stored descriptions are identical (STQA07 s.10 'Maintain consistent validation
    rules', 'Use centralized validation logic'). Whether spaces are trimmed is not documented; only
    consistency is judged.
    """
    c = Checks()
    wc = web_user("a043_u")
    text = "  padded text  "
    c.no_5xx(wc.post("/tasks/new", data={"title": "a043 web", "description": text, "category_id": "", "due_date": ""}), "web create")
    c.status(wc.post("/api/tasks", json={"title": "a043 api", "description": text}), 201, "API create")
    lst = wc.get("/api/tasks", params={"per_page": 100})
    if c.status(lst, 200, "list"):
        stored = {t.get("title"): t.get("description") for t in body(lst)}
        log.observe(f"stored descriptions: {stored}")
        c.true(stored.get("a043 web") == stored.get("a043 api"), f"web stored {stored.get('a043 web')!r}, API stored {stored.get('a043 api')!r}")
    c.done()


@pytest.mark.api
@pytest.mark.web
@pytest.mark.client_server
def test_tc_api_044_titles_containing_an_apostrophe_are_stored_and(web_user, log):
    """TC-API-044 (EP (apostrophe text); Client-server validation (UI vs API comparison)) - Titles
    containing an apostrophe are stored and shown exactly through both channels.

    Expected: Both are created (API 201), the API returns both titles exactly, and the task list shows
    both exactly (README.md:25, 26, 34; REQ-09; decision Q7: normal apostrophe text is Stage 6).

    Trace: REQ-09; leads L5
    """
    c = Checks()
    wc = web_user("a044_u")
    c.no_5xx(wc.post("/tasks/new", data={"title": "Mum's birthday (web)", "description": "", "category_id": "", "due_date": ""}), "web create")
    c.status(wc.post("/api/tasks", json={"title": "Mum's birthday (api)"}), 201, "API create")
    lst = wc.get("/api/tasks", params={"per_page": 100})
    c.status(lst, 200, "API list")
    page = wc.get("/")
    c.status(page, 200, "web list")
    for title in ("Mum's birthday (web)", "Mum's birthday (api)"):
        c.true(title in titles(lst), f"{title!r} not stored exactly: {sorted(titles(lst))}")
        c.true(title in page_text(page), f"{title!r} not shown on the task list")
    c.done()


@pytest.mark.api
@pytest.mark.web
@pytest.mark.client_server
def test_tc_api_045_searching_for_text_with_an_apostrophe_works(web_user, log):
    """TC-API-045 (EP (apostrophe text); Client-server validation (UI vs API comparison)) - Searching for
    text with an apostrophe works the same on the web list and in the API.

    Expected: Mum's: both return 200 and show only "Mum's birthday"; O'Brien: both return 200 with no
    task (README.md:25, 33; REQ-15; decision Q7). No 5xx (A-4). Injection-style payloads are Stage 7.

    Trace: REQ-15; leads L5
    """
    c = Checks()
    wc = web_user("a045_u")
    for t in ("Mum's birthday", "Dad's car", "Plain task"):
        wc.create_task(title=t)
    for q, expected in [("Mum's", {"Mum's birthday"}), ("O'Brien", set())]:
        web = wc.get("/", params={"q": q})
        c.no_5xx(web, f"web search {q}")
        if c.status(web, 200, f"web search {q}"):
            shown = {t for t in ("Mum's birthday", "Dad's car", "Plain task") if t in page_text(web)}
            c.true(shown == expected, f"web search {q}: shows {sorted(shown)}")
        api = wc.get("/api/tasks", params={"q": q, "per_page": 100})
        c.no_5xx(api, f"API search {q}")
        if c.status(api, 200, f"API search {q}"):
            c.true(titles(api) == expected, f"API search {q}: returns {sorted(titles(api))}")
    c.done()


@pytest.mark.api
@pytest.mark.web
@pytest.mark.client_server
def test_tc_api_046_the_web_dashboard_and_the_api_dashboard(web_user, log):
    """TC-API-046 (Client-server validation (UI vs API comparison)) - The web dashboard and the API
    dashboard show the same counters for the same tasks.

    Expected: Both show the same five values (README.md:27 and 38 describe the same counters; STQA07
    s.10 consistency); expected values total 5, open 4, overdue 1, due soon 1, completed 1
    (README.md:47).
    """
    c = Checks()
    wc = web_user("a046_u")
    for title, due in [("a046 overdue", d(-3)), ("a046 soon", d(1)), ("a046 upcoming", d(6)), ("a046 nodate", None)]:
        wc.create_task(title=title, due_date=due)
    wc.set_done(wc.create_task(title="a046 done", due_date=d(4))["id"])
    ra, rw = wc.get("/api/dashboard"), wc.get("/dashboard")
    c.status(ra, 200, "API dashboard")
    c.status(rw, 200, "web dashboard")
    api, web = dashboard_counts(body(ra)), web_dashboard_counts(rw)
    c.true(api == web, f"API {api} differs from web {web}")
    expected = {"total": 5, "open": 4, "overdue": 1, "due_soon": 1, "completed": 1}
    c.true(api == expected, f"API counters {api}, expected {expected}")
    c.done()
