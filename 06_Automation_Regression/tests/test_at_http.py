"""Stage 8 automated tests at HTTP level (pytest + requests) – AT-001..003, 005..008, 010..017.

Each test automates one manual test case through the same web form routes and pages the tester
used. Expected Results are copied from the frozen TestCases row; no new oracle. Preconditions are
built in fixtures, so a setup problem is reported as an error and is never hidden by an xfail.
"""
import pytest
from support import Checks

from aut_support import (d, nav_user, row, rows, task_id, titles_on_page, toggle, web_create,
                         web_dashboard_counts, web_edit)

pytestmark = pytest.mark.http


def _setup_create(c, title, **fields):
    """Fixture helper: create a task through the web form and confirm it exists (setup)."""
    web_create(c, title, **fields)
    if row(c.get("/"), title) is None:
        raise RuntimeError(f"setup: task {title!r} was not created")
    return task_id(c, title)


# ---------------------------------------------------------------- registration / login

def test_at_001_username_spaces_are_stripped(client):
    """AT-001 automates TC-BB-009 - Leading/trailing spaces in username are ignored.

    Expected (frozen, TestCases row TC-BB-009): Account created as 'qa_trim'; login with 'qa_trim'
    succeeds

    Source: TC-BB-009; REQ-01, REQ-02. Test data: username: '  qa_trim  ' (2 spaces each side) |
    password: Valid12345.
    """
    c1 = client("browser 1")
    reg = c1.post("/register", data={"username": "  qa_trim  ", "password": "Valid12345"})
    page = c1.follow(reg)
    chk = Checks()
    chk.true(nav_user(page) == "qa_trim", f"after registration the account shows as {nav_user(page)!r}")
    c1.get("/logout")
    c2 = client("browser 2")
    page2 = c2.follow(c2.post("/login", data={"username": "qa_trim", "password": "Valid12345"}))
    chk.true(nav_user(page2) == "qa_trim", f"login with 'qa_trim' did not succeed (user {nav_user(page2)!r})")
    chk.done()


@pytest.fixture
def duplicate_alice(client):
    """TC-BB-001 + TC-BB-013 state: qa_alice/Alice12345 and a second qa_alice/Other12345."""
    first = client("register qa_alice")
    if not first.post("/register", data={"username": "qa_alice", "password": "Alice12345"}).is_redirect:
        raise RuntimeError("setup: first qa_alice not registered")
    second = client("register duplicate qa_alice")
    r = second.post("/register", data={"username": "qa_alice", "password": "Other12345"})
    if not r.is_redirect:
        pytest.skip("BLOCKED (A-6): TC-BB-013 passed (duplicate refused) - precondition not met")


@pytest.mark.regression
def test_at_002_duplicate_account_can_log_in(client, duplicate_alice):
    """AT-002 automates TC-BB-022 - If a duplicate account exists, each account is still usable.

    Expected (frozen, TestCases row TC-BB-022): Logs into the second account (its own, empty task
    list). If TC-BB-013 passed, mark this Blocked: 'precondition not met'

    Source: TC-BB-022; REQ-04, REQ-05. Test data: qa_alice / Other12345.

    Known open defect at automation time: DEF-002 (strict xfail via known_defects.json).
    """
    c = client("login second qa_alice")
    resp = c.post("/login", data={"username": "qa_alice", "password": "Other12345"})
    page = c.follow(resp)
    chk = Checks()
    chk.true(resp.is_redirect and nav_user(page) == "qa_alice",
             f"login as the second qa_alice failed (status {resp.status_code}, page user {nav_user(page)!r})")
    chk.true(rows(page) == [], "the second account's task list is not empty")
    chk.done()


# ---------------------------------------------------------------- create / edit / toggle

@pytest.mark.regression
def test_at_003_create_task_with_all_fields(web_user):
    """AT-003 automates TC-BB-023 - Create a task with all fields filled.

    Expected (frozen, TestCases row TC-BB-023): Task appears in list with category Study and urgency
    'Upcoming'

    Source: TC-BB-023; REQ-09, REQ-19. Test data: title: Submit STQA report | description: Group
    project | category: Study | due: D+5.
    """
    c = web_user("at003_alice")
    page = web_create(c, "Submit STQA report", description="Group project",
                      category_id=str(c.category_id("Study")), due_date=d(5))
    r = row(page, "Submit STQA report")
    assert r is not None, "task not in the list"
    assert (r["category"], r["urgency"]) == ("Study", "Upcoming"), f"row shows {r}"


def test_at_005_create_task_with_title_only(web_user):
    """AT-005 automates TC-BB-028 - Create a task with only a title.

    Expected (frozen, TestCases row TC-BB-028): Task saved; no category shown; urgency 'No due date'

    Source: TC-BB-028; REQ-09, REQ-19. Test data: title: No extras | category: empty/none option (if
    the form has none, record that in Actual) | due: empty.
    """
    c = web_user("at005_alice")
    page = web_create(c, "No extras")
    r = row(page, "No extras")
    assert r is not None, "task not saved"
    assert r["category"] in ("", "—"), f"a category is shown: {r['category']!r}"
    assert r["urgency"] == "No due date", f"urgency {r['urgency']!r}"


@pytest.fixture
def report_v2(web_user):
    """State after TC-BB-029: 'Submit STQA report v2', Work, due D+1."""
    c = web_user("at006_alice")
    tid = _setup_create(c, "Submit STQA report v2", category_id=str(c.category_id("Work")), due_date=d(1))
    return c, tid


@pytest.mark.regression
def test_at_006_edit_title_to_spaces_is_rejected(report_v2):
    """AT-006 automates TC-BB-030 - Editing a title to only spaces is rejected.

    Expected (frozen, TestCases row TC-BB-030): Change rejected with an error; original title
    'Submit STQA report v2' kept

    Source: TC-BB-030; REQ-10. Test data: title: '   ' (3 spaces).

    Known open defect at automation time: DEF-003 (strict xfail via known_defects.json).
    """
    c, tid = report_v2
    resp = web_edit(c, tid, title="   ")
    message = c.message_added(resp, submitted=["   "])
    title_now = c.task(tid).json().get("title")
    chk = Checks()
    chk.true(bool(message), "no error message shown for the 3-space title")
    chk.true(title_now == "Submit STQA report v2", f"original title not kept (now {title_now!r})")
    chk.done()


@pytest.fixture
def done_task(web_user):
    """A done task without a due date (state after TC-BB-032)."""
    c = web_user("at007_alice")
    tid = _setup_create(c, "Reopen me")
    toggle(c, tid)
    if not row(c.get("/"), "Reopen me")["done"]:
        raise RuntimeError("setup: task could not be marked done")
    return c, tid


@pytest.mark.regression
def test_at_007_reopen_a_done_task(done_task):
    """AT-007 automates TC-BB-033 - Reopen a done task.

    Expected (frozen, TestCases row TC-BB-033): Task open again; urgency back to 'No due date';
    appears under status = open

    Source: TC-BB-033; REQ-13. Test data: -.
    """
    c, tid = done_task
    page = toggle(c, tid)
    r = row(page, "Reopen me")
    chk = Checks()
    chk.true(r is not None and not r["done"], "task is not open again")
    chk.true(r is not None and r["urgency"] == "No due date", f"urgency {r and r['urgency']!r}")
    chk.true("Reopen me" in titles_on_page(c.get("/", params={"category": "", "status": "open", "q": ""})),
             "task does not appear under status = open")
    chk.done()


@pytest.fixture
def late_task(web_user):
    """'Late task' due D-1."""
    c = web_user("at008_alice")
    return c, _setup_create(c, "Late task", due_date=d(-1))


@pytest.mark.regression
def test_at_008_done_label_wins_over_overdue(late_task):
    """AT-008 automates TC-BB-034 - A done task shows 'Done' even if overdue.

    Expected (frozen, TestCases row TC-BB-034): Before: 'Overdue'. After: 'Done'

    Source: TC-BB-034; REQ-13, REQ-19. Test data: Create task 'Late task' due D-1.
    """
    c, tid = late_task
    before = row(c.get("/"), "Late task")["urgency"]
    after = row(toggle(c, tid), "Late task")["urgency"]
    assert (before, after) == ("Overdue", "Done"), f"before {before!r}, after {after!r}"


# ---------------------------------------------------------------- filters and search (qa_filter dataset)

@pytest.fixture
def qa_filter(web_user, request):
    """TC-BB-037 setup: 'Report Q4' (Work, open), 'Report draft' (Work, done), 'Buy milk'
    (Personal, open), 'Read chapter 5' (Study, done)."""
    c = web_user(f"qa_filter_{request.node.originalname[8:11]}", "Filter1234")
    ids = {}
    for title, cat in (("Report Q4", "Work"), ("Report draft", "Work"),
                       ("Buy milk", "Personal"), ("Read chapter 5", "Study")):
        ids[title] = _setup_create(c, title, category_id=str(c.category_id(cat)))
    for title in ("Report draft", "Read chapter 5"):
        toggle(c, ids[title])
    return c


def _shown(c, category="", status="", q=""):
    return titles_on_page(c.get("/", params={"category": category, "status": status, "q": q}))


@pytest.mark.regression
def test_at_010_filter_by_category(qa_filter):
    """AT-010 automates TC-BB-037 - Filter by category.

    Expected (frozen, TestCases row TC-BB-037): Only 'Report Q4' and 'Report draft' shown

    Source: TC-BB-037; REQ-15. Test data: category: Work.
    """
    assert _shown(qa_filter, category="Work") == {"Report Q4", "Report draft"}


@pytest.mark.regression
def test_at_011_filter_by_open_status(qa_filter):
    """AT-011 automates TC-BB-038 - Filter by open status.

    Expected (frozen, TestCases row TC-BB-038): Only 'Report Q4' and 'Buy milk' shown

    Source: TC-BB-038; REQ-15. Test data: status: open.
    """
    assert _shown(qa_filter, status="open") == {"Report Q4", "Buy milk"}


@pytest.mark.regression
def test_at_012_filter_by_done_status(qa_filter):
    """AT-012 automates TC-BB-039 - Filter by done status.

    Expected (frozen, TestCases row TC-BB-039): Only 'Report draft' and 'Read chapter 5' shown

    Source: TC-BB-039; REQ-15. Test data: status: done.
    """
    assert _shown(qa_filter, status="done") == {"Report draft", "Read chapter 5"}


@pytest.mark.regression
def test_at_013_search_by_title(qa_filter):
    """AT-013 automates TC-BB-040 - Search by title text.

    Expected (frozen, TestCases row TC-BB-040): Only 'Buy milk' shown

    Source: TC-BB-040; REQ-15. Test data: search: milk.
    """
    assert _shown(qa_filter, q="milk") == {"Buy milk"}


@pytest.mark.regression
def test_at_014_combined_filters(qa_filter):
    """AT-014 automates TC-BB-041 - Combined filters return only matching tasks.

    Expected (frozen, TestCases row TC-BB-041): Only 'Report Q4' shown

    Source: TC-BB-041; REQ-15. Test data: category: Work | status: open | search: Report.
    """
    assert _shown(qa_filter, category="Work", status="open", q="Report") == {"Report Q4"}


def test_at_015_search_with_no_match(qa_filter):
    """AT-015 automates TC-BB-042 - Search with no matches.

    Expected (frozen, TestCases row TC-BB-042): No tasks shown

    Source: TC-BB-042; REQ-15. Test data: search: zzz.
    """
    assert _shown(qa_filter, q="zzz") == set()


# ---------------------------------------------------------------- urgency and dashboard (qa_dash)

@pytest.fixture
def u_cycle(web_user):
    """TC-BB-048 setup: qa_dash with 'U-cycle' due D+3."""
    c = web_user("qa_dash_016", "Dash123456")
    return c, _setup_create(c, "U-cycle", due_date=d(3))


@pytest.mark.regression
def test_at_016_urgency_life_cycle(u_cycle):
    """AT-016 automates TC-BB-048 - Urgency changes correctly as the due date approaches and on
    completion.

    Expected (frozen, TestCases row TC-BB-048): Labels in order: Upcoming -> Due Soon -> Due Today
    -> Overdue -> Done

    Source: TC-BB-048; REQ-19, REQ-13. Test data: Create 'U-cycle' due D+3; then edit due to D+2, D,
    D-1; then toggle done.

    Known open defect at automation time: DEF-006 (strict xfail via known_defects.json).
    """
    c, tid = u_cycle
    labels = [row(c.get("/"), "U-cycle")["urgency"]]
    for offset in (2, 0, -1):
        web_edit(c, tid, due_date=d(offset))
        labels.append(row(c.get("/"), "U-cycle")["urgency"])
    labels.append(row(toggle(c, tid), "U-cycle")["urgency"])
    assert labels == ["Upcoming", "Due Soon", "Due Today", "Overdue", "Done"], f"labels {labels}"


@pytest.fixture
def dash_dataset(web_user):
    """State after TC-BB-049: qa_dash has U-minus1, U-today, U-plus1, U-plus2, U-plus3 (open) and
    U-cycle (due D-1, done)."""
    c = web_user("qa_dash_017", "Dash123456")
    for title, off in (("U-minus1", -1), ("U-today", 0), ("U-plus1", 1), ("U-plus2", 2), ("U-plus3", 3)):
        _setup_create(c, title, due_date=d(off))
    tid = _setup_create(c, "U-cycle", due_date=d(-1))
    toggle(c, tid)
    return c, tid


@pytest.mark.regression
def test_at_017_reopen_updates_dashboard(dash_dataset):
    """AT-017 automates TC-BB-050 - Reopening a task updates the dashboard.

    Expected (frozen, TestCases row TC-BB-050): Total 6; Open 6; Overdue 2 (U-minus1, U-cycle); Due
    soon 2; Completed in last 7 days 0

    Source: TC-BB-050; REQ-20, REQ-13. Test data: -.

    Known open defect at automation time: DEF-006 (strict xfail via known_defects.json).
    """
    c, tid = dash_dataset
    toggle(c, tid)
    counts = web_dashboard_counts(c.get("/dashboard"))
    expected = {"total": 6, "open": 6, "overdue": 2, "due_soon": 2, "completed": 0}
    assert counts == expected, f"dashboard shows {counts}"
