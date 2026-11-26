"""Functional API tests (valid, invalid, missing, wrong-type and edge inputs), TC-API-012..041.

Generated from the Stage 6 test design; one test function per automated test case,
named after its ID. Expected results come from the oracle (A-4: README -> STQA07 ->
RFC 9110), never from the app code. A failing test is a finding about the app;
expected values are never adjusted to the code.
"""
import pytest

from support import (PW, Checks, access_refused, body, d, dashboard_counts, internals_shown, is_json,
                     is_redirect, page_text, pre, redact_cookie, titles, visible_text, web_dashboard_counts)



@pytest.mark.api
def test_tc_api_012_api_registration_applies_the_3_20_character(client, log):
    """TC-API-012 (BVA (username length)) - API registration applies the 3-20 character username rule at
    its boundaries.

    Expected: 2 → 400, 3 → 201, 20 → 201, 21 → 400 (STQA07 s.13 201/400); refused names cannot log in
    (401); no 5xx (A-4). Source of the 3-20 limit (non-code): REQ-02 (Requirements sheet, source type
    'Documented (spec)'); the hint shown to users on /register '(3-20 chars,
    letters/numbers/underscore)'; Stage 3 TC-BB-002..007 (same boundaries through the browser, all
    Pass). README.md does not state the rule.
    """
    c = Checks()
    for name, expected in [("ab", 400), ("a13", 201), ("a012_" + "x" * 15, 201), ("a012_" + "y" * 16, 400)]:
        r = client(f"len {len(name)}").api_register(name)
        c.no_5xx(r, f"username length {len(name)}")
        c.status(r, expected, f"username length {len(name)}")
        if expected == 400:
            c.status(client("login").api_login(name), 401, f"login as refused {name!r}")
    c.done()


@pytest.mark.api
def test_tc_api_013_api_registration_refuses_usernames_with_characters_other(client, log):
    """TC-API-013 (EP (invalid characters)) - API registration refuses usernames with characters other than
    letters, digits and underscore.

    Expected: Each returns 400 and the name cannot log in (401) (REQ-02, /register UI hint '(3-20 chars, letters/numbers/underscore)', Stage 3 TC-BB-002..008;
    STQA07 s.13); no 5xx.
    """
    c = Checks()
    for name in ["a013-dash", "a013 space", "a013!", "a013.dot"]:
        r = client(name).api_register(name)
        c.no_5xx(r, name)
        c.status(r, 400, f"username {name!r}")
        c.status(client("login").api_login(name), 401, f"login as {name!r}")
    c.done()


@pytest.mark.api
@pytest.mark.client_server
def test_tc_api_014_api_registration_applies_the_minimum_password_length(client, log):
    """TC-API-014 (BVA (password length); Client-server validation (API channel)) - API registration
    applies the minimum password length of 8 at its boundary.

    Expected: 7 → 400; 8 → 201; 9 → 201; accepted accounts log in (200) (REQ-03,
    /register UI hint '(min 8 characters)', Stage 3 TC-BB-010..012; STQA07 s.13); no 5xx.

    Trace: REQ-03; leads L2; related DEF-001
    """
    c = Checks()
    for name, pw, expected in [("a014_7", "Abcdefg", 400), ("a014_8", "Abcdefgh", 201), ("a014_9", "Abcdefghi", 201)]:
        r = client(name).api_register(name, pw)
        c.no_5xx(r, f"password length {len(pw)}")
        c.status(r, expected, f"password length {len(pw)}")
        if expected == 201:
            c.status(client("login").api_login(name, pw), 200, f"login {name}")
    c.done()


@pytest.mark.api
def test_tc_api_015_api_registration_refuses_a_username_that_already(client, log):
    """TC-API-015 (Decision table (username taken)) - API registration refuses a username that already
    exists.

    Expected: The second registration is refused: pass = 400 (STQA07 s.13) or 409 Conflict (RFC 9110
    §15.5.10); fail = 2xx (a second account created) or 5xx (STQA07 s.9 'checking if a username is
    already taken'; REQ-04). The first account still logs in (200, REQ-05).

    Trace: REQ-04, REQ-05; leads L9; related DEF-002
    """
    c = Checks()
    pre(client("first").api_register("a015_dup"), 201, "first registration")
    r = client("second").api_register("a015_dup", "Other12345")
    c.no_5xx(r, "duplicate registration")
    c.status(r, (400, 409), "duplicate registration")
    c.status(client("login").api_login("a015_dup"), 200, "login with the first password")
    log.observe(f"login with the second password -> {client('login 2').api_login('a015_dup', 'Other12345').status_code}")
    c.done()


@pytest.mark.api
def test_tc_api_016_api_registration_with_missing_or_empty_data(client, log):
    """TC-API-016 (EP (missing data)) - API registration with missing or empty data is refused.

    Expected: 400 for each JSON case; 400 or 415 for no body and form-encoded data (STQA07 s.13; RFC
    9110 §15.5.1, §15.5.16); no account created (login 401); no 5xx.
    """
    c = Checks()
    for what, kw, allowed in [
        ("empty JSON object", {"json": {}}, (400,)),
        ("username only", {"json": {"username": "a016_a"}}, (400,)),
        ("password only", {"json": {"password": PW}}, (400,)),
        ("no body", {}, (400, 415)),
        ("form-encoded body", {"data": {"username": "a016_e", "password": PW}}, (400, 415)),
        ("empty strings", {"json": {"username": "", "password": ""}}, (400,)),
    ]:
        r = client(what).post("/api/register", **kw)
        c.no_5xx(r, what)
        c.status(r, allowed, what)
    for name in ("a016_a", "a016_e"):
        c.status(client("login").api_login(name), 401, f"login as {name}")
    c.done()


@pytest.mark.api
def test_tc_api_017_api_registration_with_wrong_json_types_is(client, log):
    """TC-API-017 (Error guessing (wrong data types)) - API registration with wrong JSON types is refused
    without a server error.

    Expected: Each returns 400 (STQA07 s.13; STQA07 s.15 'input fields … only accept the correct data
    types'); never 5xx (A-4).

    Trace: REQ-02, REQ-03; leads L14
    """
    c = Checks()
    for what, payload in [
        ("username number", {"username": 12345, "password": PW}),
        ("password number", {"username": "a017_b", "password": 123456789}),
        ("username null", {"username": None, "password": PW}),
        ("username list", {"username": ["a017"], "password": PW}),
        ("username boolean", {"username": True, "password": PW}),
    ]:
        r = client(what).post("/api/register", json=payload)
        c.no_5xx(r, what)
        c.status(r, 400, what)
    c.done()


@pytest.mark.api
def test_tc_api_018_valid_json_that_is_not_an_object(client, user, log):
    """TC-API-018 (Error guessing (JSON that is not an object)) - Valid JSON that is not an object is
    refused by register, login, create and update.

    Expected: Every request returns 400 (STQA07 s.13; RFC 9110 §15.5.1; README.md:30-36 bodies are
    objects); never 5xx (A-4); the task keeps its title.

    Trace: REQ-01, REQ-05, REQ-09, REQ-12; leads L28
    """
    c = Checks()
    cl = user("a018_u")
    t = cl.create_task(title="a018 base")
    anon = client("anon")
    targets = [(anon, "POST", "/api/register"), (anon, "POST", "/api/login"),
               (cl, "POST", "/api/tasks"), (cl, "PUT", f"/api/tasks/{t['id']}")]
    for raw in ['["x"]', '"text"', "42"]:
        for who, method, path in targets:
            r = who.request(method, path, data=raw, headers={"Content-Type": "application/json"})
            c.no_5xx(r, f"{method} {path} body {raw}")
            c.status(r, 400, f"{method} {path} body {raw}")
    g = body(cl.task(t["id"])) or {}
    c.true(g.get("title") == "a018 base", f"title changed to {g.get('title')!r}")
    c.done()


@pytest.mark.api
@pytest.mark.session
def test_tc_api_019_api_login_rejects_an_unknown_username_and(client, log):
    """TC-API-019 (Decision table (rule 3: unknown user)) - API login rejects an unknown username and
    creates no session.

    Expected: Login returns 401 (STQA07 s.13 401; RFC 9110 §15.5.2; REQ-05 'wrong credentials are
    rejected'); fail = 200 or 5xx; the following GET /api/tasks returns 401. Rule 1 (correct
    credentials) is TC-API-003; rule 2 (wrong password) is the next TC (split of the former TC-API-021).
    """
    c = Checks()
    cl = client("unknown user")
    r = cl.api_login("a019_nobody", PW)
    c.no_5xx(r, "unknown user")
    c.status(r, 401, "unknown user")
    c.status(cl.get("/api/tasks"), 401, "session check")
    c.done()


@pytest.mark.api
@pytest.mark.session
def test_tc_api_020_api_login_rejects_a_wrong_password_with(client, log):
    """TC-API-020 (Decision table (rule 2: user exists, wrong password)) - API login rejects a wrong
    password with 401 and creates no session.

    Expected: Each login returns 401 (STQA07 s.13; RFC 9110 §15.5.2; REQ-05 'wrong credentials are
    rejected'); fail = 200 or 5xx; no session afterwards (401). Split from the former TC-API-021
    (decision 3).
    """
    c = Checks()
    pre(client("register").api_register("a020_u"), 201, "register a020_u")
    for what, pw in [("wrong password", "Wrong12345"), ("password with different case", "passw0rd123")]:
        cl = client(what)
        r = cl.api_login("a020_u", pw)
        c.no_5xx(r, what)
        c.status(r, 401, what)
        c.status(cl.get("/api/tasks"), 401, f"{what}: session check")
    c.done()


@pytest.mark.api
@pytest.mark.session
def test_tc_api_021_api_login_with_a_missing_or_malformed(client, log):
    """TC-API-021 (EP (missing / malformed login body)) - API login with a missing or malformed body is
    refused with 400 and creates no session.

    Expected: Each returns 400 (STQA07 s.13 'Bad Request'); for the form-encoded body 415 is also
    accepted (RFC 9110 §15.5.16); fail = 200, 401 or 5xx; no session afterwards (GET /api/tasks → 401).
    Split from the former TC-API-021: wrong-credential cases now return 401 in their own TCs.

    Trace: REQ-05; leads L14
    """
    c = Checks()
    pre(client("register").api_register("a021_u"), 201, "register a021_u")
    for what, kw, allowed in [("empty object", {"json": {}}, (400,)),
                              ("username only", {"json": {"username": "a021_u"}}, (400,)),
                              ("password only", {"json": {"password": PW}}, (400,)),
                              ("username number", {"json": {"username": 12345, "password": PW}}, (400,)),
                              ("password number", {"json": {"username": "a021_u", "password": 12345678}}, (400,)),
                              ("JSON list", {"data": '["x"]', "headers": {"Content-Type": "application/json"}}, (400,)),
                              ("form-encoded", {"data": {"username": "a021_u", "password": PW}}, (400, 415))]:
        cl = client(what)
        r = cl.post("/api/login", **kw)
        c.no_5xx(r, what)
        c.status(r, allowed, what)
        c.status(cl.get("/api/tasks"), 401, f"{what}: session check")
    c.done()


@pytest.mark.api
def test_tc_api_022_api_filters_by_category_status_and_title(user, log):
    """TC-API-022 (Decision table (category × status × search)) - API filters by category, status and title
    search return exactly the matching tasks.

    Expected: category=Work → DT1, DT2; status=open → DT1, DT3; status=done → DT2, DT4; Work+done → DT2;
    Study+open+q=alpha → DT3; q=beta → DT2, DT4; no filter → all four; each 200 (README.md:25, 33;
    REQ-15; STQA07 s.13).
    """
    c = Checks()
    cl = user("a022_u")
    work, study = cl.category_id("Work"), cl.category_id("Study")
    cl.create_task(title="DT1 alpha", category_id=work)
    t2 = cl.create_task(title="DT2 beta", category_id=work)
    cl.create_task(title="DT3 alpha", category_id=study)
    t4 = cl.create_task(title="DT4 beta", category_id=study)
    cl.set_done(t2["id"])
    cl.set_done(t4["id"])
    everything = {"DT1 alpha", "DT2 beta", "DT3 alpha", "DT4 beta"}
    for params, expected in [
        ({"category": "Work"}, {"DT1 alpha", "DT2 beta"}), ({"status": "open"}, {"DT1 alpha", "DT3 alpha"}),
        ({"status": "done"}, {"DT2 beta", "DT4 beta"}), ({"category": "Work", "status": "done"}, {"DT2 beta"}),
        ({"category": "Study", "status": "open", "q": "alpha"}, {"DT3 alpha"}), ({"q": "beta"}, {"DT2 beta", "DT4 beta"}),
        ({}, everything),
    ]:
        r = cl.get("/api/tasks", params={**params, "per_page": 100})
        c.status(r, 200, f"query {params}")
        c.true(titles(r) == expected, f"query {params}: expected {sorted(expected)}, actual {sorted(titles(r))}")
    c.done()


@pytest.mark.api
def test_tc_api_023_api_title_search_returns_the_tasks_whose(user, log):
    """TC-API-023 (EP (search match / no match)) - API title search returns the tasks whose title contains
    the text.

    Expected: ilk → Buy milk and Milk shake; rent → Pay rent; zzz → empty list; each 200 (README.md:25
    'title search', README.md:33; REQ-15). Case sensitivity is not documented, so only same-case text is
    used.
    """
    c = Checks()
    cl = user("a023_u")
    for t in ("a023 Buy milk", "a023 Milk shake", "a023 Pay rent"):
        cl.create_task(title=t)
    for q, expected in [("ilk", {"a023 Buy milk", "a023 Milk shake"}), ("rent", {"a023 Pay rent"}), ("zzz", set())]:
        r = cl.get("/api/tasks", params={"q": q, "per_page": 100})
        c.status(r, 200, f"q={q}")
        c.true(titles(r) == expected, f"q={q}: expected {sorted(expected)}, actual {sorted(titles(r))}")
    c.done()


@pytest.mark.api
def test_tc_api_024_pages_of_the_task_list_together_return(user, log):
    """TC-API-024 (EP (page partition)) - Pages of the task list together return every task exactly once,
    with at most per_page tasks per page.

    Expected: Each page returns 200 with at most 2 tasks; pages 0-2 (if numbering starts at 0) or 1-3
    (if it starts at 1) together contain all five tasks, none twice (README.md:33; REQ-16). Defaults,
    first page number and sort order are recorded only (decision G4); the test accepts either numbering.
    """
    c = Checks()
    cl = user("a024_u")
    all_ids = sorted(cl.create_task(title=f"a024 P{i}")["id"] for i in range(1, 6))
    pages = {}
    for p in range(4):
        r = cl.get("/api/tasks", params={"page": p, "per_page": 2})
        c.status(r, 200, f"page {p}")
        data = body(r) if isinstance(body(r), list) else []
        c.true(len(data) <= 2, f"page {p} has {len(data)} tasks, more than per_page=2")
        pages[p] = [t.get("id") for t in data]
    zero = sorted(pages[0] + pages[1] + pages[2])
    one = sorted(pages[1] + pages[2] + pages[3])
    c.true(zero == all_ids or one == all_ids, f"pages do not partition the 5 tasks: {pages}")
    log.observe(f"page numbering: {'0-based' if zero == all_ids else '1-based' if one == all_ids else 'neither'}")
    c.done()


@pytest.mark.api
def test_tc_api_025_invalid_page_and_per_page_values_are(user, log):
    """TC-API-025 (BVA / EP (invalid page values)) - Invalid page and per_page values are refused or
    handled without a server error.

    Expected: Pass = 400 (STQA07 s.13; s.10 'Never trust client input') or a lenient 200 that is
    recorded as an observation (A-4: unusual but valid); fail = 5xx (decision G4; A-4; STQA07 s.13 500)
    (README.md:33; REQ-16).

    Trace: REQ-16; leads L16
    """
    c = Checks()
    cl = user("a025_u")
    for i in range(3):
        cl.create_task(title=f"a025 T{i}")
    for params in [{"per_page": 0}, {"per_page": -1}, {"per_page": "abc"},
                   {"page": -1, "per_page": 2}, {"page": "abc", "per_page": 2}]:
        r = cl.get("/api/tasks", params=params)
        c.no_5xx(r, f"{params}")
        c.status(r, (200, 400), f"{params}")
        if r.status_code == 200:
            data = body(r)
            log.observe(f"{params}: 200 with {len(data) if isinstance(data, list) else '?'} tasks (lenient handling, A-4 observation)")
    c.done()


@pytest.mark.api
def test_tc_api_026_unknown_category_and_status_values_do_not(user, log):
    """TC-API-026 (EP (unknown filter values)) - Unknown category and status values do not return tasks
    that contradict the filter.

    Expected: Hard: no 5xx for any value (decision G8; A-4); for status=DONE no task that is not done is
    returned (README.md:25, 33; REQ-15). Recorded only: the result for category=Nope, status=closed and
    status=DONE (G8).
    """
    c = Checks()
    cl = user("a026_u")
    work = cl.category_id("Work")
    cl.create_task(title="a026 work open", category_id=work)
    done = cl.create_task(title="a026 work done", category_id=work)
    cl.set_done(done["id"])
    for params in [{"category": "Nope"}, {"status": "closed"}, {"status": "DONE"}]:
        r = cl.get("/api/tasks", params={**params, "per_page": 100})
        c.no_5xx(r, f"{params}")
        log.observe(f"{params}: status {r.status_code}, titles {sorted(titles(r))} (G8, recorded)")
        if params.get("status") == "DONE":
            c.true("a026 work open" not in titles(r), "status=DONE returns a task that is not done")
    c.done()


@pytest.mark.api
@pytest.mark.error_handling
def test_tc_api_027_getting_a_task_with_an_id_that(user, log):
    """TC-API-027 (EP (non-existent / invalid id)) - Getting a task with an id that does not exist or is
    not a number returns 404.

    Expected: 404 Not Found with a JSON body for each (STQA07 s.13; RFC 9110 §15.5.5; REQ-17;
    README.md:29-38 'JSON REST API' – an API error is answered in JSON).

    Trace: REQ-17; leads L33
    """
    c = Checks()
    cl = user("a027_u")
    for path in ["/api/tasks/999999", "/api/tasks/abc", "/api/tasks/-1"]:
        r = cl.get(path)
        c.status(r, 404, path)
        c.true(is_json(r), f"{path}: error body is {r.headers.get('Content-Type')!r}, not JSON (README.md:29 JSON REST API)")
    c.done()


@pytest.mark.api
def test_tc_api_028_api_create_refuses_a_task_without_a(user, log):
    """TC-API-028 (EP (missing / empty title)) - API create refuses a task without a usable title.

    Expected: 400 for each JSON body; 400 or 415 for the form-encoded body (STQA07 s.13; RFC 9110
    §15.5.16); no task created; no 5xx (REQ-10; decision G6: STQA07 s.10 consistent rules, this TC is
    the reference behaviour for the other channels).

    Trace: REQ-10; leads L10; related DEF-003
    """
    c = Checks()
    cl = user("a028_u")
    for what, kw, allowed in [("title missing", {"json": {"description": "a028 no title"}}, (400,)),
                              ("empty title", {"json": {"title": ""}}, (400,)),
                              ("spaces title", {"json": {"title": "   "}}, (400,)),
                              ("null title", {"json": {"title": None}}, (400,)),
                              ("form-encoded", {"data": {"title": "a028 form"}}, (400, 415))]:
        r = cl.post("/api/tasks", **kw)
        c.no_5xx(r, what)
        c.status(r, allowed, what)
    lst = cl.get("/api/tasks", params={"per_page": 100})
    c.status(lst, 200, "list after the requests")
    c.true(body(lst) == [], "a task was created from a request without a usable title")
    c.done()


@pytest.mark.api
def test_tc_api_029_api_create_refuses_a_title_that_is(user, log):
    """TC-API-029 (Error guessing (wrong title type)) - API create refuses a title that is not text without
    a server error.

    Expected: Each returns 400 (STQA07 s.13; s.15 'only accept the correct data types'); never 5xx
    (A-4); no task created.

    Trace: REQ-09, REQ-10; leads L29
    """
    c = Checks()
    cl = user("a029_u")
    for value in [123, True, ["a029"], {"t": 1}]:
        r = cl.post("/api/tasks", json={"title": value})
        c.no_5xx(r, f"title {value!r}")
        c.status(r, 400, f"title {value!r}")
    lst = cl.get("/api/tasks", params={"per_page": 100})
    c.status(lst, 200, "list after the requests")
    c.true(body(lst) == [], "a task was created with a non-text title")
    c.done()


@pytest.mark.api
def test_tc_api_030_api_create_refuses_a_due_date_that(client, user, log):
    """TC-API-030 (EP (invalid date format)) - API create refuses a due date that is not YYYY-MM-DD and the
    user's pages keep working.

    Expected: Create returns 400 (STQA07 s.13) and stores nothing; list, dashboard and web list still
    return 200 (STQA07 s.16 'graceful failure'); no 5xx at any step (A-4) (README.md:34 'YYYY-MM-DD';
    REQ-11).

    Trace: REQ-11; leads L11, L30
    """
    c = Checks()
    for i, value in enumerate(["31/12/2026", "2026/12/31", "tomorrow", "2026-1-5"]):
        name, title = f"a030_{i}", f"a030 {i}"
        cl = user(name)
        r = cl.post("/api/tasks", json={"title": title, "due_date": value})
        c.no_5xx(r, f"create with {value!r}")
        c.status(r, 400, f"create with {value!r}")
        lst = cl.get("/api/tasks", params={"per_page": 100})
        c.status(lst, 200, f"list after {value!r}")
        c.true(title not in titles(lst), f"task with due_date {value!r} was stored")
        c.status(cl.get("/api/dashboard"), 200, f"dashboard after {value!r}")
        web = client(f"{name} web")
        web.web_login(name)
        c.status(web.get("/"), 200, f"web list after {value!r}")
    c.done()


@pytest.mark.api
def test_tc_api_031_api_create_accepts_real_calendar_dates_and(user, log):
    """TC-API-031 (BVA (calendar dates)) - API create accepts real calendar dates and refuses impossible
    ones at month and leap-year boundaries.

    Expected: 2026-02-28, 2028-02-29, 2026-12-31 → 201; 2026-02-29, 2026-13-01, 2026-00-10 → 400; the
    list returns 200 afterwards; no 5xx (README.md:34 YYYY-MM-DD = a real date; REQ-11; STQA07 s.13).

    Trace: REQ-11; leads L11, L30
    """
    c = Checks()
    for i, (value, expected) in enumerate([("2026-02-28", 201), ("2026-02-29", 400), ("2028-02-29", 201),
                                           ("2026-12-31", 201), ("2026-13-01", 400), ("2026-00-10", 400)]):
        cl = user(f"a031_{i}")
        r = cl.post("/api/tasks", json={"title": f"a031 {value}", "due_date": value})
        c.no_5xx(r, f"due_date {value}")
        c.status(r, expected, f"due_date {value}")
        c.status(cl.get("/api/tasks", params={"per_page": 100}), 200, f"list after {value}")
    c.done()


@pytest.mark.api
def test_tc_api_032_api_create_refuses_a_category_id_that(user, log):
    """TC-API-032 (EP (unknown category)) - API create refuses a category_id that is not one of the seeded
    categories.

    Expected: Each returns 400 and stores nothing (README.md:42 seeded categories; REQ-18; STQA07 s.9
    'Business rule enforcement'); no 5xx (A-4).

    Trace: REQ-09, REQ-18; leads L12
    """
    c = Checks()
    cl = user("a032_u")
    for value in [999, 0, -1, "abc"]:
        r = cl.post("/api/tasks", json={"title": f"a032 {value}", "category_id": value})
        c.no_5xx(r, f"category_id {value!r}")
        c.status(r, 400, f"category_id {value!r}")
    lst = cl.get("/api/tasks", params={"per_page": 100})
    c.status(lst, 200, "list after the requests")
    c.true(not [t for t in titles(lst) if str(t).startswith("a032")], "a task with an unknown category was stored")
    c.done()


@pytest.mark.api
def test_tc_api_033_wrong_types_for_description_due_date_and(user, log):
    """TC-API-033 (Error guessing (wrong types of optional fields)) - Wrong types for description, due_date
    and category_id do not cause a server error.

    Expected: Object description, numeric due_date and category name → 400 (STQA07 s.13, s.15 'correct
    data types'); numeric description → 400, or 201 stored as the text '123' (recorded). Fail = 5xx at
    either step (create or the follow-up list) (A-4); the follow-up list returns 200.

    Trace: REQ-09, REQ-11; leads L12
    """
    c = Checks()
    for i, (what, extra, allowed) in enumerate([
        ("description number", {"description": 123}, (201, 400)),
        ("description object", {"description": {"x": 1}}, (400,)),
        ("due_date number", {"due_date": 20261231}, (400,)),
        ("category name instead of id", {"category_id": "Work"}, (400,)),
    ]):
        cl = user(f"a033_{i}")
        r = cl.post("/api/tasks", json={"title": f"a033 {i}", **extra})
        c.no_5xx(r, f"{what}: create")
        c.status(r, allowed, what)
        if r.status_code == 201:
            log.observe(f"{what}: accepted, stored description = {(body(r) or {}).get('description')!r}")
        lst = cl.get("/api/tasks", params={"per_page": 100})
        c.no_5xx(lst, f"{what}: follow-up list")
        c.status(lst, 200, f"{what}: follow-up list")
    c.done()


@pytest.mark.api
def test_tc_api_034_marking_a_task_done_records_the_completion(user, log):
    """TC-API-034 (State transition (Open → Done → Open)) - Marking a task done records the completion
    time, and reopening makes it open again.

    Expected: New task: not done, no completion time. After done=true: 200, done true and completed_at
    set. After done=false: 200 and done false (README.md:25 open/done, README.md:43 completed_at;
    REQ-13). completed_at after reopening is not judged (decision G9 → OC-003).
    """
    c = Checks()
    cl = user("a034_u")
    t = cl.create_task(title="a034 task", due_date=d(3))
    c.true(t.get("done") in (False, 0) and not t.get("completed_at"), f"new task: done={t.get('done')!r}, completed_at={t.get('completed_at')!r}")
    c.status(cl.put(f"/api/tasks/{t['id']}", json={"done": True}), 200, "mark done")
    g = body(cl.task(t["id"])) or {}
    c.true(g.get("done") in (True, 1) and g.get("completed_at"), f"after done: done={g.get('done')!r}, completed_at={g.get('completed_at')!r}")
    c.status(cl.put(f"/api/tasks/{t['id']}", json={"done": False}), 200, "reopen")
    g = body(cl.task(t["id"])) or {}
    c.true(g.get("done") in (False, 0), f"after reopen: done={g.get('done')!r}")
    c.done()


@pytest.mark.api
def test_tc_api_035_non_boolean_done_values_are_refused_or(user, log):
    """TC-API-035 (EP (non-boolean done values)) - Non-boolean done values are refused or applied with
    their obvious meaning; 'false' never marks a task done.

    Expected: Pass = 400 (STQA07 s.13) or 200 with the correct meaning: "false", "no", 0 and null → not
    done; "true", 1 → done. Fail = a value meaning 'not done' stored as done, or 5xx (decision G7;
    STQA07 s.10 'Never trust client input', s.5 'data integrity enforcement'; README.md:25 open/done;
    REQ-13).

    Trace: REQ-13; leads L15
    """
    c = Checks()
    cl = user("a035_u")
    t = cl.create_task(title="a035 task")
    for value, meaning in [("false", False), ("no", False), (0, False), ("true", True), (1, True), (None, False)]:
        cl.set_done(t["id"], False)
        r = cl.put(f"/api/tasks/{t['id']}", json={"done": value})
        c.no_5xx(r, f"done={value!r}")
        if c.status(r, (200, 400), f"done={value!r}") and r.status_code == 200:
            got = (body(cl.task(t["id"])) or {}).get("done")
            c.true(bool(got) == meaning, f"done={value!r}: task done is {got!r}, expected {meaning}")
    c.done()


@pytest.mark.api
def test_tc_api_036_put_refuses_an_empty_blank_null_or(user, log):
    """TC-API-036 (EP (invalid title on update)) - PUT refuses an empty, blank, null or non-text title and
    keeps the original.

    Expected: Each returns 400 (STQA07 s.13) and the title stays 'a036 original' (REQ-10; README.md:36);
    never 5xx (A-4).

    Trace: REQ-10, REQ-12; leads L10, L31; related DEF-003
    """
    c = Checks()
    cl = user("a036_u")
    t = cl.create_task(title="a036 original")
    for value in ["", "   ", None, 123]:
        r = cl.put(f"/api/tasks/{t['id']}", json={"title": value})
        c.no_5xx(r, f"title {value!r}")
        c.status(r, 400, f"title {value!r}")
        got = (body(cl.task(t["id"])) or {}).get("title")
        if not c.true(got == "a036 original", f"title {value!r}: title is now {got!r}"):
            cl.put(f"/api/tasks/{t['id']}", json={"title": "a036 original"})
    c.done()


@pytest.mark.api
def test_tc_api_037_put_refuses_an_invalid_due_date_or(user, log):
    """TC-API-037 (EP (invalid date / category on update)) - PUT refuses an invalid due date or unknown
    category and keeps the saved values.

    Expected: PUT returns 400; the task keeps due D+4 and category Work; task, list and dashboard return
    200; no 5xx (README.md:34, 42; REQ-11, REQ-12; STQA07 s.9, s.13, s.16 'graceful failure').

    Trace: REQ-11, REQ-12, REQ-18; leads L11, L12
    """
    c = Checks()
    for i, change in enumerate([{"due_date": "31/12/2026"}, {"due_date": "2026-02-29"},
                                {"category_id": 999}, {"category_id": "abc"}]):
        cl = user(f"a037_{i}")
        work = cl.category_id("Work")
        t = cl.create_task(title=f"a037 {i}", due_date=d(4), category_id=work)
        r = cl.put(f"/api/tasks/{t['id']}", json=change)
        c.no_5xx(r, f"PUT {change}")
        c.status(r, 400, f"PUT {change}")
        g = cl.task(t["id"])
        if c.status(g, 200, f"read after {change}"):
            b = body(g) or {}
            c.true(b.get("due_date") == d(4) and b.get("category_id") == work, f"{change}: stored values changed to {b.get('due_date')!r}, {b.get('category_id')!r}")
        c.status(cl.get("/api/tasks", params={"per_page": 100}), 200, f"list after {change}")
        c.status(cl.get("/api/dashboard"), 200, f"dashboard after {change}")
    c.done()


@pytest.mark.api
@pytest.mark.error_handling
def test_tc_api_038_updating_a_task_that_does_not_exist(user, log):
    """TC-API-038 (EP (non-existent id)) - Updating a task that does not exist returns 404.

    Expected: 404 Not Found (STQA07 s.13; RFC 9110 §15.5.5; REQ-12).
    """
    cl = user("a038_u")
    r = cl.put("/api/tasks/999999", json={"title": "x"})
    assert r.status_code == 404, f"expected 404, actual {r.status_code}"


@pytest.mark.api
@pytest.mark.error_handling
def test_tc_api_039_deleting_a_task_that_does_not_exist(user, log):
    """TC-API-039 (EP (non-existent id) / Error guessing (repeat delete)) - Deleting a task that does not
    exist, or deleting twice, causes no error and no side effect.

    Expected: Hard: no 5xx for any of the three deletes (A-4 DEF rule; STQA07 s.13 '500 Internal Server
    Error'); the first delete of an existing task returns 200 or 204 (STQA07 s.13; RFC 9110 §9.3.5);
    'a039 keep' still exists afterwards (REQ-14). Recorded only: the status for the missing id and for
    the second delete – 404, or 200/204 because DELETE is idempotent (RFC 9110 §9.2.2); a 2xx is an
    observation, not a defect (A-4, lead L32).

    Trace: REQ-14; leads L32
    """
    c = Checks()
    cl = user("a039_u")
    keep = cl.create_task(title="a039 keep")
    twice = cl.create_task(title="a039 twice")
    r = cl.delete("/api/tasks/999999")
    c.no_5xx(r, "delete missing id")
    log.observe(f"delete of a missing id -> {r.status_code} (recorded; 2xx = A-4 observation, L32)")
    r1 = cl.delete(f"/api/tasks/{twice['id']}")
    c.no_5xx(r1, "first delete")
    c.status(r1, (200, 204), "first delete")
    r2 = cl.delete(f"/api/tasks/{twice['id']}")
    c.no_5xx(r2, "second delete")
    log.observe(f"second delete -> {r2.status_code} (recorded; 2xx = A-4 observation, L32)")
    c.status(cl.task(keep["id"]), 200, "other task still exists")
    c.done()


@pytest.mark.api
def test_tc_api_040_api_dashboard_counters_match_a_known_set(user, log):
    """TC-API-040 (EP (known dataset)) - API dashboard counters match a known set of tasks.

    Expected: total 6, open 5, overdue 1, due soon 2, completed in the last 7 days 1 (README.md:27, 38,
    47 'Due Soon (due within 2 days)'; REQ-20, REQ-21).
    """
    cl = user("a040_u")
    for title, due in [("a040 overdue", d(-2)), ("a040 soon1", d(1)), ("a040 soon2", d(2)),
                       ("a040 upcoming", d(5)), ("a040 nodate", None)]:
        cl.create_task(title=title, due_date=due)
    cl.set_done(cl.create_task(title="a040 done", due_date=d(3))["id"])
    r = cl.get("/api/dashboard")
    assert r.status_code == 200, f"dashboard: expected 200, actual {r.status_code}"
    counts = dashboard_counts(body(r))
    expected = {"total": 6, "open": 5, "overdue": 1, "due_soon": 2, "completed": 1}
    assert counts == expected, f"expected {expected}, actual {counts}"


@pytest.mark.api
@pytest.mark.error_handling
def test_tc_api_041_requests_with_a_method_the_endpoint_does(user, log):
    """TC-API-041 (Error guessing (wrong HTTP method)) - Requests with a method the endpoint does not
    support are refused with 405 and change nothing.

    Expected: 405 Method Not Allowed with an Allow header listing the supported methods (RFC 9110
    §15.5.6) and a JSON body (README.md:29-38 'JSON REST API'); the task is unchanged.

    Trace: REQ-12, REQ-14; leads L33
    """
    c = Checks()
    cl = user("a041_u")
    t = cl.create_task(title="a041 task")
    for method, path in [("PATCH", f"/api/tasks/{t['id']}"), ("POST", f"/api/tasks/{t['id']}"), ("PUT", "/api/tasks"),
                         ("DELETE", "/api/tasks"), ("GET", "/api/register"), ("GET", "/api/login"), ("POST", "/api/dashboard")]:
        r = cl.request(method, path, json={"title": "a041 changed"}) if method in ("PATCH", "POST", "PUT") else cl.request(method, path)
        c.status(r, 405, f"{method} {path}")
        c.true("Allow" in r.headers, f"{method} {path}: no Allow header")
        c.true(is_json(r), f"{method} {path}: error body is {r.headers.get('Content-Type')!r}, not JSON")
    g = body(cl.task(t["id"])) or {}
    c.true(g.get("title") == "a041 task", f"task title changed to {g.get('title')!r}")
    c.done()
