# Stage 7A – Security & Performance Recon

| Item | Value |
|---|---|
| Stage | 7 = brief "Project Week 5 – Security and Performance Testing" |
| Branch | `stage-07-sec-perf` (from main `674d567`) |
| Status | Recon only. No requests to any app, no installs, no scans |
| Sources | Brief Week 5; STQA08 slides (authoritative wording); `00_Leads_from_Stage6.md`; `recon_report.md` (L1–L39); Risks sheet; Defects DEF-001..027; `04_Web_API/05_Observation_Log.md` |
| Citation rule | As Stage 6: README/REQ/NFR → STQA08 (quoted) → OWASP Top Ten as named in STQA08. Code may show *where* to test, never an Expected Result |

Brief Week 5 deliverables this stage must produce: Threat/STRIDE table; security test cases and findings; performance test objective and workload; performance results and interpretation; security/performance limitations and recommendations. Brief constraint: "Do not conduct uncontrolled penetration testing."

---

## 1. Assets and functions

| ID | Asset / function | Why it matters |
|---|---|---|
| A1 | User accounts (usernames, password hashes in `users` table) | Authentication |
| A2 | Session cookie `session` (client-side signed, HttpOnly, no Secure/SameSite/expiry – TC-WEB-013) | Who the user is on every request |
| A3 | Tasks (title, description, category, due date, done) | User data |
| A4 | Categories (4 fixed, global) | Shared reference data |
| A5 | JSON API (9 endpoints) and web routes (13) | Entry points |
| A6 | SQLite DB file `pytodo_pro.db` in the app folder | All stored data |
| A7 | Werkzeug debug page and interactive console (debug on as supplied) | Error output, code execution surface |
| A8 | Server console log (stdout) | Only record of events |
| A9 | Configuration: hard-coded SECRET_KEY, debug setting | Signs sessions, controls error output |

## 2. Data flow and trust boundaries

STQA08: "Use Data Flow Diagrams (DFDs) to map out how data moves through the system, identifying boundaries between different trust zones." (s.9)

```
 [Browser]      [API client]
     \              /
      \  HTTP only (no TLS), 127.0.0.1:5000
 ======\============/==================== TB1: client | server
        v          v
   +-----------------------------+
   | Flask dev server (Werkzeug) |----> stdout log (A8)
   |  - routes + session check   |
   |  - debug page / console (A7)|<---- error path back over TB1
   +-----------------------------+
               |
 ==============|========================= TB2: process | file
               v
        [SQLite file pytodo_pro.db (A6)]
```

---

## 3. STRIDE threat table

Risk = Likelihood × Impact from the Risks sheet (1–3 each; High ≥ 6, Medium ≥ 3, else Low). Ratings are draft and are reviewed in 7B.

| ID | Asset | Threat | Evidence | Test idea (detail in 7B) | L | I | Risk |
|---|---|---|---|---|---|---|---|
| **S1** | A1 login | Unlimited wrong-password attempts, no lockout or delay | recon B10; STQA08 'credential stuffing' (s.11) | 10 failed logins on own account, then a correct one | 2 | 2 | 4 Med |
| **S2** | A2 | Old session still accepted after logout | L39 | Re-send own saved pre-logout cookie after logout | 2 | 3 | 6 High |
| **S3** | A9 | Hard-coded SECRET_KEY lets anyone sign a valid session | L13 | **Static finding only** (cite file/line, never the value) | 2 | 3 | 6 High |
| **S4** | A1 | Two accounts with the same username | DEF-002 | Reference row, no new test | 3 | 2 | 6 High |
| **S5** | A2 | Logout on one client does not end other clients | G11, OB-08 | Two own clients, log out one, check the other | 2 | 2 | 4 Med |
| **S6** | A2 | No session timeout | G12, OB-07 | Record cookie expiry and server behaviour after idle | 2 | 2 | 4 Med |
| **T1** | A5 search | Search text changes the database query | L5, DEF-022, OC-004 | Payload classes P1–P2 (section 5) | 3 | 3 | 9 High |
| **T2** | A2 | Modified cookie accepted | STQA08 'Manipulating cookies' (s.8) | P5: altered own cookie must be rejected | 1 | 3 | 3 Med |
| **T3** | A5 forms | Cross-site requests act on a logged-in user (no token, logout via GET, no SameSite) | L8, OB-07 | P6: local page on another localhost port | 2 | 2 | 4 Med |
| **T4** | A3 title | Stored HTML/script shown unescaped | L7, DEF-005 | P4: inert marker, check escaping | 2 | 2 | 4 Med |
| **T5** | A3 | Invalid data stored via API | DEF-017/019/020/023 | Reference rows, no new tests | 3 | 2 | 6 High |
| **R1** | A8 | Refused input / security events not logged | L38, OC-006 | Check log after S1/T1/T2 tests | 3 | 1 | 3 Med |
| **R2** | A8 | No user identity or audit trail for task changes/deletes | OC-006 | Check log after own create/edit/delete | 3 | 1 | 3 Med |
| **I1** | A7 | Error page shows traceback, paths, source | DEF-018, OC-004 | Reference + re-rating (section 8) | 3 | 3 | 9 High |
| **I2** | A5 | `Server` header reveals Werkzeug/Python versions | OB-11 | Record header on page and API responses | 3 | 1 | 3 Med |
| **I3** | A4 | `/api/categories` readable without login | L4 | Logged-out request | 3 | 1 | 3 Med |
| **I4** | A3 | Another user's task readable | L36 | Two own users, read the other's task by ID | 2 | 3 | 6 High |
| **I5** | A2 | Session cookie sent over plain HTTP (no Secure) | OB-07; STQA08 'Unencrypted data transmission' (s.8) | Record flags; note local-only setup | 2 | 2 | 4 Med |
| **I6** | A3 | Task data visible from cache after logout, no Cache-Control | L26, OB-10, TC-WEB-014 | Record headers on all HTML pages | 2 | 2 | 4 Med |
| **I7** | A1 | Login errors reveal which usernames exist | – | Compare messages: wrong password vs unknown user | 2 | 1 | 2 Low |
| **I8** | A6 | DB file or source reachable over HTTP | – | P7: max 5 fixed read-only GET probes | 1 | 3 | 3 Med |
| **I9** | A9 | Secret stored in source code | L13; STQA08 'hardcoded secrets' (s.5, SAST) | Static finding, value never recorded | 2 | 3 | 6 High |
| **D1** | A3 | One bad due date makes a user's pages fail permanently | DEF-017 | Reference + availability re-rating | 2 | 3 | 6 High |
| **D2** | A5 | `per_page=-1` returns every task in one response | L16, OB-03 | Measure response size/time with seeded data | 2 | 2 | 4 Med |
| **D3** | A1 login | Password hashing cost + no rate limit under concurrency | perf link | TC-PERF login scenario | 2 | 2 | 4 Med |
| **D4** | A5 | No request size limit | – | 100 KB and 1 MB body, one attempt each | 2 | 2 | 4 Med |
| **E1** | A3 | API delete of another user's task | L6, R-02 | Two own users | 2 | 3 | 6 High |
| **E2** | A3 | API update / web edit, toggle, delete of another user's task | L36 | Two own users | 2 | 3 | 6 High |
| **E3** | A7 | Debug console allows code execution if PIN is known | DEF-018 | **Observation only, never opened.** Record that PIN is printed to console | 1 | 3 | 3 Med |
| **E4** | A9 | Session forged as any user via known key | L13 | **Static only**, covered by S3/I9 | 2 | 3 | 6 High |

Rows per category: **S 6, T 5, R 2, I 9, D 4, E 4 = 30.**

### Lead coverage (every Stage 6 lead has a row)

| Lead | Row(s) | | Lead | Row(s) |
|---|---|---|---|---|
| L4 /api/categories | I3 | | Server header | I2 |
| L26 Back after logout | I6 | | DEF-018 debug page + console | I1, E3 |
| L36 other user's task | I4, E2 | | DEF-022 apostrophe SQL error | T1 |
| L38 no logging | R1 | | No logging of refused input | R1 |
| L39 session replay | S2 | | Also from recon | L5→T1, L6→E1, L7→T4, L8→T3, L13→S3/I9/E4, L16→D2 |
| Cookie flags | I5, T3 | | Timeout | S6 |
| Multi-client logout | S5 | | | |

---

## 4. Oracle sources per category

| Category | Primary source (in order) |
|---|---|
| S | REQ-06 (logout ends session); STQA08 STRIDE 'Spoofing' (s.8); OWASP 'Broken authentication' (s.6) |
| T | STQA08 'Manipulating cookies' (s.8); OWASP 'Injection' (s.6); STQA07 'Never trust client input' (s.10) |
| R | STQA08 STRIDE 'Repudiation' (s.8) |
| I | STQA08 'Unencrypted data transmission' (s.8), 'debug mode enabled' (s.11); OWASP 'Sensitive data exposure' (s.6), 'Security misconfiguration' (s.6) |
| D | STQA08 STRIDE 'Denial of Service' (s.8); A-4 rule (5xx from client input = defect) |
| E | REQ (own tasks only); OWASP 'Broken access control' (s.6) ("Users access resources beyond their permissions", s.11) |

Where no source gives an expected value, the test records only (Stage 6 rule A-7).

---

## 5. Safety rules and payload classes

| Rule | |
|---|---|
| Target | Hash-checked disposable copy, fresh DB, README-exact start. Stage 6 guard reused |
| Accounts | Own test users only |
| Never | Debugger console; external hosts; active scanners; destructive database statements; reading data beyond own test users |
| Brute force | Max 10 attempts, one own account |
| Secrets | SECRET_KEY value and debugger PIN never recorded anywhere in the repo |

| Class | Description | Decision |
|---|---|---|
| P1 | Quote / syntax probes in search text | Approved |
| P2 | Read-only change of the search condition, proven with 2+ own test users | Approved |
| P3 | Reading database metadata | **Rejected** (P2 is sufficient proof) |
| P4 | Inert HTML marker in title; check escaping in the HTTP response; browser check with visible marker only | Approved |
| P5 | Altered own cookie; re-send own saved cookie | Approved |
| P6 | Cross-site form post from a local page on another localhost port, own data | Approved |
| P7 | Max 5 fixed read-only GET probes for DB/source exposure, listed in 7B | Approved |

Exact payloads are written in 7B and approved before execution.

**ZAP 2.17.0:** passive only, desktop app, scope limited to the copy, active scan off, runs last, optional. Reason: active scanning sends uncontrolled payloads, which the brief forbids.

---

## 6. Performance

**Objective:** measure how busy pages and endpoints respond as simulated load increases on the supplied app, and observe behaviour at and beyond the highest step.

| Candidate | Why busy |
|---|---|
| `GET /` task list | Whole list, no pagination (L35), urgency per row |
| `GET /dashboard` | Counters over all tasks (R-13) |
| `GET /api/tasks` (+ search, per_page) | Main API read |
| `GET /api/dashboard` | API counterpart of dashboard |
| `POST /api/login` | Password hashing cost (D3) |

| Workload item | Value |
|---|---|
| Seed data | 5 perf users × 200 tasks, valid ISO dates only; virtual users share those 5 accounts |
| Steps | 1 / 5 / 10 / 25 / 50 virtual users |
| Per step | 30 s ramp + 1 min hold; think time 1 s |
| Stress (optional) | 100 virtual users, no think time |
| Cap | 15 min per scenario |
| Stop criteria (not pass criteria) | Error rate > 5% for 30 s; p95 > 5 s; load-caused 5xx burst; client CPU saturated |

| Environment | Value |
|---|---|
| Server | Flask 3.0.3 dev server, Werkzeug 3.1.9, Python 3.12.15, debug on as supplied (README-exact start) |
| Machine | MacBook M1, macOS 26.5; client and server on the same machine |

**Metrics:** response time (avg, p90, p95, max), throughput (requests/s), error rate (brief), server CPU and memory sampled during each step. STQA08 defines Response Time ("Time to process a request", s.13) and Throughput ("Requests processed per second", s.13).

**Oracle (D10):** check NFR sheet and README for any performance target in 7B. If none exists, response times are measured and interpreted, not Pass/Fail. Hard assertions only where sourced: load-caused 5xx = defect (A-4); the app recovers after the stress step (STQA08 'System failure and recovery', s.14).

**Limitations:** development server not built for load; debug and reloader on; client and server share CPU; localhost network only; small seeded data set.

---

## 7. Tools

| Area | Tool | Status | Evidence produced | Decision |
|---|---|---|---|---|
| Performance | k6 (STQA08 s.13) | Not installed (brew 2.3.0) | JSON summary, CSV per step | **Recommended**: light on a shared CPU, scripts in repo, thresholds = stop criteria. Version pinned in 7B |
| Performance | JMeter 5.6.3 (STQA08 s.13) | Not installed (JDK 21 present) | HTML dashboard | Alternative (heavier) |
| Security | pytest + requests | In venv | Per-TC request/response logs | **Recommended**: reuse Stage 6 harness and guard |
| Security | Chrome DevTools | Present | Screenshots (cookies, cache, cross-site test) | Manual checks |
| Security | ZAP 2.17.0 passive | Not installed | HTML report | Optional, last |

Nothing is installed in 7A.

---

## 8. Stage 6 / Stage 7 boundary

| Defect | Possible Stage 7 re-rating |
|---|---|
| DEF-018 debug page (+ console exposure) | Security severity |
| DEF-022 apostrophe search | Injection confirmed or not (T1) |
| DEF-017 bad due date | Availability (D1) |
| DEF-021 wrong types → 500 | Via debug page exposure |
| DEF-005 stored HTML (Stage 3) | T4 result |
| DEF-002 duplicate usernames | Identity (S4) |

Recording (D11): a "Stage 7 security rating" table in the Stage 7 results document, plus a dated note appended to the defect row and a revision-log entry. The Stage 6 severity is never overwritten.

---

## 9. Estimates and decisions

| Type | Estimate |
|---|---|
| TC-SEC-### | S 5, T 5, R 2, I 7, D 3, E 4 ≈ **26** (reference-only rows S4, T5 not counted) |
| TC-PERF-### | Single-user baseline + 4 load scenarios (list, dashboard, API list, login) + optional stress ≈ **5–6** |

| ID | Decision |
|---|---|
| D1 | Threat risk = Risks sheet L×I; defect severity stays Critical/Major/Moderate/Minor |
| D2 | Payload classes P1, P2, P4–P7 approved as in section 5; P3 rejected |
| D3 | SECRET_KEY: static finding only, value never recorded, no session forging |
| D4 | Brute force N = 10; large body 100 KB and 1 MB, one attempt each |
| D5 | ZAP passive only, optional, last |
| D6 | k6 via brew; exact version pinned in 7B |
| D7 | Debug on during perf accepted as a limitation |
| D8 | Seed 5 users × 200 tasks, valid ISO dates |
| D9 | Steps 1/5/10/25/50, 30 s ramp + 1 min hold; stress 100 optional; 15 min cap |
| D10 | Perf oracle as in section 6 |
| D11 | Re-rating method as in section 8 |
| D12 | TC rows enter the workbook in 7B |

**Open for 7B:** NFR/README performance target check (D10); final payload list per class; L×I ratings review.
