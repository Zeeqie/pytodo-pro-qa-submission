# 04_Web_API

Stage 6 – brief "Project Week 4 – Web and API Testing", organised by the three STQA07 layers (client-server validation, API testing, web application testing).

| File | Content |
|---|---|
| [00_Recon_Web_API.md](00_Recon_Web_API.md) | Read-only recon: route inventory, validation comparison, Stage 6/7 boundary, decisions |
| [01_Scope_and_Approach.md](01_Scope_and_Approach.md) | Objectives, scope, oracle A-4, assumptions, oracle gaps, environment procedure, evidence rules |
| [02_Request_Test_Data.md](02_Request_Test_Data.md) | Every request body, form payload and data value, grouped by technique |
| [03_Manual_Runbook.md](03_Manual_Runbook.md) | The 5 manual test cases (sessions M0-M4) and the observation checks OC-001..006 |
| [04_Change_Log.md](04_Change_Log.md) | Design renumbering; code fixes after execution; any approved Expected Result change |
| [05_Observation_Log.md](05_Observation_Log.md) | Behaviour recorded but not judged (OB-01..12) and the results of OC-001..006 |
| [tests/](tests/) | pytest suite: 70 automated test cases (one function per TC ID, A-5 smoke test first) and 4 automated observation checks; guard in `conftest.py` |
| [tests_offline/](tests_offline/) | Offline self-tests of the helper functions (no app, no requests; not test cases) |
| `pytest.ini` | Markers and options for this folder |
| `evidence/` | `EV_TC-<ID>_<date>.log` / `EV_OC-<ID>_<date>.log` (request/response), `EV_TC-<ID>_<date>_a.png` (screenshots) |
| `results/` | `junit_<date>.xml`, `pytest_run_<date>.txt` |

Test cases: TC-WEB-001..025 and TC-API-001..050 in the TestCases sheet of `07_Test_Management/PyTodo_QA_Master.xlsx`. All requests go to a disposable, hash-checked copy of the app with a fresh database (never the live app).

**Status (2026-11-09):** executed. 75 test cases: 45 Pass, 30 Fail, 0 Blocked (run _a automated + manual session). Defects: 11 new (DEF-017..027), 4 re-confirmed (DEF-001, 002, 003, 006). Leads for Stage 7: [../05_Security_Performance/00_Leads_from_Stage6.md](../05_Security_Performance/00_Leads_from_Stage6.md).
