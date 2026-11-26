# Change Log – Security and Performance Testing (Stage 7)

**Frozen Expected Results:** the Expected Results of TC-SEC-### and TC-PERF-### were written in Stage 7B (2026-11-09), before any execution, from the oracle (README/REQ/NFR → STQA08 quoted → OWASP Top Ten as named in STQA08 s.6). After 7B they change only with an entry here, approved by the SQA lead, stating the old text, the new text and the reason. A test that fails is a finding about the app; expected values are never adjusted to the app's behaviour.

## Design changes

| Date | Item | Change | Reason | Approved by |
|---|---|---|---|---|
| 2026-11-09 | 00_Recon_Sec_Perf.md | STQA07 slide number added after 'Never trust client input' (s.10) | Citation completeness | SQA lead (7B instruction) |
| 2026-11-09 | Stage 7B design | Threat model, scope, 18 TC-SEC, 6 TC-PERF, OC-007..016, test suite, k6 scripts created; all Not Run | Stage 7B test design | – |

| 2026-11-09 | TC-SEC-008, TC-SEC-009 | Reclassified from pass/fail test cases to observation checks OC-017 (whether refused logins/input are logged) and OC-018 (whether changes are attributable). No documented logging requirement (NFR-01 does not cover repudiation; STQA08 s.8 'Logging and auditing' is a mitigation, not a requirement), so under A-7 they record only – consistent with Stage 6 OC-006. The TC-SEC-008/009 IDs are retired (no renumber); workbook rows and the NFR-01 RTM link updated. | A-7 (no sourced pass/fail rule) | SQA lead (7B finalisation) |
| 2026-11-09 | TC-SEC-001 Expected; threat row S1; OC-007 | Added STQA08 s.8 STRIDE mitigation citations (Spoofing 'Secure authentication protocols', Denial of Service 'Rate limiting'); the lockout/limiting part stays recorded-only (OC-007), the 401/no-session hard assertion is unchanged (REQ-05) | Oracle completeness | SQA lead |

## Payload approvals

| Date | Class | Payloads (as in 04_Security_Test_Data.md) | Approved by | Commit |
|---|---|---|---|---|
| 2026-11-09 | P1, P2, P4, P5, P6, P7 | Supplied and approved by the SQA lead in 04_Security_Test_Data.md; P1/P2/P4/P7 strings mirrored byte-exact into tests/payloads.json by a parser (verified: each JSON string appears verbatim, backtick-wrapped, in the data file); P5 alterations and P6 page defined in the data file / sec_support.py | SQA lead | 7B finalisation |

## Evidence redaction

| Date | File | Change | Reason |
|---|---|---|---|
| 2026-11-09 | evidence/EV_OC-009_2026-11-09_a.png | Blacked out the session cookie **Value** cell (DevTools Application > Cookies). The placed screenshot still showed the start of the cookie value (eyJ...); the cell is now solid black. Nothing else changed. | No session cookie value may enter the repo (02_Scope_and_Approach.md Section 6) |

## Code fixes after execution

| Date | Test / file | Fix | Reason | Expected Result changed? |
|---|---|---|---|---|
| 2026-11-11 (perf run) | perf/lib.js (apiLogin, get) | Carry the session cookie per VU and send it as a header on every request. k6 resets the cookie jar between iterations, so the iteration-0 login did not persist: iterations 1+ received 302 (web) / 401 (API), so TC-PERF-001/003/004/006 measured redirects, not the authenticated pages (no 5xx either way). TEST BUG - fixed the k6 helper only; re-ran on a fresh seeded copy. Run 1 (buggy) k6 output kept outside the repo (tools_out/stage7/perf_run1_buggy/). | Test code wrong (auth not maintained across iterations) | No |

## Invalid runs

| Date | Scenario | Why invalid | Action |
|---|---|---|---|
| 2026-11-11 | TC-PERF-003 run _a | macOS entered 'Low Power Sleep' for 914 s at 20:55:03 (battery 1%) during the 50-VU step; 10 in-flight requests froze and completed on wake at 21:10:17, giving a 913,003 ms max and deflated throughput (pmset -g log). 002/004/005/006 ran before or after the sleep and are unaffected. | Run _a files kept (EV_TC-PERF-003_2026-11-11_a.*, marked invalid); TC-PERF-003 re-run as _b on a fresh seeded copy under `caffeinate -dims` (no sleep, pmset verified); workbook uses _b. |

## Run record

| Run | Date | Scope | Result | Test bugs found | Re-runs |
|---|---|---|---|---|---|
| _a | 2026-11-09 | Security suite (SEC_PAYLOADS_APPROVED=1) on a fresh hash-checked copy, guard passed | 6 Pass, 8 Fail, 0 Blocked, 0 Error; 5 automated OCs recorded (skipped); 2 manual TCs Not Run | None: all 8 failures triaged as app results (b) | None |
| perf | 2026-11-11 | TC-PERF-001..006 + recovery on a fresh seeded copy (5x200), k6 v2.3.0, guard passed | All 6 Pass (0 load 5xx; recovered after stress). 001-005 thresholds OK; 006 crossed the p95<5s stop threshold (breaking point). Run 1 discarded (k6 cookie test bug, fixed) | 1 test bug (perf/lib.js cookie persistence), fixed and re-run | Run 1 (buggy) kept outside the repo |
