"""Web application layer: session & cookie, navigation & redirect, error handling (automated TC-WEB-012..023).

Generated from the Stage 6 test design; one test function per automated test case,
named after its ID. Expected results come from the oracle (A-4: README -> STQA07 ->
RFC 9110), never from the app code. A failing test is a finding about the app;
expected values are never adjusted to the code.
"""
import pytest

from support import (PW, Checks, access_refused, body, d, dashboard_counts, internals_shown, is_json,
                     is_redirect, page_text, pre, redact_cookie, titles, visible_text, web_dashboard_counts)



@pytest.mark.web
@pytest.mark.session
def test_tc_web_012_session_states_logged_out_login_logged_in(client, log):
    """TC-WEB-012 (State transition (Logged out → Logged in → Logged out)) - Session states: logged out →
    login → logged in → logout → logged out, checked on a web page and an API call.

    Expected: Logged out: / refuses access and shows no task data (redirect or 401; destination
    recorded, decision G2). Login sets a cookie; / returns 200 on repeated requests and /api/tasks
    returns 200 (STQA07 s.15 'staying logged in after refreshing'). Logout removes or expires the cookie
    in the client (STQA07 s.15 'verifying that cookies are created, deleted … correctly'); afterwards /
    refuses access and /api/tasks returns 401 (README.md:24, 29; REQ-05, REQ-06, REQ-07; STQA07 s.16
    'logout behavior'). The client obeys the logout response; re-sending a cookie saved before logout
    (session replay) is Stage 7 (lead L39). Cookie flags recorded for Stage 7.

    Trace: REQ-05, REQ-06, REQ-07; leads L39
    """
    c = Checks()
    pre(client("register").api_register("w012_u"), 201, "register w012_u")
    cl = client("w012")
    r = cl.get("/")
    c.true(access_refused(r) and "My Tasks" not in r.text, f"logged out: / returned {r.status_code} without refusing")
    log.observe(f"logged out: / -> {r.status_code}, Location {r.headers.get('Location')!r} (G2, recorded)")
    r = cl.web_login("w012_u")
    c.no_5xx(r, "login")
    names = [k for k, v in cl.cookies.items() if v]
    c.true(names, "login set no cookie")
    log.observe(f"Set-Cookie at web login (flags for Stage 7): {redact_cookie(r.headers.get('Set-Cookie', ''))}")
    for i in (1, 2):
        c.status(cl.get("/"), 200, f"task list, request {i} after login")
    c.status(cl.get("/api/tasks"), 200, "API call while logged in")
    r = cl.get("/logout")
    c.no_5xx(r, "logout")
    log.observe(f"Set-Cookie at logout: {redact_cookie(r.headers.get('Set-Cookie', ''))}")
    left = [k for k in names if cl.cookies.get(k)]
    c.true(not left, f"cookie(s) {left} still set in the client after logout")
    r = cl.get("/")
    c.true(access_refused(r), f"after logout / returned {r.status_code} without refusing")
    c.status(cl.get("/api/tasks"), 401, "API call after logout")
    c.done()


@pytest.mark.web
@pytest.mark.session
def test_tc_web_015_two_clients_logged_in_as_the_same(client, log):
    """TC-WEB-015 (Session & cookie testing (multiple login handling)) - Two clients logged in as the same
    user work independently, and logging in as another user switches the client.

    Expected: Hard: both logins work (200 on /; REQ-05); B sees the task created by A (same account);
    after A logs out, A refuses access (REQ-06); B's own normal requests (GET /, GET /api/tasks) return
    no 5xx (decision G11); after B logs in as w015_b, B acts as w015_b (task list empty). Recorded only:
    whether A's logout also ends B's session (G11). STQA07 s.16 'multiple login handling'.
    """
    c = Checks()
    for name in ("w015_a", "w015_b"):
        pre(client("register").api_register(name), 201, f"register {name}")
    a, b = client("A"), client("B")
    for who, cl in (("A", a), ("B", b)):
        cl.web_login("w015_a")
        c.status(cl.get("/"), 200, f"client {who} after login")
    a.create_task(title="w015 shared")
    c.true("w015 shared" in titles(b.get("/api/tasks", params={"per_page": 100})), "client B does not see the task of the same account")
    a.get("/logout")
    c.true(access_refused(a.get("/")), "client A still has access after logout")
    for path in ("/", "/api/tasks"):
        rb = b.get(path)
        c.no_5xx(rb, f"client B {path} after A logged out")
        log.observe(f"client B {path} after A logged out -> {rb.status_code} (G11, recorded)")
    b.web_login("w015_b")
    lst = b.get("/api/tasks", params={"per_page": 100})
    c.status(lst, 200, "client B as w015_b")
    c.true(titles(lst) == set(), "client B does not act as w015_b after switching user")
    c.done()


@pytest.mark.web
@pytest.mark.navigation
def test_tc_web_016_every_protected_web_route_refuses_a_logged(client, user, log):
    """TC-WEB-016 (EP (logged-out class) / Navigation & redirect) - Every protected web route refuses a
    logged-out client and changes nothing.

    Expected: Hard: each response refuses access (a redirect or 401/403) and contains no task data
    (REQ-07; README.md:24-27; STQA07 s.13 401, s.16 'Navigation & Redirect Testing'; decision G2); the
    owner's task is unchanged (title, not done). Recorded only: the redirect destination (G2).
    """
    c = Checks()
    owner = user("w016_owner")
    t = owner.create_task(title="w016 owned", due_date=d(2))
    tid = t["id"]
    anon = client("anon")
    for method, path, form in [("GET", "/", None), ("GET", "/tasks/new", None), ("GET", f"/tasks/{tid}/edit", None),
                               ("GET", "/dashboard", None), ("POST", "/tasks/new", {"title": "w016 anon"}),
                               ("POST", f"/tasks/{tid}/edit", {"title": "w016 changed"}),
                               ("POST", f"/tasks/{tid}/toggle", None), ("POST", f"/tasks/{tid}/delete", None)]:
        r = anon.request(method, path, data=form) if form else anon.request(method, path)
        c.true(access_refused(r), f"{method} {path}: status {r.status_code}, access not refused")
        c.true("w016 owned" not in r.text, f"{method} {path}: task data returned")
        log.observe(f"{method} {path} -> {r.status_code}, Location {r.headers.get('Location')!r} (G2, recorded)")
    g = owner.task(tid)
    if c.status(g, 200, "owner reads the task"):
        b = body(g) or {}
        c.true(b.get("title") == "w016 owned" and b.get("done") in (False, 0), f"task changed: {b}")
    c.done()


@pytest.mark.web
@pytest.mark.navigation
def test_tc_web_017_every_web_action_ends_on_a_page(client, log):
    """TC-WEB-017 (Navigation & redirect testing) - Every web action ends on a page that loads and shows
    the result of the action.

    Expected: Each chain ends in a 200 page, never 404 or 5xx (STQA07 s.15 'no 404', s.16 'redirect
    behavior'); after create and edit the task list shows the new title, after toggle the task is done,
    after delete it is gone (README.md:25-26; REQ-09, 12, 13, 14). Redirect targets are recorded (oracle
    gap G2).
    """
    c = Checks()
    cl = client("w017")

    def step(what, resp):
        final = cl.follow(resp)
        log.observe(f"{what}: {resp.status_code} -> Location {resp.headers.get('Location')!r} -> final {final.status_code} {final.url}")
        c.status(final, 200, f"{what}: final page")
        return final

    def task_id(title):
        lst = cl.get("/api/tasks", params={"per_page": 100})
        c.status(lst, 200, "task list")
        return next((t.get("id") for t in (body(lst) or []) if t.get("title") == title), None)

    step("register", cl.post("/register", data={"username": "w017_u", "password": PW}))
    step("logout", cl.get("/logout"))
    step("login", cl.web_login("w017_u"))
    final = step("create", cl.post("/tasks/new", data={"title": "w017 task", "description": "", "category_id": "", "due_date": ""}))
    c.true("w017 task" in page_text(final), "created task not shown after create")
    tid = task_id("w017 task")
    if c.true(tid is not None, "created task not found through the API"):
        final = step("edit", cl.post(f"/tasks/{tid}/edit", data={"title": "w017 edited", "description": "", "category_id": "", "due_date": ""}))
        c.true("w017 edited" in page_text(final), "edited title not shown after edit")
        step("toggle", cl.post(f"/tasks/{tid}/toggle"))
        c.true((body(cl.task(tid)) or {}).get("done") in (True, 1), "task not done after toggle")
        final = step("delete", cl.post(f"/tasks/{tid}/delete"))
        c.true("w017 edited" not in page_text(final), "deleted task still shown")
    step("logout at the end", cl.get("/logout"))
    c.done()


@pytest.mark.web
@pytest.mark.error_handling
def test_tc_web_019_web_routes_refuse_an_unsupported_method_with(web_user, log):
    """TC-WEB-019 (Error guessing (wrong HTTP method)) - Web routes refuse an unsupported method with 405
    and change nothing.

    Expected: 405 Method Not Allowed with an Allow header (RFC 9110 §15.5.6); the task still exists and
    is not done; the client is still logged in.
    """
    c = Checks()
    wc = web_user("w019_u")
    t = wc.create_task(title="w019 task")
    for method, path in [("GET", f"/tasks/{t['id']}/toggle"), ("GET", f"/tasks/{t['id']}/delete"), ("POST", "/logout"),
                         ("POST", "/dashboard"), ("PUT", "/tasks/new"), ("DELETE", "/")]:
        r = wc.request(method, path)
        c.status(r, 405, f"{method} {path}")
        c.true("Allow" in r.headers, f"{method} {path}: no Allow header")
    g = wc.task(t["id"])
    if c.status(g, 200, "task still readable (and still logged in)"):
        c.true((body(g) or {}).get("done") in (False, 0), "task was toggled")
    c.done()


@pytest.mark.web
@pytest.mark.error_handling
def test_tc_web_020_web_task_routes_with_an_id_that(web_user, log):
    """TC-WEB-020 (EP (non-existent / invalid id)) - Web task routes with an id that does not exist fail
    gracefully and change nothing.

    Expected: 404 Not Found (STQA07 s.13; RFC 9110 §15.5.5), or a redirect back to the task list without
    change – recorded as observation (A-4: unusual but valid); never 5xx (STQA07 s.16 'graceful
    failure'); 'w020 mine' unchanged.
    """
    c = Checks()
    wc = web_user("w020_u")
    t = wc.create_task(title="w020 mine")
    for method, path, form in [("GET", "/tasks/999999/edit", None), ("POST", "/tasks/999999/edit", {"title": "x"}),
                               ("POST", "/tasks/999999/toggle", None), ("POST", "/tasks/999999/delete", None),
                               ("GET", "/tasks/abc/edit", None)]:
        r = wc.request(method, path, data=form) if form else wc.request(method, path)
        c.no_5xx(r, f"{method} {path}")
        if is_redirect(r):
            log.observe(f"{method} {path}: redirect to {r.headers.get('Location')!r} instead of 404 (A-4 observation)")
        else:
            c.status(r, 404, f"{method} {path}")
    g = body(wc.task(t["id"])) or {}
    c.true(g.get("title") == "w020 mine" and g.get("done") in (False, 0), f"own task changed: {g}")
    c.done()


@pytest.mark.web
def test_tc_web_021_the_web_task_list_handles_unknown_filter(web_user, log):
    """TC-WEB-021 (EP (unknown filter values)) - The web task list handles unknown filter values without
    errors and without showing tasks that contradict the filter.

    Expected: Hard: no 5xx for any value (decision G8; A-4); for status=DONE no task that is not done is
    returned (README.md:25 status open/done; REQ-15). Recorded only: the result for category=Nope,
    status=closed and status=DONE, and the empty search (G8).
    """
    c = Checks()
    wc = web_user("w021_u")
    wc.create_task(title="w021 work open", category_id=wc.category_id("Work"))
    done = wc.create_task(title="w021 study done", category_id=wc.category_id("Study"))
    wc.set_done(done["id"])
    both = ("w021 work open", "w021 study done")
    for params in [{"category": "Nope"}, {"status": "closed"}, {"status": "DONE"}, {"q": ""}]:
        r = wc.get("/", params=params)
        c.no_5xx(r, f"{params}")
        shown = sorted(t for t in both if t in page_text(r))
        log.observe(f"{params}: status {r.status_code}, shows {shown} (G8, recorded)")
        if params.get("status") == "DONE":
            c.true("w021 work open" not in shown, "status=DONE shows a task that is not done")
    c.done()


@pytest.mark.web
@pytest.mark.error_handling
def test_tc_web_022_404_and_405_error_pages_give_a(web_user, log):
    """TC-WEB-022 (Error handling testing) - 404 and 405 error pages give a readable message and expose no
    internal details.

    Expected: 404, 404, 405 with a human-readable error text and no traceback, source code, file path or
    configuration value (STQA07 s.16 'proper error messages, no sensitive data exposed'; RFC 9110
    §15.5.5, §15.5.6).

    Trace: NFR-02; leads L33
    """
    c = Checks()
    wc = web_user("w022_u")
    t = wc.create_task(title="w022 task")
    for path, expected in [("/no-such-page", 404), ("/tasks/abc/edit", 404), (f"/tasks/{t['id']}/toggle", 405)]:
        r = wc.get(path)
        c.status(r, expected, path)
        c.true(len(visible_text(r)) > 0, f"{path}: empty error page")
        c.true(not internals_shown(r), f"{path}: page shows {internals_shown(r)}")
        log.observe(f"{path}: error page text: {visible_text(r)[:150]!r}")
    c.done()


@pytest.mark.web
@pytest.mark.api
@pytest.mark.error_handling
def test_tc_web_023_error_responses_to_bad_input_expose_no(client, user, web_user, log):
    """TC-WEB-023 (Error handling testing / Error guessing) - Error responses to bad input expose no
    internal details.

    Expected: Hard: no error response shows a traceback, debugger, source code or configuration value
    (STQA07 s.16 'Error Handling Testing … no sensitive data exposed'; s.10 'Return meaningful but safe
    error messages'). A failure is a defect logged in Stage 6B; its security impact is rated in Stage 7
    (lead L13). Any 5xx is also a defect of the functional TC that owns that input (A-4).

    Trace: NFR-01; leads L13, L28, L30, L31
    """
    c = Checks()
    responses = []
    u1 = user("w023_1")
    responses.append(u1.post("/api/tasks", data='["x"]', headers={"Content-Type": "application/json"}))
    u2 = web_user("w023_2")
    responses.append(u2.post("/api/tasks", json={"title": "w023 date", "due_date": "2026-02-29"}))
    responses += [u2.get("/api/tasks"), u2.get("/")]
    u3 = user("w023_3")
    u3.create_task(title="Mum's call")
    responses.append(u3.get("/api/tasks", params={"q": "Mum's"}))
    u4 = user("w023_4")
    t = u4.create_task(title="w023 title")
    responses.append(u4.put(f"/api/tasks/{t['id']}", json={"title": None}))
    responses.append(client("anon").get("/no-such-page"))
    for r in responses:
        if r.status_code >= 400:
            shown = internals_shown(r)
            c.true(not shown, f"{r.request.method} {r.request.url}: status {r.status_code} shows {shown}")
    log.observe("statuses: " + ", ".join(f"{r.request.method} {r.request.path_url} {r.status_code}" for r in responses))
    c.done()
