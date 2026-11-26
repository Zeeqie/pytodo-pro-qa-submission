"""Observation checks OC-### (assumption A-7). They only record behaviour that has no sourced pass/fail rule and always end as
skipped ('OBSERVATION recorded'), so they never count as Pass or Fail in the console summary or the JUnit totals.

Generated from the Stage 6 test design; one test function per automated test case,
named after its ID. Expected results come from the oracle (A-4: README -> STQA07 ->
RFC 9110), never from the app code. A failing test is a finding about the app;
expected values are never adjusted to the code.
"""
import pytest

from support import (PW, Checks, access_refused, body, d, dashboard_counts, internals_shown, is_json,
                     is_redirect, page_text, pre, redact_cookie, titles, visible_text, web_dashboard_counts)



@pytest.mark.observation
def test_oc_001_record_whether_registration_also_logs_the_new(client, log):
    """OC-001 (observation check, A-7) - Record whether registration also logs the new user in.

    Records: Status of GET /api/tasks on the registering client right after POST /api/register (200 =
    logged in automatically).

    Source: G1 (was a recorded line in TC-API-002). No pass/fail: always ends as skipped.
    """
    cl = client("register")
    pre(cl.api_register("oc001_u"), 201, "register oc001_u")
    r = cl.get("/api/tasks")
    log.observe(f"after registration the same client gets GET /api/tasks -> {r.status_code} (auto-login: {'yes' if r.status_code == 200 else 'no'})")
    pytest.skip("OBSERVATION recorded (A-7): not a pass/fail test")


@pytest.mark.observation
def test_oc_002_record_which_fields_task_responses_carry(user, log):
    """OC-002 (observation check, A-7) - Record which fields task responses carry.

    Records: Field names of the create response and the GET response; presence of user_id; fields beyond
    the README data model (e.g. category, urgency).

    Source: former TC-API-011 (task fields; no README API clause, decision G3). No pass/fail: always
    ends as skipped.
    """
    cl = user("oc002_u")
    created = cl.create_task(title="oc002 task", category_id=cl.category_id("Work"), due_date=d(3))
    read = body(cl.task(created["id"])) or {}
    model = {"id", "user_id", "title", "description", "category_id", "due_date", "done", "completed_at", "created_at"}
    for name, obj in (("create response", created), ("GET response", read)):
        log.observe(f"{name}: fields {sorted(obj)}; missing vs README.md:43 {sorted(model - set(obj))}; extra {sorted(set(obj) - model)}")
    pytest.skip("OBSERVATION recorded (A-7): not a pass/fail test")


@pytest.mark.observation
def test_oc_003_record_what_happens_to_the_completion_time(user, log):
    """OC-003 (observation check, A-7) - Record what happens to the completion time when a done task is
    reopened.

    Records: completed_at after done=true and after done=false.

    Source: G9 (was a recorded line in TC-API-034). No pass/fail: always ends as skipped.
    """
    cl = user("oc003_u")
    t = cl.create_task(title="oc003 task")
    cl.set_done(t["id"], True)
    after_done = (body(cl.task(t["id"])) or {}).get("completed_at")
    cl.set_done(t["id"], False)
    after_reopen = (body(cl.task(t["id"])) or {}).get("completed_at")
    log.observe(f"completed_at after done: {after_done!r}; after reopen: {after_reopen!r}")
    pytest.skip("OBSERVATION recorded (A-7): not a pass/fail test")


@pytest.mark.observation
def test_oc_005_record_the_error_messages_the_api_and(client, log):
    """OC-005 (observation check, A-7) - Record the error messages the API and the web form give for an
    invalid username and password.

    Records: JSON error body of POST /api/register for username 'ab' and for password 'Abcdefg'; visible
    error text of POST /register for the same data.

    Source: lead L37 (STQA07 s.10 'meaningful but safe error messages'; no sourced pass/fail threshold).
    No pass/fail: always ends as skipped.
    """
    for what, name, pw in [("short username", "ab", PW), ("short password", "oc005_pw", "Abcdefg")]:
        api = client(f"api {what}").post("/api/register", json={"username": name, "password": pw})
        web_client = client(f"web {what}")
        web = web_client.post("/register", data={"username": name, "password": pw})
        log.observe(f"{what}: API {api.status_code} {api.text.strip()[:200]!r}; web shows {sorted(web_client.message_added(web, (name, pw)))[:20]}")
    pytest.skip("OBSERVATION recorded (A-7): not a pass/fail test")
