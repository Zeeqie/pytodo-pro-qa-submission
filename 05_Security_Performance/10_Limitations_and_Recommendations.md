# Limitations and Recommendations (Stage 7)

Brief Week 5 deliverable "Security/performance limitations and recommendations". Based on [01_Threat_Model_STRIDE.md](01_Threat_Model_STRIDE.md), [08_Security_Results.md](08_Security_Results.md), [09_Performance_Results.md](09_Performance_Results.md) and the observation log. Recommendations use STQA08 s.8 STRIDE mitigation wording where it applies; they are advice, not tested requirements.

## Security recommendations (mapped to STRIDE rows and defects)

| # | Recommendation | STQA08 s.8 mitigation | Threat row | Defect / evidence |
|---|---|---|---|---|
| 1 | **Scope the DELETE route to the owner** (and every task route) – check the task's user_id before acting. | 'Authorization checks' (E), 'Secure APIs' (T) | E1 | DEF-028 (TC-SEC-017; GET/PUT already scoped, TC-SEC-018 Pass) |
| 2 | **Use parameterised queries** for the search (bind `q`, never build SQL by string). | 'Secure APIs', 'Data encryption / integrity checks' (T) | T1 | DEF-022 (TC-SEC-004 injection reads other users' tasks; TC-SEC-003 500) |
| 3 | **Invalidate the session server-side on logout and add a session timeout** (server-side store or token revocation; short idle lifetime). | 'Token validation', 'Secure authentication protocols' (S) | S2, S5, S6 | DEF-029 (TC-SEC-002); OC-008 (multi-client logout); OC-009 (no idle timeout) |
| 4 | **Add a CSRF token on state-changing forms, make logout POST, and set `SameSite` on the cookie.** Today the only protection is the browser's default cross-site cookie policy (TC-SEC-006 passed because Chrome did not send the cookie cross-site), not an app control. | 'Secure APIs' (T) | T3 | TC-SEC-006 (Pass by browser default); OC-011 (no SameSite); lead L8 |
| 5 | **Load the secret from the environment, not source, and disable debug in any shared/deployed run.** | 'Secure authentication protocols' (S); misconfiguration fix | S3/I9/E4, I1/E3 | DEF-031 (TC-SEC-014); DEF-018 (debugger pages, TC-SEC-010, OC-015) |
| 6 | **Escape user text on output** (do not render task titles as raw HTML). | 'Secure APIs' / output encoding (T) | T4 | DEF-005 (TC-SEC-007 stored HTML) |
| 7 | **Require a session on `/api/categories`** to match the documented auth model. | 'Authorization checks' (E) | I3 | DEF-030 (TC-SEC-011); README.md:29 |
| 8 | **Return short, safe error bodies** (no traceback/stack), and **log refused input and security events with the acting user** (audit trail). | 'Logging and auditing', 'Transaction records' (R) | R1, R2, I1 | OC-017 (no logging), OC-018 (no attribution), DEF-018 |
| 9 | **Serve over HTTPS and set the cookie `Secure`.** | 'Encryption (HTTPS)' (I) | I5 | OC-011 (no Secure, plain HTTP) |
| 10 | **Set `Cache-Control: no-store` on pages with user data.** | standard mitigation (I) | I6 | OC-012 (no cache headers); lead L26 |
| 11 | **Remove the version from the `Server` header** (reduce fingerprinting). | standard mitigation (I) | I2 | OC-010 (Werkzeug/Python versions) |
| 12 | **Add a login rate limit / lockout** after repeated failures. | 'Rate limiting' (D), 'Secure authentication protocols' (S) | S1 | OC-007 (10 wrong passwords, no lockout) |

## Performance recommendations

| # | Recommendation | Basis |
|---|---|---|
| P1 | **Run behind a production WSGI server** (e.g. gunicorn/uWSGI with multiple workers) instead of the Flask dev server with debug on. | 09_Performance_Results.md; the dev server is single-process and debug/reloader add overhead |
| P2 | **Cap `per_page`** (and the web list) server-side so one request cannot return every task. | TC-PERF-004 climbs fastest with load; OC-014 / OB-03 / lead L16 (per_page=-1 returns all) |
| P3 | **Plan login capacity for scrypt's cost**, or tune the hashing work factor. Login is the first endpoint to degrade (p95 684 ms at 50 VUs, CPU 311 %, RSS 1.35 GB) because scrypt is memory-hard. | TC-PERF-005; login-memory finding (09) |

## Testing limitations (Stage 7)

- **Course-safe security testing only:** no active/automated scanning (by design, brief: "Do not conduct uncontrolled penetration testing"); destructive payloads excluded.
- **Session forging not exercised:** the hard-coded key weakness (DEF-031) was confirmed by static review only; forging a cookie was out of scope (decision D3).
- **ZAP passive scan not executed** (OC-016, optional, out of time).
- **No HTTPS:** the app runs over plain HTTP locally, so transport mitigations (Secure cookie, HSTS) could not be exercised (OC-011).
- **Performance on the dev server, debug on, single shared M1 CPU, localhost, small data (5 × 200 tasks), one run per scenario** (no variance) – high-VU numbers partly reflect client load. One scenario (003 _a) was invalidated by a system sleep and re-run.
- **Independent peer review of Stage 7 not performed** (SQA-lead review only) – recorded as a process limitation.

## Residual risk

The high-impact access-control and injection findings (DEF-028 Critical, DEF-022 re-rated Critical, DEF-029 Major) remain **Open**; absence of a finding in a course-safe test is not proof of security. A production deployment should re-test these after fixes, ideally with an authenticated DAST pass.
