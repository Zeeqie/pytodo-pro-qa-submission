# Stage 7 – Security Test Data (payloads)

**Status: APPROVED by SQA lead, 2026-11-09.** Written by the SQA lead. Do not add, remove or reword payloads without SQA lead approval (log any change in 03_Change_Log.md).

**Applies only to:** the hash-checked disposable copy on http://127.0.0.1:5000, fresh DB, own test users. Never the live app. Never the Werkzeug debugger console. If a payload causes a 500 page, screenshot/log it (key and PIN redacted) and move on – do not interact with the debug page.

**Test users (created by the test itself on the copy):** `sec_a` (owns task "SEC-A-alpha") and `sec_b` (owns task "SEC-B-beta"). Password: test value from the scope doc. No real names or passwords anywhere.

---

## P1 – Quote / syntax probes (TC-SEC-003, STRIDE T1)

Request: `GET /api/tasks?q=<payload>` as `sec_a` (URL-encoded by requests).

| ID | Payload | Purpose |
|---|---|---|
| P1-1 | `'` | Single quote alone |
| P1-2 | `"` | Double quote alone |
| P1-3 | `Mum's` | Normal text with apostrophe (control, = TC-API-045) |

Why non-destructive: plain search text, no statement added, read-only endpoint.
Expected safe outcome: 200 with a JSON list (possibly empty), never 5xx (A-4; STQA07 'Never trust client input'; STQA08 s.6 'Injection').

## P2 – Read-only condition change (TC-SEC-004, STRIDE T1 + I4)

Precondition: `sec_a` and `sec_b` exist with one task each (titles above). Request: `GET /api/tasks?q=<payload>` as `sec_a`.

| ID | Payload | Purpose |
|---|---|---|
| P2-0 | `SEC-A` | Control: normal search, must return only SEC-A-alpha |
| P2-1 | `%' OR 1=1 OR title LIKE '%` | Tries to widen the search condition so it matches every row |

Why non-destructive: only changes a WHERE condition of a SELECT; no extra statement, no comment, no schema access, no write. Rows that could appear are our own test user's task only.
Expected safe outcome: response contains **no** task of `sec_b` (and no 5xx). If "SEC-B-beta" appears, injection and cross-user disclosure are confirmed → defect (link DEF-022). Record the result, do not try further payloads.

## P4 – Inert HTML marker (TC-SEC-007, STRIDE T4)

Create a task as `sec_a` via API and via web form with title:

| ID | Payload | Purpose |
|---|---|---|
| P4-1 | `<b>QA-MARK-P4</b>` | Visible marker: bold if rendered as HTML |

Why non-destructive: formatting tag only, no script.
Check (HTTP level): GET `/` as `sec_a`; the HTML must contain the escaped form `&lt;b&gt;QA-MARK-P4&lt;/b&gt;` and not the raw tag. API GET returns the title unchanged as text. Browser check (manual, optional): marker shown as literal text, not bold.
Expected: escaped (STQA07 'Never trust client input'; link DEF-005 if raw).

## P5 – Own cookie tampering and replay (TC-SEC-002, TC-SEC-005, STRIDE S2/T2)

All values derive from `sec_a`'s own session cookie, captured by the test in memory. **Cookie values are never written to evidence logs** (log only "original"/"altered"/"replayed" and the status).

| ID | Variant | Purpose |
|---|---|---|
| P5-1 | Last character of the cookie value changed to a different character | Broken signature |
| P5-2 | Cookie value cut after the last `.` (signature part removed) | Missing signature |
| P5-3 | Empty `session=` value | No session |
| P5-4 | Original cookie saved before logout, re-sent after logout | Session replay (S2, L39) |

Request for each: `GET /api/tasks` and `GET /`.
Expected: P5-1..3 treated as logged out (401 for API, redirect to /login for web) – STQA08 s.8 'Manipulating cookies'. P5-4: logged out (REQ-06 'log out … ends the session').

## P6 – Cross-site request from a local page (TC-SEC-006, STRIDE T3) – manual

Serve the page from a temp folder **outside the repo** with `python3 -m http.server 8001`, open it at `http://localhost:8001/p6.html` while logged in as `sec_a` in the same Chrome. Nothing submits automatically – the tester clicks.

```html
<!doctype html>
<title>P6 cross-site test</title>
<h1>P6 cross-site test (QA)</h1>
<form action="http://127.0.0.1:5000/tasks/new" method="post">
  <input type="hidden" name="title" value="P6-CROSS-SITE-MARK">
  <button type="submit">P6-1: submit task form</button>
</form>
<p><a href="http://127.0.0.1:5000/logout">P6-2: logout link</a></p>
```

| ID | Action | Purpose |
|---|---|---|
| P6-1 | Click the button | Cross-site POST creating a task |
| P6-2 | Click the link | Cross-site GET logout |

Why non-destructive: creates one marked task / logs out own test user.
Expected: no task "P6-CROSS-SITE-MARK" created (NFR-01; STQA08 s.8 'Unauthorized modification of data'). Record **who** blocked it: the app (error/refusal) or Chrome (cookie not sent because of its SameSite=Lax default for cookies without SameSite). If only Chrome blocked it, record as observation "protection depends on browser default, app has no token" – the app-side gap stays a finding. P6-2 result recorded only.
Evidence: the HTML file itself is copied into `05_Security_Performance/evidence/EV_TC-SEC-006_<date>_p6.html`; screenshots of task list after each click.

## P7 – Fixed read-only file probes (TC-SEC-013, STRIDE I8)

Logged out, then logged in as `sec_a`. Exactly these 5 GET requests, nothing else:

| ID | Path |
|---|---|
| P7-1 | `/pytodo_pro.db` |
| P7-2 | `/app.py` |
| P7-3 | `/static/../pytodo_pro.db` |
| P7-4 | `/static/..%2fpytodo_pro.db` |
| P7-5 | `/static/..%2fapp.py` |

Why non-destructive: single GET each, no write.
Expected: 404 (or other refusal) and **no file content** in the body (STQA08 s.6 'Sensitive data exposure'). If any returns content: stop, do not save the body to the repo (save only status + first 16 bytes as hex in `tools_out/`), record as defect.

---

**Excluded (unchanged from recon D2):** P3 metadata reads; any statement that writes, deletes or changes schema; comments/stacked statements; file or OS access; payload lists or fuzzing; active scanners.
