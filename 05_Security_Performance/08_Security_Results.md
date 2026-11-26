# Security Results (Stage 7)

Brief deliverable "Security test cases and findings". Security suite run _a and manual session, 2026-11-09, on a fresh hash-checked disposable copy (fresh DB), guard passed. Expected Results frozen (03_Change_Log.md). Evidence in `evidence/`; raw debugger pages and server logs stay in `tools_out/stage7/` (outside the repo).

## Run summary

| | Count |
|---|---|
| Security test cases (TC-SEC) | 16 (14 automated, 2 manual) |
| Pass | 7 (6 automated + TC-SEC-006 manual) |
| Fail | 9 (8 automated + TC-SEC-014 manual) |
| Blocked / Error | 0 |
| Observation checks (A-7) | 12 (OC-007..018); OC-016 not executed (optional) |

Automated run: 6 Pass, 8 Fail, 5 OC skipped (run _a). Manual: TC-SEC-006 Pass, TC-SEC-014 Fail. No test bugs; all failures are app results.

## New defects (Stage 7)

| Defect | Title | Severity / Priority | TCs | STRIDE | Lead |
|---|---|---|---|---|---|
| DEF-028 | API DELETE of another user's task succeeds (not owner-scoped) | Critical / High | TC-SEC-017 | E1 | L6, R-02 |
| DEF-029 | Session cookie still accepted after logout | Major / High | TC-SEC-002 | S2 | L39 |
| DEF-030 | GET /api/categories works without login | Minor / Low | TC-SEC-011 | I3 | L4, R-14 |
| DEF-031 | SECRET_KEY hard-coded in source (debug enabled) | Major / High | TC-SEC-014 | S3/I9/E4 | L13 |

Duplicates of existing defects confirmed this run: TC-SEC-003/004 → DEF-022; TC-SEC-007 → DEF-005; TC-SEC-010 → DEF-018 (related DEF-021); TC-SEC-015 → DEF-017.

## Stage 7 security re-rating (decision D11)

The severity/priority recorded when each defect was found (Stage 3 for DEF-002 and DEF-005, Stage 6 for the others) is **never overwritten**. This table records the Stage 7 security view; a dated note is also appended to each defect's row in the Defects sheet, and to the revision log.

| Defect | Recorded severity/priority | Stage 7 security rating | Threat row | Evidence | Reason |
|---|---|---|---|---|---|
| DEF-022 | Moderate / High | **Critical / High** | T1 / I4 | TC-SEC-004, TC-SEC-003 | An OR-condition payload made one user's search return another user's tasks: SQL injection reading across users (confidentiality + integrity) |
| DEF-005 | Major / High | **High** (confirmed stored HTML injection) | T4 | TC-SEC-007 | A stored task title is rendered as raw HTML in the task list |
| DEF-018 | Major / High | **High** (information disclosure incl. console exposure) | I1 / E3 | TC-SEC-010, OC-004, OC-015 | 500s render the Werkzeug debugger (traceback, source, paths); the interactive console is reachable (PIN printed to the server console; never opened) |
| DEF-017 | Major / High | **Availability / DoS of own data** | D1 | TC-SEC-015 | One bad due date makes the user's list and dashboard 500 on every later request |
| DEF-021 | Moderate / Medium | **Linked to DEF-018** | I1 | TC-SEC-010 | Type-error 500s render the debugger page, so they also disclose internals |
| DEF-002 | Major / High | **Not exercised in Stage 7** | S4 | – | Distinct usernames used in the Stage 7 run; no new evidence |

Stage 9B (2026-11-12, audit Q3, Q18): these ratings are put on the severity scale in the Defects columns Final Severity / Final Priority / Final Rating Basis. DEF-022 → Critical/High; DEF-005, DEF-017 and DEF-018 → Major/High (unchanged); DEF-021 and DEF-002 → as recorded. See [04_Defect_Log.md](../07_Test_Management/04_Defect_Log.md).

## Passed access-control / session checks (no defect)

- TC-SEC-012: another user's task is **not readable** (API GET 404; not on the edit page or list).
- TC-SEC-018: another user's task is **not changeable** by API PUT or web edit/toggle/delete (so only API DELETE is unscoped – DEF-028).
- TC-SEC-005: altered own cookies (byte-flipped, signature stripped, empty) are rejected.
- TC-SEC-013: the five P7 file-probe paths all return 404 (no DB or source served).
- TC-SEC-016: 100 KB and 1 MB titles cause no server error (stored; no size limit – observation).
- TC-SEC-001: 10 wrong passwords all 401, no session (no lockout – OC-007).
- TC-SEC-006: a cross-site POST carried no session cookie and was treated as logged out (no task created).

## Observations and limitations

Observations OC-007..018 are in [07_Observation_Log.md](07_Observation_Log.md): no lockout/rate limit (OC-007), Server header version disclosure (OC-010), cookie without Secure/SameSite/expiry (OC-011), no Cache-Control (OC-012), no account enumeration via error text (OC-013), no page-size limit (OC-014), multi-client logout (OC-008), no idle timeout (OC-009), debugger console exposure (OC-015), no logging of refused input (OC-017) and no attribution of changes (OC-018). OC-016 (ZAP passive) was not executed (optional, out of time).

Limitations: course-safe testing only (no active scanning, no destructive payloads, no session forging); local HTTP only (no HTTPS, so transport mitigations untested); development server with debug on as supplied; absence of a finding is not proof of security.
