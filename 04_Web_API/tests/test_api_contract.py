"""Contract tests of the JSON API against the README API section (README.md:29-38), TC-API-001..011.

Generated from the Stage 6 test design; one test function per automated test case,
named after its ID. Expected results come from the oracle (A-4: README -> STQA07 ->
RFC 9110), never from the app code. A failing test is a finding about the app;
expected values are never adjusted to the code.
"""
import pytest

from support import (PW, Checks, access_refused, body, d, dashboard_counts, internals_shown, is_json,
                     is_redirect, page_text, pre, redact_cookie, titles, visible_text, web_dashboard_counts)



@pytest.mark.api
@pytest.mark.contract
def test_tc_api_001_every_protected_api_endpoint_refuses_a_request(client, log):
    """TC-API-001 (Contract) - Every protected API endpoint refuses a request without a session cookie.

    Expected: Each returns 401 Unauthorized (README.md:29 'session-cookie authenticated except
    register/login'; STQA07 s.13 401). GET /api/categories is not checked here: access without login is
    Stage 7 (lead L4).
    """
    c = Checks()
    anon = client("anon")
    for method, path, payload in [
        ("GET", "/api/tasks", None), ("GET", "/api/tasks/1", None),
        ("POST", "/api/tasks", {"title": "a001 anon"}), ("PUT", "/api/tasks/1", {"title": "a001 anon"}),
        ("DELETE", "/api/tasks/1", None), ("GET", "/api/dashboard", None),
    ]:
        r = anon.request(method, path, json=payload) if payload else anon.request(method, path)
        c.status(r, 401, f"{method} {path} without session")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_002_post_api_register_with_the_documented_body(client, log):
    """TC-API-002 (Contract) - POST /api/register with the documented body creates an account.

    Expected: 201 Created with a JSON response (STQA07 s.13 201; RFC 9110 §15.3.2; README.md:29-30), and
    the new account can log in (200, README.md:31). Whether registration also logs the user in is not
    judged (decision G1 → OC-001); all fixtures log in explicitly.
    """
    c = Checks()
    r = client("register").api_register("a002_ok")
    c.status(r, 201, "register a valid account")
    c.true(is_json(r), "register response is not JSON (README.md:29 JSON API)")
    c.status(client("login").api_login("a002_ok"), 200, "login with the new account")
    c.done()


@pytest.mark.api
@pytest.mark.contract
@pytest.mark.session
def test_tc_api_003_post_api_login_with_valid_credentials_returns(client, log):
    """TC-API-003 (Contract) - POST /api/login with valid credentials returns success and a session cookie
    that authorises later requests.

    Expected: Login returns 200 with JSON and sets a session cookie (README.md:29, 31; STQA07 s.13 200;
    STQA07 s.15 cookies created); the two following requests return 200.
    """
    c = Checks()
    pre(client("register").api_register("a003_u"), 201, "register a003_u")
    cl = client("a003_u")
    r = cl.api_login("a003_u")
    c.status(r, 200, "login")
    c.true(is_json(r), "login response is not JSON")
    c.true("Set-Cookie" in r.headers, "no session cookie set by login (README.md:29)")
    log.observe(f"Set-Cookie at API login: {redact_cookie(r.headers.get('Set-Cookie', ''))}")
    c.status(cl.get("/api/tasks"), 200, "task list with the session")
    c.status(cl.get("/api/dashboard"), 200, "dashboard with the session")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_004_get_api_categories_lists_exactly_the_four(user, log):
    """TC-API-004 (Contract) - GET /api/categories lists exactly the four seeded categories, each with an
    id.

    Expected: 200 with a JSON list whose names are exactly Personal, Study, Urgent, Work, each with an
    id usable as category_id (README.md:32, 34, 42; REQ-18; STQA07 s.13 200). Access without login is
    Stage 7 (L4).
    """
    c = Checks()
    cl = user("a004_u")
    r = cl.get("/api/categories")
    c.status(r, 200, "list categories")
    data = body(r)
    names = sorted(x.get("name") for x in data) if isinstance(data, list) else None
    c.true(names == ["Personal", "Study", "Urgent", "Work"], f"expected Personal, Study, Urgent, Work; actual {names}")
    c.true(isinstance(data, list) and all(isinstance(x.get("id"), int) for x in data), "a category has no integer id")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_005_get_api_tasks_accepts_the_documented_query(user, log):
    """TC-API-005 (Contract) - GET /api/tasks accepts the documented query parameters and returns the
    matching tasks.

    Expected: 200 with a JSON list containing only 'a005 Work open' (README.md:25, 33; REQ-15; STQA07
    s.13 200). The page parameter is covered in TC-API-024.
    """
    c = Checks()
    cl = user("a005_u")
    cl.create_task(title="a005 Work open", category_id=cl.category_id("Work"))
    cl.create_task(title="a005 Study", category_id=cl.category_id("Study"))
    r = cl.get("/api/tasks", params={"category": "Work", "status": "open", "q": "a005", "per_page": 10})
    c.status(r, 200, "filtered list")
    c.true(titles(r) == {"a005 Work open"}, f"expected only 'a005 Work open'; actual {titles(r)}")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_006_post_api_tasks_with_the_documented_body(user, log):
    """TC-API-006 (Contract) - POST /api/tasks with the documented body creates the task and returns it.

    Expected: 201 Created (STQA07 s.13; RFC 9110 §15.3.2) with a JSON task that has an id and the sent
    title, description, category_id and due_date, and is not done (README.md:25, 34, 43; REQ-09). Only
    the fields named in the README request body are compared; other response fields are recorded only
    (decision G3).
    """
    c = Checks()
    cl = user("a006_u")
    sent = {"title": "a006 report", "description": "a006 desc", "category_id": cl.category_id("Study"), "due_date": d(5)}
    r = cl.post("/api/tasks", json=sent)
    c.status(r, 201, "create task")
    b = body(r) or {}
    c.true("id" in b, "created task has no id")
    for k, v in sent.items():
        c.true(b.get(k) == v, f"{k}: sent {v!r}, returned {b.get(k)!r}")
    c.true(b.get("done") in (False, 0), f"new task done = {b.get('done')!r}, expected not done")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_007_get_api_tasks_id_returns_the_task(user, log):
    """TC-API-007 (Contract) - GET /api/tasks/<id> returns the task that was created.

    Expected: 200 with the same id, title, description, category_id and due_date (README.md:35; REQ-17;
    STQA07 s.13 200). Only the fields named in the README request body are compared; other response
    fields are recorded only (decision G3).
    """
    c = Checks()
    cl = user("a007_u")
    t = cl.create_task(title="a007 task", description="a007", category_id=cl.category_id("Personal"), due_date=d(2))
    r = cl.task(t["id"])
    c.status(r, 200, "get task by id")
    b = body(r) or {}
    for k in ("id", "title", "description", "category_id", "due_date"):
        c.true(b.get(k) == t.get(k), f"{k}: created {t.get(k)!r}, read {b.get(k)!r}")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_008_put_api_tasks_id_with_only_a(user, log):
    """TC-API-008 (Contract) - PUT /api/tasks/<id> with only a title changes the title and leaves the other
    fields.

    Expected: 200 (STQA07 s.13); the title is 'a008 renamed' and description, category_id, due_date and
    done are unchanged (README.md:36 'partial updates accepted'; REQ-12). Only the fields named in the
    README request body are compared; other response fields are recorded only (decision G3).
    """
    c = Checks()
    cl = user("a008_u")
    t = cl.create_task(title="a008 task", description="a008 desc", category_id=cl.category_id("Work"), due_date=d(6))
    c.status(cl.put(f"/api/tasks/{t['id']}", json={"title": "a008 renamed"}), 200, "partial update")
    g = body(cl.task(t["id"])) or {}
    c.true(g.get("title") == "a008 renamed", f"title is {g.get('title')!r}")
    for k in ("description", "category_id", "due_date", "done"):
        c.true(g.get(k) == t.get(k), f"{k} changed from {t.get(k)!r} to {g.get(k)!r}")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_009_delete_api_tasks_id_removes_the_task(user, log):
    """TC-API-009 (Contract) - DELETE /api/tasks/<id> removes the task.

    Expected: DELETE returns 200 or 204 (STQA07 s.13 200; RFC 9110 §9.3.5); the following GET returns
    404 and the list no longer contains the task (README.md:37; REQ-14).
    """
    c = Checks()
    cl = user("a009_u")
    t = cl.create_task(title="a009 task")
    c.status(cl.delete(f"/api/tasks/{t['id']}"), (200, 204), "delete own task")
    c.status(cl.task(t["id"]), 404, "get deleted task")
    lst = cl.get("/api/tasks", params={"per_page": 100})
    c.status(lst, 200, "list after delete")
    c.true("a009 task" not in titles(lst), "deleted task still listed")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_010_get_api_dashboard_returns_the_five_documented(user, log):
    """TC-API-010 (Contract) - GET /api/dashboard returns the five documented counters.

    Expected: 200 with a JSON object holding numeric counters for total, open, overdue, due soon and
    completed in the last 7 days, all 0 for a user without tasks (README.md:27, 38; REQ-20; STQA07 s.13
    200). Key names are not documented (oracle gap G3); counters are matched by meaning.
    """
    c = Checks()
    cl = user("a010_u")
    r = cl.get("/api/dashboard")
    c.status(r, 200, "dashboard")
    counts = dashboard_counts(body(r))
    c.true(set(counts) == {"total", "open", "overdue", "due_soon", "completed"}, f"counters found: {sorted(counts)}")
    c.true(all(v == 0 for v in counts.values()), f"expected all 0 for a new user; actual {counts}")
    c.done()


@pytest.mark.api
@pytest.mark.contract
def test_tc_api_011_the_urgency_classification_returned_for_tasks_follows(user, log):
    """TC-API-011 (Contract (BVA on due date)) - The urgency classification returned for tasks follows the
    README labels, including Due Today and Done.

    Expected: Overdue (D-1), Due Today (D), Due Soon (D+1, D+2), Upcoming (D+3), No due date (none),
    Done (done task). Non-code source: README.md:45-47 (labels; 'Due Soon (due within 2 days)'; 'or
    Done'), REQ-19 (README.md:46-47), Stage 3 TC-BB-043..047 (same boundaries through the UI). The
    urgency field name is not documented (G3).

    Trace: REQ-19, REQ-13; leads L1; related DEF-006
    """
    c = Checks()
    cl = user("a011_u")
    cases = [("a011 d-1", d(-1), "Overdue"), ("a011 d0", d(0), "Due Today"), ("a011 d+1", d(1), "Due Soon"),
             ("a011 d+2", d(2), "Due Soon"), ("a011 d+3", d(3), "Upcoming"), ("a011 none", None, "No due date")]
    ids = [(cl.create_task(title=t, due_date=due)["id"], t, exp) for t, due, exp in cases]
    done = cl.create_task(title="a011 done", due_date=d(3))
    cl.set_done(done["id"])
    ids.append((done["id"], "a011 done", "Done"))
    for task_id, title, expected in ids:
        b = body(cl.task(task_id)) or {}
        if c.true("urgency" in b, f"{title}: no urgency value in the response"):
            c.true(b["urgency"] == expected, f"{title}: expected {expected!r}, actual {b['urgency']!r}")
    c.done()
