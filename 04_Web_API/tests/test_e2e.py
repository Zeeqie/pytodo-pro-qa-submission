"""End-to-end workflows through the API, the web routes, and both (TC-API-047..050, TC-WEB-024..025).

Generated from the Stage 6 test design; one test function per automated test case,
named after its ID. Expected results come from the oracle (A-4: README -> STQA07 ->
RFC 9110), never from the app code. A failing test is a finding about the app;
expected values are never adjusted to the code.
"""
import pytest

from support import (PW, Checks, access_refused, body, d, dashboard_counts, internals_shown, is_json,
                     is_redirect, page_text, pre, redact_cookie, titles, visible_text, web_dashboard_counts)



@pytest.mark.web
@pytest.mark.e2e
def test_tc_web_024_a_complete_user_journey_works_through_the(client, log):
    """TC-WEB-024 (End-to-end workflow) - A complete user journey works through the web form routes alone.

    Expected: Every step works without 4xx/5xx: the task appears, is done after toggle, the dashboard
    shows total 1 and completed 1 (open 0), the task is gone after delete, and after logout the list
    requires login (README.md:24-27; REQ-01, 05, 06, 09, 13, 14, 20; STQA07 s.12, s.16).
    """
    cl = client("w024")
    r = cl.post("/register", data={"username": "w024_u", "password": PW})
    assert r.status_code < 400, f"register: {r.status_code}"
    cl.get("/logout")
    assert cl.web_login("w024_u").status_code < 400, "login"
    assert cl.get("/").status_code == 200, "task list after login"
    r = cl.post("/tasks/new", data={"title": "w024 task", "description": "web flow", "category_id": "", "due_date": d(3)})
    assert r.status_code < 400, f"create: {r.status_code}"
    assert "w024 task" in page_text(cl.get("/")), "task not shown"
    lst = cl.get("/api/tasks", params={"per_page": 100})
    assert lst.status_code == 200, f"task list: {lst.status_code}"
    tid = next(t["id"] for t in lst.json() if t.get("title") == "w024 task")
    assert cl.post(f"/tasks/{tid}/toggle").status_code < 400, "toggle"
    counts = web_dashboard_counts(cl.get("/dashboard"))
    assert (counts.get("total"), counts.get("open"), counts.get("completed")) == (1, 0, 1), f"dashboard: {counts}"
    assert cl.post(f"/tasks/{tid}/delete").status_code < 400, "delete"
    assert "w024 task" not in page_text(cl.get("/")), "task still shown after delete"
    cl.get("/logout")
    assert access_refused(cl.get("/")), "task list available after logout"


@pytest.mark.web
@pytest.mark.e2e
def test_tc_web_025_editing_a_task_through_the_web_form(web_user, log):
    """TC-WEB-025 (End-to-end workflow) - Editing a task through the web form changes title, due date and
    category, and the dashboard follows.

    Expected: After saving, the task has the new title, due date and category, and the dashboard shows
    Overdue 1 (README.md:26, 27, 47; REQ-12, REQ-20; STQA07 s.12). (Whether the edit form is pre-filled
    is a usability question, Stage 5 UO-014; dropped here, decision G10.)
    """
    wc = web_user("w025_u")
    work, study = wc.category_id("Work"), wc.category_id("Study")
    r = wc.post("/tasks/new", data={"title": "w025 task", "description": "", "category_id": str(work), "due_date": d(5)})
    assert r.status_code < 400, f"create: {r.status_code}"
    lst = wc.get("/api/tasks", params={"per_page": 100})
    assert lst.status_code == 200, f"task list: {lst.status_code}"
    tid = next(t["id"] for t in lst.json() if t.get("title") == "w025 task")
    r = wc.post(f"/tasks/{tid}/edit", data={"title": "w025 edited", "description": "", "category_id": str(study), "due_date": d(-3)})
    assert r.status_code < 400, f"edit: {r.status_code}"
    g = body(wc.task(tid)) or {}
    assert (g.get("title"), g.get("due_date"), g.get("category_id")) == ("w025 edited", d(-3), study), f"edit not saved: {g}"
    assert web_dashboard_counts(wc.get("/dashboard")).get("overdue") == 1, "dashboard overdue count"


@pytest.mark.api
@pytest.mark.e2e
def test_tc_api_047_a_complete_task_life_cycle_works_through(client, log):
    """TC-API-047 (End-to-end workflow) - A complete task life cycle works through the API alone.

    Expected: 201 register, 200 login, 200 categories, 201 create, task listed and readable (200), 200
    update with new values, 200 done, dashboard total 1 / open 0 / completed 1, delete 200/204, GET 404,
    dashboard total 0 (README.md:29-38; REQ-01, 05, 09, 12, 13, 14, 17, 20; STQA07 s.12 end-to-end,
    s.13).
    """
    assert client("register").api_register("a047_u").status_code == 201, "register"
    cl = client("a047_u")
    assert cl.api_login("a047_u").status_code == 200, "login"
    work = cl.category_id("Work")
    r = cl.post("/api/tasks", json={"title": "a047 task", "category_id": work, "due_date": d(3)})
    assert r.status_code == 201, f"create: {r.status_code}"
    tid = r.json()["id"]
    lst = cl.get("/api/tasks", params={"per_page": 100})
    assert lst.status_code == 200 and "a047 task" in titles(lst), "task not listed"
    assert cl.task(tid).status_code == 200, "get"
    r = cl.put(f"/api/tasks/{tid}", json={"title": "a047 renamed", "due_date": d(1)})
    assert r.status_code == 200, f"update: {r.status_code}"
    g = cl.task(tid).json()
    assert g.get("title") == "a047 renamed" and g.get("due_date") == d(1), f"update not applied: {g}"
    assert cl.put(f"/api/tasks/{tid}", json={"done": True}).status_code == 200, "mark done"
    counts = dashboard_counts(cl.get("/api/dashboard").json())
    assert (counts.get("total"), counts.get("open"), counts.get("completed")) == (1, 0, 1), f"dashboard after done: {counts}"
    assert cl.delete(f"/api/tasks/{tid}").status_code in (200, 204), "delete"
    assert cl.task(tid).status_code == 404, "get after delete"
    assert dashboard_counts(cl.get("/api/dashboard").json()).get("total") == 0, "dashboard after delete"


@pytest.mark.api
@pytest.mark.e2e
def test_tc_api_048_a_user_plans_a_week_create_tasks(user, log):
    """TC-API-048 (End-to-end workflow) - A user plans a week: create tasks, complete one, find tasks by
    search, filter and page, and read the dashboard.

    Expected: Search+open → chapter 2 only; Study → both chapters; per_page=2 → at most 2 tasks;
    dashboard total 4, open 3, overdue 0, due soon 2, completed 1 (README.md:25, 27, 33, 47; REQ-15,
    REQ-16, REQ-20; STQA07 s.12).
    """
    cl = user("a048_u")
    study, personal, work = cl.category_id("Study"), cl.category_id("Personal"), cl.category_id("Work")
    ch1 = cl.create_task(title="a048 Read chapter 1", category_id=study, due_date=d(1))
    cl.create_task(title="a048 Read chapter 2", category_id=study, due_date=d(2))
    cl.create_task(title="a048 Gym", category_id=personal, due_date=d(1))
    cl.create_task(title="a048 Report", category_id=work, due_date=d(5))
    cl.set_done(ch1["id"])
    r = cl.get("/api/tasks", params={"q": "Read", "status": "open", "per_page": 100})
    assert titles(r) == {"a048 Read chapter 2"}, f"search+open: {titles(r)}"
    r = cl.get("/api/tasks", params={"category": "Study", "per_page": 100})
    assert titles(r) == {"a048 Read chapter 1", "a048 Read chapter 2"}, f"Study: {titles(r)}"
    r = cl.get("/api/tasks", params={"per_page": 2})
    assert r.status_code == 200 and len(r.json()) <= 2, f"per_page=2: {r.status_code}"
    counts = dashboard_counts(cl.get("/api/dashboard").json())
    expected = {"total": 4, "open": 3, "overdue": 0, "due_soon": 2, "completed": 1}
    assert counts == expected, f"dashboard {counts}, expected {expected}"


@pytest.mark.api
@pytest.mark.web
@pytest.mark.e2e
def test_tc_api_049_a_task_created_through_the_api_can(web_user, log):
    """TC-API-049 (End-to-end workflow) - A task created through the API can be seen, completed and deleted
    through the web pages.

    Expected: Create 201; the web list shows the task; after the web toggle the API shows it done; after
    the web delete the API returns 404; no 5xx (README.md:24-26, 34-37; REQ-09, REQ-13, REQ-14; STQA07
    s.12, s.17 'API integration testing').
    """
    wc = web_user("a049_u")
    t = wc.create_task(title="a049 shared task")
    assert "a049 shared task" in page_text(wc.get("/")), "task not shown on the web list"
    r = wc.post(f"/tasks/{t['id']}/toggle")
    assert r.status_code < 500, f"web toggle: {r.status_code}"
    assert (body(wc.task(t["id"])) or {}).get("done") in (True, 1), "API does not show the task as done"
    r = wc.post(f"/tasks/{t['id']}/delete")
    assert r.status_code < 500, f"web delete: {r.status_code}"
    assert wc.task(t["id"]).status_code == 404, "task still readable after web delete"


@pytest.mark.api
@pytest.mark.web
@pytest.mark.e2e
def test_tc_api_050_one_user_sends_a_badly_formatted_due(web_user, log):
    """TC-API-050 (End-to-end workflow) - One user sends a badly formatted due date through web create, API
    create and API update; the task list keeps working after each step.

    Expected: Each bad date is refused (API: 400) and not stored; 'a050 good' keeps D+2; after every
    step GET /api/tasks and GET / return 200; no 5xx at any step (README.md:34 'YYYY-MM-DD'; REQ-11;
    STQA07 s.10 'Never trust client input', s.16 'graceful failure'; A-4).

    Trace: REQ-11, REQ-12; leads L11, L30
    """
    c = Checks()
    wc = web_user("a050_u")
    good = wc.create_task(title="a050 good", due_date=d(2))

    def lists_ok(after):
        lst = wc.get("/api/tasks", params={"per_page": 100})
        c.no_5xx(lst, f"API list after {after}")
        c.status(lst, 200, f"API list after {after}")
        web = wc.get("/")
        c.no_5xx(web, f"web list after {after}")
        c.status(web, 200, f"web list after {after}")
        return lst

    r = wc.post("/tasks/new", data={"title": "a050 web", "description": "", "category_id": "", "due_date": "31/12/2026"})
    c.no_5xx(r, "web create")
    c.true("a050 web" not in titles(lists_ok("web create")), "web create stored the bad date")
    r = wc.post("/api/tasks", json={"title": "a050 api", "due_date": "2026/12/31"})
    c.no_5xx(r, "API create")
    c.status(r, 400, "API create")
    c.true("a050 api" not in titles(lists_ok("API create")), "API create stored the bad date")
    r = wc.put(f"/api/tasks/{good['id']}", json={"due_date": "tomorrow"})
    c.no_5xx(r, "API update")
    c.status(r, 400, "API update")
    lists_ok("API update")
    g = wc.task(good["id"])
    if c.status(g, 200, "read 'a050 good'"):
        c.true((body(g) or {}).get("due_date") == d(2), f"'a050 good' due date changed to {(body(g) or {}).get('due_date')!r}")
    c.done()
