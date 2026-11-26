"""Stage 7 automated observation checks OC-0## (assumption A-7).

They record behaviour that has no sourced pass/fail rule and always end as skipped
('OBSERVATION recorded'), so they never count as Pass or Fail. Results go to
04_Web_API-style evidence logs in 05_Security_Performance/evidence and to the observation log.
"""
import time

import pytest
from support import body, redact_cookie

pytestmark = [pytest.mark.security, pytest.mark.observation]


def _done(log):
    pytest.skip("OBSERVATION recorded: " + " | ".join(log.observations))


def test_oc_010_server_header(client, user, log):
    """OC-010 (STRIDE-I, observation) - Records the Server header on an HTML page and an API response.

    Records: value of Server (and any X-Powered-By) on GET /login and GET /api/tasks. No source sets a
    rule for version disclosure (oracle gap). OB-11.
    """
    for label, r in (("GET /login", client("anon").get("/login")), ("GET /api/tasks", user("o010_u").get("/api/tasks"))):
        log.observe(f"{label}: Server={r.headers.get('Server')!r}, X-Powered-By={r.headers.get('X-Powered-By')!r}")
    _done(log)


def test_oc_011_cookie_flags_and_transport(client, user, log):
    """OC-011 (STRIDE-I / S, observation) - Records the session cookie attributes on web and API login.

    Records: Set-Cookie attributes (Secure, HttpOnly, SameSite, Expires/Max-Age, Path) after POST /login
    and POST /api/login; the app is served over plain HTTP only (README.md:17), so the HTTPS mitigation
    (STQA08 s.8 'Encryption (HTTPS)') cannot be exercised here. OB-07; G12.
    """
    pre_c = client("register")
    pre_c.api_register("o011_u")
    w = client("web").post("/login", data={"username": "o011_u", "password": "Passw0rd123"})
    a = client("api").api_login("o011_u")
    for label, r in (("web login", w), ("API login", a)):
        log.observe(f"{label}: status {r.status_code}, Set-Cookie {redact_cookie(r.headers.get('Set-Cookie'))}")
    _done(log)


def test_oc_012_cache_headers_on_html_pages(web_user, log):
    """OC-012 (STRIDE-I, observation) - Records caching headers on every HTML page.

    Records: Cache-Control, Pragma and Expires on /, /tasks/new, /tasks/<id>/edit, /dashboard (logged in)
    and /login, /register. No documented rule (lead L26; NFR-01 common expectation). OB-10.
    """
    c = web_user("o012_u")
    task = c.create_task(title="o012 task")
    for path in ("/", "/tasks/new", f"/tasks/{task['id']}/edit", "/dashboard", "/login", "/register"):
        r = c.get(path)
        h = {k: r.headers.get(k) for k in ("Cache-Control", "Pragma", "Expires")}
        log.observe(f"{path}: status {r.status_code}, {h}")
    _done(log)


def test_oc_013_login_error_for_unknown_user_vs_wrong_password(client, log):
    """OC-013 (STRIDE-I, observation) - Records whether login errors differ for an unknown user.

    Records: status and message of API and web login for (a) an existing user with a wrong password,
    (b) a username that does not exist. No STQA08 rule on account enumeration (oracle gap).
    """
    client("register").api_register("o013_u")
    for label, name in (("existing user, wrong password", "o013_u"), ("unknown user", "o013_nobody")):
        api = client(f"api {label}").api_login(name, "WrongPass99")
        web = client(f"web {label}").post("/login", data={"username": name, "password": "WrongPass99"})
        msg = "Invalid username or password." in web.text
        log.observe(f"{label}: API {api.status_code} {body(api)}; web {web.status_code}, generic message shown={msg}")
    _done(log)


def test_oc_014_per_page_all_tasks(user, log):
    """OC-014 (STRIDE-D, observation) - Records response size and time of per_page=-1 with 200 own tasks.

    Records: number of tasks, bytes and elapsed time for the default page and for per_page=-1 (returns
    everything, OB-03). No documented limit (lead L16; oracle gap).
    """
    c = user("o014_u")
    for i in range(200):
        c.create_task(title=f"o014 task {i:03d}")
    for label, params in (("default", {}), ("per_page=-1", {"per_page": -1})):
        t0 = time.monotonic()
        r = c.get("/api/tasks", params=params)
        ms = 1000 * (time.monotonic() - t0)
        n = len(body(r) or []) if isinstance(body(r), list) else "n/a"
        log.observe(f"{label}: status {r.status_code}, tasks {n}, {len(r.content)} bytes, {ms:.0f} ms")
    _done(log)
