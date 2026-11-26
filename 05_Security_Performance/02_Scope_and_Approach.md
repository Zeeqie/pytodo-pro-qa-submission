# Scope and Approach – Security and Performance Testing (Stage 7)

Brief: "Project Week 5 - Security and Performance Testing" (Group_Project_Brief.pdf p.3-4). Inputs: [00_Recon_Sec_Perf.md](00_Recon_Sec_Perf.md) (decisions D1-D12), [01_Threat_Model_STRIDE.md](01_Threat_Model_STRIDE.md). Status: design (Stage 7B, 2026-11-09); nothing executed.

## 1. Objectives

1. Derive safe, course-appropriate security tests from the STRIDE threat model and run them against a disposable copy of the app (brief: "Derive safe, course-appropriate security-oriented test cases from identified threats"; "Do not conduct uncontrolled penetration testing").
2. Measure response time, throughput and error rate of the busy pages/endpoints as simulated load increases, with workload and environment fixed before execution (brief), and state the limitations.
3. Re-rate the security impact of Stage 6 defects where a threat confirms them (D11), without changing the Stage 6 record.

## 2. Documented targets (D10 check)

| Source | Security | Performance |
|---|---|---|
| README.md | Line 29: JSON API is "session-cookie authenticated except register/login". No other security statement | None |
| Requirements sheet / Stage 2 (01_Black_Box/01_Application_Overview_and_Feature_Inventory.md) | REQ-05 "wrong credentials are rejected"; REQ-06 "log out … ends the session"; REQ-07 "Task pages and all /api endpoints except register/login require an authenticated session"; REQ-08 "A user can only view and change their own tasks"; NFR-01 "The application should resist common web threats (unauthorised access, injection, session tampering), assessed with STRIDE." (note: "No security requirement is documented by the app") | NFR-04 "Busy pages/endpoints should respond acceptably under controlled simulated load." (note: "No numeric target is documented") |

**Finding: no documented performance target.** No response-time, throughput, error-rate or user-count figure exists in README.md, the Requirements sheet or the Stage 2 documents. Performance results are therefore measured and interpreted, not Pass/Fail, except where a source exists (Section 5). Security has qualitative rules only (above); no lockout threshold, session lifetime, header policy or size limit is documented.

## 3. Scope

**In scope:** STRIDE threat model (30 rows); 16 security test cases (TC-SEC-001..018, 008/009 retired to OC-017/018; 14 automated, 2 manual); 12 observation checks OC-007..018; 6 performance test cases TC-PERF-001..006 (006 optional); re-rating notes for Stage 6 defects.

**Out of scope:**

| Item | Reason |
|---|---|
| Mobile | Out of scope since Stage 6 (Q1 decision) |
| Active scanning (ZAP active scan, Nikto, any automated attack tool) | Brief: "Do not conduct uncontrolled penetration testing"; recon section 5 |
| Payload class P3 (reading database metadata) | Rejected (D2); P2 is sufficient proof |
| Session forging with the hard-coded key | D3: static finding only, value never recorded |
| Debugger console | Never opened, typed into or requested (Stage 6 Q8, recon section 5) |
| Brute force beyond 10 attempts on one own account; any other user's account | D4 |
| External hosts, other networks, HTTPS setup | Local copy only; the app is served over HTTP (README.md:17) |
| Changing the app or its start command (e.g. debug off) | App is never modified; README-exact start (D7) |
| Long-idle session timeout runs | Not feasible in course time; recorded as observation (OC-009) |

## 4. Oracle

Order (recon citation rule): **README / REQ / NFR → STQA08 (quoted, s.N) → OWASP Top Ten as named in STQA08 s.6** (Injection, Broken authentication, Sensitive data exposure, Security misconfiguration, Broken access control). Code locations (app.py:N) only show where to test, never the Expected Result.

- **A-4 (from Stage 6):** a 5xx caused by client input or by load is a defect; an unusual but valid status is an observation.
- **A-7 (from Stage 6):** a check that cannot fail (no sourced rule) is an observation check OC-0##: it records only, has no Pass/Fail and is not counted in the metrics. Numbering continues after OC-006: OC-007..016.
- **Payload classes** are referenced by name in Expected Results ("each approved P2 payload"); payload strings live only in 04_Security_Test_Data.md / tests/payloads.json after SQA-lead approval.

**Oracle gaps (recorded, not judged):** lockout/delay threshold (S1 → OC-007); multi-client logout (G11 → OC-008); session lifetime (G12 → OC-009); version disclosure in headers (OC-010); HTTPS not available (OC-011); caching of pages with user data (L26 → OC-012); account enumeration (OC-013); maximum page size (L16 → OC-014); status for an oversized body (recorded in TC-SEC-016); response-time targets (Section 2). TC-SEC-006 (cross-site request) rests on NFR-01 and STQA08 s.8 Tampering 'Unauthorized modification of data' only; STQA08 does not name CSRF.

## 5. Approach

| Area | Method | Where |
|---|---|---|
| Security, automated | pytest + requests, reusing the Stage 6 guard, evidence log and client by import (`stage7_harness.py`); one test per TC ID; payload-gated tests skip until P1/P2/P4/P7 are supplied and `SEC_PAYLOADS_APPROVED=1` | `tests/` |
| Security, manual | Chrome DevTools, log review, static review of the source (where only) | [06_Manual_Runbook.md](06_Manual_Runbook.md) |
| ZAP | Passive only, desktop app, scope = the copy, active scan off, optional, last (D5) | OC-016 |
| Performance | k6 scenarios with stop thresholds, guard-first wrapper, seed script | [05_Performance_Plan.md](05_Performance_Plan.md), `perf/` |

Performance Expected Results only where sourced: no load-caused 5xx (A-4); the app recovers after the stress step (STQA08 s.14 'System failure and recovery'). Response times are "measured and interpreted".

## 6. Safety rules (recon section 5)

| Rule | |
|---|---|
| Target | Hash-checked disposable copy in `tools_out/stage7_app` (perf: a second fresh copy), fresh DB, README-exact start (`python app.py` in the copy folder, debug setting as supplied, console tee'd to `tools_out/stage7/`). Stage 6 guard reused: local base URL, port 5000 owned by the copy, copy matches the baseline, fresh DB – otherwise no request is sent / k6 does not start |
| Accounts | Own test users only (Section 9) |
| Never | Debugger console; external hosts; active scanners; destructive database statements; reading data beyond own test users |
| Brute force | Max 10 attempts, one own account (TC-SEC-001) |
| Large body | 100 KB and 1 MB, one attempt each (TC-SEC-016) |
| Payloads | Only approved classes P1, P2, P4–P7; exact payloads supplied and approved by the SQA lead before execution |
| Secrets | SECRET_KEY value, debugger PIN and session cookie values never recorded in the repo (logs redact cookies; debug pages stay outside the repo) |

## 7. Environment and tools

| Item | Version |
|---|---|
| Machine | MacBook, Apple M1, 8 cores, 8 GB, macOS 26.5 |
| App | PyTodo Pro copy, Flask 3.0.3 dev server, Werkzeug 3.1.9, Python 3.12.15, debug setting as supplied |
| Security client | pytest 9.2.0, requests 2.34.2 (.venv, requirements-qa.txt); Chrome 156.0.8078.80 |
| Performance client | **k6 v2.3.0** (go1.27.1, darwin/arm64), installed 2026-11-09 with Homebrew; pinned in `perf/run_perf.py` |
| Optional | OWASP ZAP 2.17.0 desktop (not installed; only if OC-016 is run) |

## 8. Entry and exit criteria

**Entry:** design reviewed by the SQA lead; payloads of each gated class supplied and approved (else those TCs stay skipped/Not Run); live app integrity UNCHANGED 11 / MODIFIED 0 / DELETED 0 / NEW 2; fresh copy started as README documents; guard passes; k6 reports v2.3.0.

**Exit:** every TC-SEC/TC-PERF is Pass, Fail, Blocked (with reason) or Not Run (payload not approved / optional stress not run); every OC has a recorded result or "not run" with reason; evidence complete and secret-free; defects logged with Stage 7 evidence; re-rating notes recorded; integrity check after the run unchanged.

## 9. Test users and seed data

| Use | Users | Data |
|---|---|---|
| Security TCs | `s0NN_*` (e.g. s012_a, s012_b), one set per TC | Created by the test itself through the API |
| Observation checks | `o0NN_*` | Created by the check (OC-014: 200 own tasks) |
| Performance (D8) | `perf_1`..`perf_5`, password Passw0rd123 (test credential) | 200 tasks each, valid ISO due dates (−30..+60 days, every 10th none), 4 seeded categories + none, ~20 % done; `perf/seed_data.py` |

## 10. Evidence

| Kind | Name | Location |
|---|---|---|
| Automated security request/response log | `EV_TC-SEC-###_<date>_a.log` (`_b` on re-run) | `05_Security_Performance/evidence/` |
| Automated observation log | `EV_OC-0##_<date>_a.log` | same |
| Manual screenshots | `EV_TC-SEC-###_<date>_a.png`, `EV_OC-0##_<date>_a.png` (redacted) | same |
| Performance | `EV_TC-PERF-###_<date>_a.*` naming for screenshots/notes; k6 output `perf/results/TC-PERF-###_<date>_summary.json`, `.csv`, `_server.csv` | `perf/results/` |
| JUnit / console | `junit_<date>.xml`, `pytest_run_<date>.txt` | `05_Security_Performance/results/` |
| Raw debug pages | never in the repo | `tools_out/stage7/` |

## 11. Frozen Expected Results

Expected Results in the TestCases sheet and test docstrings are frozen from 7B. Any change needs an entry in [03_Change_Log.md](03_Change_Log.md) approved by the SQA lead. Test bugs found during execution are fixed in the test code only and logged there; app behaviour is never "fixed" by editing an expected value.

## 12. Re-rating of Stage 6 defects (D11)

Candidates: DEF-018, DEF-022, DEF-017, DEF-021, DEF-005, DEF-002 (recon section 8). Method: a "Stage 7 security rating" table in the Stage 7 results document (defect, Stage 6 severity, Stage 7 security rating, threat row, evidence, reason), plus a dated note appended to the defect row and a revision-log entry. The Stage 6 severity is never overwritten.

## 13. Limitations

- Development server not built for load; debug and reloader on as supplied.
- Client (k6/pytest) and server share the same M1 CPU; localhost network only; small seeded data set (5 × 200 tasks).
- No HTTPS: transport-security mitigations cannot be exercised (OC-011).
- Session timeout and long-idle behaviour only recorded, not run (OC-009).
- No documented performance targets: response times are interpreted, not judged.
- Course-safe security testing only: no active scanning, no destructive payloads, no forging; absence of a finding is not proof of security.
- STQA08 slides read as extracted text; independent peer review of the design not performed.
