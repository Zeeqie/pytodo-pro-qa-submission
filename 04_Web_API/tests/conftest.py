"""Fixtures and safety guard for the Stage 6 web/API tests.

Safety rule (decision Q3): every request goes to a hash-checked DISPOSABLE COPY of
the app with a fresh database, never to the live ../pytodo-pro app. Before the
first test runs, the guard checks that
  1. the base URL is local (127.0.0.1 / localhost),
  2. the copy folder exists and is not the live app folder,
  3. every process listening on the port runs from the copy folder,
  4. the copy matches the app baseline (MODIFIED 0, DELETED 0, NEW only runtime files),
  5. the copy's database is fresh (0 users, 0 tasks).
If any check fails, the run stops before a single request is sent.
`pytest --collect-only` never runs the guard (no test is executed).

Environment variables:
  PYTODO_BASE_URL  default http://127.0.0.1:5000
  STAGE6_APP_DIR   default <workspace>/tools_out/stage6_app

Evidence: one request/response log per test case or observation check and run,
04_Web_API/evidence/EV_<TC-ID or OC-ID>_<date>_<a|b|...>.log.
Werkzeug debug pages are never written into the repository: their raw HTML goes to
<workspace>/tools_out/stage6/ (decision Q8) and the log keeps only a pointer.
"""
import os
import re
import sqlite3
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

import pytest
import requests

from support import PW, REDIRECT_CODES, internals_shown, message_words, pre, redact_cookie

sys.dont_write_bytecode = True

STAGE_DIR = Path(__file__).resolve().parents[1]          # 04_Web_API
REPO_ROOT = STAGE_DIR.parent                              # pytodo-pro-qa
WORKSPACE = REPO_ROOT.parent                              # STQA_Project
LIVE_APP = (WORKSPACE / "pytodo-pro").resolve()
VERIFY = REPO_ROOT / "07_Test_Management" / "app_baseline" / "verify_app_integrity.py"
EVIDENCE_DIR = STAGE_DIR / "evidence"
OUTSIDE_DIR = WORKSPACE / "tools_out" / "stage6"
RUNTIME_NEW = ("pytodo_pro.db", "__pycache__/")

BASE_URL = os.environ.get("PYTODO_BASE_URL", "http://127.0.0.1:5000").rstrip("/")
APP_DIR = Path(os.environ.get("STAGE6_APP_DIR", WORKSPACE / "tools_out" / "stage6_app")).resolve()


# ----------------------------------------------------------------------------- guard

def _stop(reason):
    pytest.exit(f"Stage 6 guard: {reason}. No request was sent.", returncode=3)


def _listening_pids(port):
    out = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"],
                         capture_output=True, text=True).stdout
    return sorted(set(out.split()))


def _cwd(pid):
    out = subprocess.run(["lsof", "-a", "-p", pid, "-d", "cwd", "-Fn"],
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("n"):
            return Path(line[1:]).resolve()
    return None


def _check_copy_integrity():
    out = subprocess.run([sys.executable, "-B", str(VERIFY), "verify", "--app", str(APP_DIR)],
                         capture_output=True, text=True).stdout
    modified = re.search(r"MODIFIED:\s+(\d+)", out)
    deleted = re.search(r"DELETED:\s+(\d+)", out)
    if not (modified and deleted) or modified.group(1) != "0" or deleted.group(1) != "0":
        _stop(f"the app copy does not match the baseline:\n{out}")
    new_section = out.split("[NEW]", 1)[1] if "[NEW]" in out else ""
    for line in new_section.splitlines():
        name = line.strip()
        if name and name != "(none)" and not name.startswith(RUNTIME_NEW):
            _stop(f"unexpected new file in the app copy: {name}")


def _check_fresh_db():
    db = APP_DIR / "pytodo_pro.db"
    if not db.is_file():
        _stop(f"no database in the copy ({db}); start the copy with python app.py first")
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        users = con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        tasks = con.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    finally:
        con.close()
    if users or tasks:
        _stop(f"database is not fresh ({users} users, {tasks} tasks); make a new copy for this run")


@pytest.fixture(scope="session", autouse=True)
def stage6_guard():
    url = urlsplit(BASE_URL)
    if url.hostname not in ("127.0.0.1", "localhost"):
        _stop(f"base URL {BASE_URL} is not local")
    if not APP_DIR.is_dir():
        _stop(f"app copy folder {APP_DIR} does not exist")
    if APP_DIR == LIVE_APP or LIVE_APP in APP_DIR.parents:
        _stop("STAGE6_APP_DIR points at the live app folder")
    pids = _listening_pids(url.port or 80)
    if not pids:
        _stop(f"nothing is listening on port {url.port}; start the app copy first")
    for pid in pids:
        cwd = _cwd(pid)
        if cwd != APP_DIR:
            _stop(f"process {pid} on port {url.port} runs from {cwd}, not from the copy {APP_DIR}")
    _check_copy_integrity()
    _check_fresh_db()
    yield


# ----------------------------------------------------------------------------- evidence log

def _tc_id(node_name):
    m = re.match(r"test_tc_(api|web)_(\d{3})", node_name)
    if m:
        return f"TC-{m.group(1).upper()}-{m.group(2)}"
    m = re.match(r"test_oc_(\d{3})", node_name)
    return f"OC-{m.group(1)}" if m else node_name


class ExchangeLog:
    """Request/response capture for one test case (the brief's 'expected versus actual')."""

    def __init__(self, tc_id):
        self.tc_id = tc_id
        self.lines = []
        self.observations = []
        self.count = 0

    def add(self, label, resp):
        self.count += 1
        req = resp.request
        self.lines.append(f"--- #{self.count} [{label}] {req.method} {req.url}")
        for k, v in req.headers.items():
            if k.lower() == "cookie":
                v = "<session cookie sent, value redacted>"
            self.lines.append(f"> {k}: {v}")
        if req.body:
            raw = req.body.decode("utf-8", "replace") if isinstance(req.body, bytes) else str(req.body)
            self.lines.append(f"> body: {raw[:2000]}")
        self.lines.append(f"< status: {resp.status_code} {resp.reason}")
        for k, v in resp.headers.items():
            if k.lower() == "set-cookie":
                v = redact_cookie(v)
            self.lines.append(f"< {k}: {v}")
        if internals_shown(resp):
            OUTSIDE_DIR.mkdir(parents=True, exist_ok=True)
            raw_file = OUTSIDE_DIR / f"{self.tc_id}_{date.today().isoformat()}_{self.count}.html"
            raw_file.write_text(resp.text, encoding="utf-8")
            self.lines.append(f"< body: [debug/traceback page - raw HTML kept outside the repo: {raw_file}]")
        else:
            self.lines.append(f"< body: {resp.text[:3000]}")

    def observe(self, text):
        self.observations.append(text)
        self.lines.append(f"*** OBSERVATION: {text}")

    def write(self, outcome):
        EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
        # _a for the first run of the day, _b for a re-run, ... (earlier logs are never overwritten)
        stem = f"EV_{self.tc_id}_{date.today().isoformat()}"
        letter = next(ch for ch in "abcdefghijklmnopqrstuvwxyz"
                      if not (EVIDENCE_DIR / f"{stem}_{ch}.log").exists())
        path = EVIDENCE_DIR / f"{stem}_{letter}.log"
        header = [f"{self.tc_id} - run {date.today().isoformat()} - base URL {BASE_URL} - outcome {outcome}"]
        path.write_text("\n".join(header + self.lines) + "\n", encoding="utf-8")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":
        item.stage6_outcome = rep.outcome
    # Assumption A-5 smoke test: if it does not pass, web-login tests are reported Blocked (A-6).
    if "smoke" in item.keywords and (rep.failed or (rep.when == "call" and rep.skipped)):
        item.config.stage6_a5_failed = True


@pytest.fixture
def log(request):
    xlog = ExchangeLog(_tc_id(request.node.name))
    yield xlog
    for text in xlog.observations:
        request.node.user_properties.append(("observation", text))
    xlog.write(getattr(request.node, "stage6_outcome", "error in setup"))


# ----------------------------------------------------------------------------- HTTP client

class Client(requests.Session):
    """requests.Session that never follows redirects on its own and logs every exchange."""

    def __init__(self, xlog, label):
        super().__init__()
        self.xlog = xlog
        self.label = label
        self.headers["User-Agent"] = "pytodo-qa-stage6"

    def request(self, method, url, **kw):
        kw.setdefault("allow_redirects", False)
        kw.setdefault("timeout", 15)
        if url.startswith("/"):
            url = BASE_URL + url
        resp = super().request(method, url, **kw)
        self.xlog.add(self.label, resp)
        return resp

    def get(self, url, **kw):
        kw.setdefault("allow_redirects", False)
        return self.request("GET", url, **kw)

    def options(self, url, **kw):
        kw.setdefault("allow_redirects", False)
        return self.request("OPTIONS", url, **kw)

    # -- convenience steps (each one is one logged request)
    def api_register(self, username, password=PW):
        return self.post("/api/register", json={"username": username, "password": password})

    def api_login(self, username, password=PW):
        return self.post("/api/login", json={"username": username, "password": password})

    def web_login(self, username, password=PW):
        return self.post("/login", data={"username": username, "password": password})

    def message_added(self, resp, submitted=()):
        """Decision G5 'error shown': words on the page after a refused submit that a fresh GET of
        the same page does not show (an inline error or a one-time message), after removing every
        submitted value from both pages (support.message_words). Empty set = no message."""
        final = self.follow(resp)
        clean = self.get(final.url)
        return message_words(final.text, clean.text, list(submitted))

    def follow(self, resp, max_hops=5):
        """Follow a redirect chain step by step (each hop logged); return the final response."""
        hops = 0
        while resp.status_code in REDIRECT_CODES and resp.headers.get("Location") and hops < max_hops:
            resp = self.get(resp.headers["Location"])
            hops += 1
        return resp

    def create_task(self, **fields):
        """Precondition step: create a task through the API and return its JSON object."""
        payload = {k: v for k, v in fields.items() if v is not None}
        resp = pre(self.post("/api/tasks", json=payload), 201, f"create task {payload.get('title')!r}")
        return resp.json()

    def task(self, task_id):
        return self.get(f"/api/tasks/{task_id}")

    def tasks(self):
        """Precondition step: all tasks of the logged-in user (per_page=100)."""
        return pre(self.get("/api/tasks", params={"per_page": 100}), 200, "list tasks").json()

    def set_done(self, task_id, done=True):
        return pre(self.put(f"/api/tasks/{task_id}", json={"done": done}), 200, f"set done={done}")

    def category_id(self, name):
        cats = pre(self.get("/api/categories"), 200, "read categories").json()
        for c in cats:
            if c.get("name") == name:
                return c.get("id")
        pytest.skip(f"BLOCKED (A-6): precondition failed - category {name!r} not listed")


@pytest.fixture
def client(log):
    """Factory: client(label) -> new anonymous client with its own cookie jar."""
    made = []

    def make(label="anon"):
        c = Client(log, label)
        made.append(c)
        return c

    yield make
    for c in made:
        c.close()


@pytest.fixture
def user(client):
    """Factory: user(name) -> client logged in through POST /api/login.

    Registration and login are separate requests on separate clients, so no test
    relies on being logged in automatically after registration (oracle gap G1).
    """

    def make(username, password=PW):
        pre(client(f"register {username}").api_register(username, password), 201, f"register {username}")
        c = client(username)
        pre(c.api_login(username, password), 200, f"API login {username}")
        return c

    return make


@pytest.fixture
def web_user(client, request):
    """Factory: web_user(name) -> client logged in through the web login form (POST /login).

    Depends on assumption A-5 (one session cookie for web and API): if the smoke test
    TC-WEB-001 did not pass, the test is reported Blocked (A-6).
    """

    def make(username, password=PW):
        if getattr(request.config, "stage6_a5_failed", False):
            pytest.skip("BLOCKED (A-6): A-5 smoke test TC-WEB-001 did not pass")
        pre(client(f"register {username}").api_register(username, password), 201, f"register {username}")
        c = client(f"{username} (web)")
        r = c.web_login(username, password)
        if r.status_code >= 400:
            pytest.skip(f"BLOCKED (A-6): precondition failed - web login {username}: status {r.status_code}")
        pre(c.get("/"), 200, f"task list after web login {username}")
        return c

    return make
