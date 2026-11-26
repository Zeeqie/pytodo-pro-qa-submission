# 05_Security_Performance

Stage 7 – brief "Project Week 5 - Security and Performance Testing": STRIDE threat table, security test cases and findings, performance objective/workload, results and interpretation, limitations and recommendations. Evidence goes in `evidence/`.

| File | Content |
|---|---|
| [00_Leads_from_Stage6.md](00_Leads_from_Stage6.md) | Leads handed over from Stage 6 (S7-01..11) |
| [00_Recon_Sec_Perf.md](00_Recon_Sec_Perf.md) | Recon: assets, DFD, draft STRIDE, safety rules, decisions D1-D12 |
| [01_Threat_Model_STRIDE.md](01_Threat_Model_STRIDE.md) | Final STRIDE table (30 rows) with reviewed L×I and TC/OC IDs |
| [02_Scope_and_Approach.md](02_Scope_and_Approach.md) | Objectives, documented targets (none for performance), scope, oracle, safety rules, environment, entry/exit, evidence, re-rating method, limitations |
| [03_Change_Log.md](03_Change_Log.md) | Frozen Expected Results rule, payload approvals, code fixes, run record |
| [04_Security_Test_Data.md](04_Security_Test_Data.md) | Payload classes P1, P2, P4-P7 – **pending SQA lead approval, no payloads yet** |
| [05_Performance_Plan.md](05_Performance_Plan.md) | Performance objective, workload, environment, metrics, stop criteria, oracle |
| [06_Manual_Runbook.md](06_Manual_Runbook.md) | Manual TCs (TC-SEC-006, 014) and OCs (007-009, 015-018) |
| [07_Observation_Log.md](07_Observation_Log.md) | Observation checks OC-007..018 (automated + manual results) |
| [08_Security_Results.md](08_Security_Results.md) | Security findings, new defects, Stage 7 re-rating table |
| [09_Performance_Results.md](09_Performance_Results.md) | Performance results per scenario/step, interpretation, limitations |
| [10_Limitations_and_Recommendations.md](10_Limitations_and_Recommendations.md) | Security + performance recommendations (STRIDE/defects), testing limitations |
| `stage7_harness.py` | Imports the Stage 6 guard, evidence log and client (no copy) |
| `tests/` | pytest suite: 14 automated TC-SEC + 5 automated OCs; payload-gated tests skip until payloads are approved |
| `perf/` | k6 v2.3.0 scenarios TC-PERF-001..006, seed script, guard-first wrapper `run_perf.py`; output in `perf/results/` |
| `pytest.ini` | Markers and options for this folder |

Status (2026-11-11): executed. Security 16 TCs (7 Pass, 9 Fail) + 12 OCs; performance 6 TCs (all Pass). New defects DEF-028..031; Stage 7 re-ratings recorded. Limitations and recommendations in 10_Limitations_and_Recommendations.md.
