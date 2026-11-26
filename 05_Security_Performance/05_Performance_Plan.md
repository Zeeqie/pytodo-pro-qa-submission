# Performance Plan (Stage 7)

Brief: "Select busy pages/endpoints for a controlled performance experiment", "Define workload and environment before execution", "Measure response time and, where supported, throughput and error rate", "Observe behaviour as simulated load increases and state the limitations of the experiment". Requirement NFR-04; risk R-13. Status: design, nothing run (scripts checked with `k6 inspect` only).

## 1. Objective

Measure how the busy pages and endpoints of the supplied app respond as simulated load increases from 1 to 50 virtual users, and observe behaviour beyond the highest step (optional stress), on a fixed, documented environment.

## 2. Pages/endpoints and test cases

| TC | Scenario | Requests per iteration | Why busy | Script |
|---|---|---|---|---|
| TC-PERF-001 | Single-user baseline | GET /, GET /dashboard, GET /api/tasks, GET /api/dashboard (20 iterations, 1 VU) | Reference times without contention | `perf/perf_001_baseline.js` |
| TC-PERF-002 | Web task list | GET / | Whole list, no pagination (L35), urgency per row | `perf/perf_002_task_list.js` |
| TC-PERF-003 | Dashboard | GET /dashboard, GET /api/dashboard | Counters over all tasks (R-13) | `perf/perf_003_dashboard.js` |
| TC-PERF-004 | API task list | GET /api/tasks, ?q=, ?per_page=100 | Main API read, search, larger page | `perf/perf_004_api_tasks.js` |
| TC-PERF-005 | Login | POST /api/login (valid credentials) | Password-hash cost; STRIDE D3 | `perf/perf_005_login.js` |
| TC-PERF-006 (optional) | Stress + recovery | GET /, GET /api/tasks, no think time; recovery login + list after the load | Beyond the highest step | `perf/perf_006_stress.js` |

## 3. Workload (D8, D9)

| Item | Value |
|---|---|
| Seed data | 5 users (`perf_1`..`perf_5`) × 200 tasks, valid ISO dates only, ~20 % done (`perf/seed_data.py`) |
| Virtual users | Share the 5 accounts (VU n uses perf_((n−1) mod 5)+1); each VU logs in once (except TC-PERF-005, which logs in every iteration) |
| Steps (002-005) | 1 / 5 / 10 / 25 / 50 virtual users; 30 s ramp + 1 min hold per step, 10 s ramp-down (7 min 40 s) |
| Think time | 1 s per iteration (`THINK_TIME`) |
| Stress (006, optional) | 0→100 VUs in 30 s, 1 min hold, no think time, 10 s ramp-down, then the recovery check |
| Cap | 15 min per scenario |

## 4. Environment

Same as [02_Scope_and_Approach.md](02_Scope_and_Approach.md) Section 7: Apple M1, 8 cores, 8 GB, macOS 26.5; Flask 3.0.3 dev server (Werkzeug 3.1.9, Python 3.12.15), debug setting as supplied, README-exact start in a fresh disposable copy; k6 v2.3.0 on the same machine; base URL http://127.0.0.1:5000. One scenario at a time; no other heavy programs running.

## 5. Metrics (STQA08 s.13)

| Metric | Source | STQA08 s.13 |
|---|---|---|
| Response time: avg, p90, p95, max (per request name and per step) | k6 `http_req_duration` | "Response Time – Time to process a request" |
| Latency (time to first byte) | k6 `http_req_waiting` | "Latency – Delay before response" |
| Throughput (requests/s) | k6 `http_reqs` rate | "Throughput – Requests processed per second" |
| Error rate | k6 `http_req_failed`; custom `server_5xx` | (brief: "error rate") |
| Server CPU % and memory (RSS) every 5 s | `run_perf.py` sampler (`ps`) → `_server.csv` | "Resource Usage – CPU / Memory utilization" |

Output per scenario: `perf/results/TC-PERF-###_<date>_summary.json` (k6 summary), `TC-PERF-###_<date>.csv` (every request), `TC-PERF-###_<date>_server.csv`.

## 6. Stop criteria (not pass criteria)

Coded as k6 thresholds with `abortOnFail` in `perf/lib.js`: error rate > 5 % for 30 s; p95 > 5 s for 30 s; load-caused 5xx above 1 % for 10 s. Watched by the tester: client CPU saturated (k6 process near 100 % of the machine) → stop with Ctrl+C and record. 15 min cap per scenario. A stopped run is a result (the step where it stopped is reported), not a test failure by itself.

## 7. Oracle (D10)

No documented performance target exists (02_Scope_and_Approach.md Section 2). Therefore:

| TC | Expected Result |
|---|---|
| All | No 5xx caused by load at any step (A-4) |
| TC-PERF-006 | After the stress load stops, a fresh login and GET /api/tasks both return 200 (STQA08 s.14 'System failure and recovery') |
| All | Response times, throughput and error rate are **measured and interpreted** (trend per step, knee point, comparison with the baseline), not Pass/Fail |

## 8. Run procedure (for the execution step; not run in 7B)

1. Make a fresh hash-checked copy (`tools_out/stage7_app`), start it as README documents with the console tee'd to `tools_out/stage7/`.
2. `.venv/bin/python 05_Security_Performance/perf/run_perf.py` (add `--stress` for TC-PERF-006). The wrapper checks k6 = v2.3.0, runs the Stage 6 guard (`perf/test_guard.py`) and **refuses to start k6 unless the guard passes**, seeds the data, then runs each scenario with JSON + CSV output and server sampling. Existing results are never overwritten.
3. Stop the copy; integrity check.

## 9. Limitations

Development server (single process, debug and reloader on) is not a production server; client and server share one CPU, so high steps partly measure the client; localhost network has no real latency; small data set; one run per scenario (no repetitions for variance); results are valid for this machine only.
