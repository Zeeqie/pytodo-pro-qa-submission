# Performance Results (Stage 7)

Brief deliverables "Performance results and interpretation" and "Performance/performance limitations". Plan: [05_Performance_Plan.md](05_Performance_Plan.md). Run: 2026-11-11 (clean re-run after a k6 test-code fix, 03_Change_Log.md), on a fresh hash-checked disposable copy, guard passed, seeded 5 users × 200 tasks (seed ~2 s). k6 v2.3.0. TC-PERF-003 run _a was invalidated (a macOS Low Power Sleep of 914 s froze it, inflating max to 913 s) and re-run as _b under `caffeinate -dims`; _b is used here (03_Change_Log.md). Expected Results frozen: no documented performance target, so response times are **measured and interpreted**, not Pass/Fail; the only sourced assertions are no load-caused 5xx (A-4) and recovery after stress (STQA08 s.14 'System failure and recovery').

## Environment

Apple M1 (8 cores, 8 GB), macOS 26.5; Flask 3.0.3 dev server (Werkzeug 3.1.9, Python 3.12.15), debug on as supplied; k6 v2.3.0 on the same machine; http://127.0.0.1:5000. Client and server share the CPU. Server CPU/RSS sampled every 5 s with `ps`. All scenarios (001, 002, 003 _b, 004, 005, 006, recovery) ran on **AC power with Low Power Mode off** (pmset verified: source AC throughout, `lowpowermode 0`). The only power event was the critical-battery **Low Power Sleep** that invalidated 003 run _a, which was re-run as _b under `caffeinate` on AC.

## Per-scenario results

| TC-PERF | Scenario | Req | Throughput (req/s) | avg | p90 | p95 | max | Error % | 5xx % | Peak CPU % | Peak RSS MB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 001 | Baseline 1 VU | 81 | 3.9 | 8 | 20 | 22 | 75 | 0 | 0 | 6 | 73 |
| 002 | Web list GET / (ladder) | 7,222 | 15.7 | 72 | 30 | 91 | 2,905 | 0 | 0 | 265 | 76 |
| 003 _b | Dashboard (ladder) | 15,064 | 32.7 | 10 | 18 | 41 | 244 | 0 | 0 | 12 | 73 |
| 004 | API list per_page=100 (ladder) | 21,086 | 45.8 | 31 | 91 | 138 | 418 | 0 | 0 | 90 | 70 |
| 005 | API login every iter (ladder) | 6,344 | 13.8 | 207 | 570 | 639 | 755 | 0 | 0 | 311 | 1,348 |
| 006 | Stress 100 VUs, no think time | 2,237 | 61.4 | 824 | 3,379 | 5,331 | 9,607 | 0 | 0 | 238 | 1,348 |
| 001 (recovery) | Baseline after stress | 81 | 3.9 | 8 | 20 | 22 | 71 | 0 | 0 | – | – |

Times in ms. TC-PERF-003 shows run _b (clean, no sleep). Run _a is kept but invalid: a macOS Low Power Sleep of 914 s (20:55:03–21:10:17, battery 1%) froze 10 in-flight requests, giving a 913,003 ms max; `pmset -g log` confirms the sleep window exactly matches.

## Per-step response time (p95, 90 s window per VU level)

| Scenario | 1 VU | 5 VU | 10 VU | 25 VU | 50 VU |
|---|---|---|---|---|---|
| 002 web list GET / | 25 | 26 | 32 | 54 | 75 |
| 003 dashboard (_b) | 10 | 15 | 17 | 60 | 46 |
| 004 API list (per_page=100) | 7 | 49 | 82 | 135 | 166 |
| 005 API login | 112 | 117 | 140 | 191 | 684 |

p95 in ms.

## Interpretation

- **No load-caused 5xx in any scenario** (sourced assertion A-4 holds for all 6). No errors at all once authentication was maintained (0 % error rate end to end).
- **Where response time climbs:**
  - **API list (004)** is the most load-sensitive: p95 jumps from 7 ms (1 VU) to 49 ms at just 5 VUs and 166 ms at 50 VUs. The `per_page=100` query over 200 tasks per user, plus urgency computation per row, drives this; it also sustained the highest throughput (45.8 req/s).
  - **Login (005)** is flat (~112–140 ms) up to 10 VUs, then climbs to 191 ms (25 VUs) and **684 ms at 50 VUs** – a clear knee. Login is CPU-bound on password hashing: peak CPU 311 % (3+ cores) and RSS 1.35 GB. This is the app's main scalability limit under concurrency.
  - **Web list (002)** and **dashboard (003 _b)** stay modest (p95 ≤ 75 ms through 50 VUs); the web list's CPU spiked to 265 % but latency stayed low. Dashboard _b peaks at only 12 % CPU / 73 MB.
- **Stress (006, 100 VUs, no think time):** the app did not error (0 5xx) but slowed sharply – p95 5,331 ms, max 9.6 s. p95 first exceeded 5 s about **25 s into the ramp (~83 VUs)** (window p95 6.1 s); the k6 `p95 < 5 s` **stop threshold** then aborted the scenario at ~37 s (~100 VUs) – the intended stress breaking point. 
- **Login memory (threat D3):** login hashes passwords with **scrypt** (Werkzeug default `generate_password_hash`, app.py:151 and app.py:325; DB prefix `scrypt:32768:8:1`). scrypt is deliberately memory-hard, so concurrent logins drove server RSS to **1.35 GB** (TC-PERF-005) and it stayed at 1.35 GB through the stress run (TC-PERF-006 server CSV also 1,348 MB) – the process did **not** release the memory between scenarios, and the recovery baseline ran against that same ~1.35 GB process. No sourced threshold, so no defect; recommendation: size the host for scrypt memory under peak concurrent logins, or tune the hashing cost (10_Limitations_and_Recommendations.md).
- **Ramp-down tail (TC-PERF-002, added 2026-11-12 in Stage 10B from the raw k6 CSV):** in the 10 s ramp-down after the 50-VU step, 154 requests to GET / had a median of about 1.7 s (83 above 1 s) and include the 2,905 ms maximum. This is observed behaviour of the app on the dev server as load drops off, not a measurement artefact. It is why the scenario's overall p95 (91 ms) is higher than any per-step p95 (≤ 75 ms). The cause was not investigated.
- **Recovery:** the single-user baseline re-run immediately after the stress returned to normal (0 % error, p95 22 ms) – the app recovered fully (STQA08 s.14 'System failure and recovery').

## Stop criteria

- **TC-PERF-006 hit the `p95 < 5 s` stop threshold** (p95 5,331 ms) and k6 aborted it (exit 99) – recorded as the stress breaking point, not a test failure.
- No scenario reached the 15-minute cap (each completed in ≤ ~8 min). The error-rate and 5xx stop thresholds were never crossed (both 0 %).

## TC-PERF status (sourced assertions only)

All six **Pass**: no load-caused 5xx in any scenario, and the app recovered after stress. Response times are reported as measured/interpreted, not Pass/Fail (no documented target – NFR-04 note).

## Suspected performance items (no defects written)

No performance defect (no crash, no 5xx, full recovery). For your review:
1. **Login scalability** – password-hash cost makes login the first thing to degrade under concurrency (p95 684 ms at 50 VUs, CPU 311 %). Expected for secure hashing; note for capacity planning, not a defect.
2. **API `per_page=100`** latency climbs fastest with load; a server-side page-size cap (see Stage 6 OB-03 / lead L16) would also help here.
3. **TC-PERF-003 run _a** was a measurement artifact (machine slept); re-run _b is clean (p95 41 ms). Lesson: run performance tests with `caffeinate` and the machine on mains with adequate charge.

## Limitations

Development server (single process, debug and reloader on) is not a production server; client (k6) and server shared one M1 CPU, so the high-VU numbers partly reflect client load; localhost network (no real latency); one run per scenario (no repetition for variance); small data set (5 × 200 tasks). Results are valid for this machine and configuration only.
