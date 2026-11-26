# Threat Model – STRIDE (Stage 7)

Brief deliverable "Threat/STRIDE table" (Project Week 5). Built from the recon table in [00_Recon_Sec_Perf.md](00_Recon_Sec_Perf.md) section 3 following STQA08 s.9: "Decompose the Application – Use Data Flow Diagrams (DFDs) …", "Determine the Threats – Apply the STRIDE categories to each component and data flow identified in the DFD", "Determine Mitigation", "Validate". STRIDE letters and violated properties as in STQA08 s.8 (S Authenticity, T Integrity, R Non-repudiability, I Confidentiality, D Availability, E Authorization).

**Risk scale (decision D1):** Likelihood (1–3) × Impact (1–3) from the Risks sheet; **High ≥ 6, Medium ≥ 3, Low < 3**. Each rating was reviewed in 7B; the justification is one line. A rating is a planning judgement, not a test result. Status: design (2026-11-09), nothing executed.

## Assets (from recon section 1)

A1 user accounts · A2 session cookie · A3 tasks · A4 categories · A5 JSON API (9) + web routes (13) · A6 SQLite file `pytodo_pro.db` · A7 Werkzeug debug page and console · A8 server console log · A9 configuration (hard-coded SECRET_KEY, debug setting).

## Data flow and trust boundaries (unchanged from recon)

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

## STRIDE table

| ID | Asset | Threat | Evidence | L | I | Risk | Justification (7B review) | TC/OC IDs |
|---|---|---|---|---|---|---|---|---|
| S1 | A1 login | Unlimited wrong-password attempts, no lockout or delay | recon B10; STQA08 s.11 'credential stuffing'; s.8 mitigations 'Secure authentication protocols' (S), 'Rate limiting' (D) | 2 | **3** | **6 High** | Impact raised 2→3: a guessed password gives full access to that user's tasks | TC-SEC-001 Pass; OC-007 |
| S2 | A2 | Old session still accepted after logout | L39 | 2 | 3 | 6 High | Needs a copied cookie (L2); a working replay is full account access (I3) | TC-SEC-002 Fail → DEF-029 |
| S3 | A9 | Hard-coded SECRET_KEY lets anyone sign a valid session | L13 | **3** | 3 | **9 High** | Likelihood raised 2→3: the key is in the source handed to every reader of the code | TC-SEC-014 Fail → DEF-031 (static) |
| S4 | A1 | Two accounts with the same username | DEF-002 | 3 | 2 | 6 High | Confirmed in Stages 3 and 6; reference row | ref. DEF-002 (not exercised in Stage 7) |
| S5 | A2 | Logout on one client does not end other clients | G11, OB-08 | 2 | 2 | 4 Med | Seen in Stage 6; impact limited to a device the user already used | OC-008 (recorded) |
| S6 | A2 | No session timeout | G12, OB-07 | 2 | 2 | 4 Med | Browser-session cookie only; risk on shared machines | OC-009 (recorded) |
| T1 | A5 search | Search text changes the database query | L5, DEF-022, OC-004 | 3 | 3 | 9 High | Normal text already breaks the query (DEF-022); integrity and confidentiality of all tasks | TC-SEC-003, TC-SEC-004 Fail → DEF-022 |
| T2 | A2 | Modified cookie accepted | STQA08 s.8 'Manipulating cookies' | 1 | 3 | 3 Med | Signed cookie makes acceptance unlikely; impact full account | TC-SEC-005 Pass |
| T3 | A5 forms | Cross-site requests act on a logged-in user (no token, logout via GET, no SameSite) | L8, OB-07 | 2 | 2 | 4 Med | Needs the user to visit another page while logged in; modern browsers' defaults reduce it | TC-SEC-006 Pass (browser default only) |
| T4 | A3 title | Stored HTML/script shown unescaped | L7, DEF-005 | **3** | 2 | **6 High** | Likelihood raised 2→3: HTML rendering of titles already confirmed in Stage 3 (DEF-005) | TC-SEC-007 Fail → DEF-005 |
| T5 | A3 | Invalid data stored via API | DEF-017/019/020/023 | 3 | 2 | 6 High | Confirmed in Stage 6; reference row | ref. DEF-017/019/020/023 |
| R1 | A8 | Refused input / security events not logged | L38, OC-006; STQA08 s.8 Repudiation mitigation 'Logging and auditing' | 3 | 1 | 3 Med | Confirmed in Stage 6 (OC-006); impact is accountability only | OC-017 (recorded) |
| R2 | A8 | No user identity or audit trail for task changes/deletes | OC-006; STQA08 s.8 Repudiation mitigations 'Logging and auditing', 'Transaction records' | 3 | 1 | 3 Med | Access log has no user identity; impact is accountability only | OC-018 (recorded) |
| I1 | A7 | Error page shows traceback, paths, source | DEF-018, OC-004 | 3 | 3 | 9 High | Confirmed in Stage 6 on every 500; reveals code and file system layout | TC-SEC-010 Fail → DEF-018 |
| I2 | A5 | `Server` header reveals Werkzeug/Python versions | OB-11 | 3 | 1 | 3 Med | On every response; helps an attacker pick known weaknesses only | OC-010 (recorded) |
| I3 | A4 | `/api/categories` readable without login | L4 | 3 | 1 | 3 Med | Same as risk R-14; data is four public category names | TC-SEC-011 Fail → DEF-030 |
| I4 | A3 | Another user's task readable | L36 | 2 | 3 | 6 High | Read routes look scoped (L36) but untested; impact is another user's data | TC-SEC-012 Pass |
| I5 | A2 | Session cookie sent over plain HTTP (no Secure) | OB-07; STQA08 s.8 'Unencrypted data transmission' | 2 | 2 | 4 Med | Local-only setup lowers likelihood; on a network the cookie is readable | OC-011 (recorded) |
| I6 | A3 | Task data visible from cache after logout, no Cache-Control | L26, OB-10, TC-WEB-014 | 2 | 2 | 4 Med | Seen in Stage 6; needs access to the same browser | OC-012 (recorded) |
| I7 | A1 | Login errors reveal which usernames exist | – | 2 | 1 | 2 Low | Stage 6 showed one generic web message; only usernames at stake | OC-013 (recorded) |
| I8 | A6 | DB file or source reachable over HTTP | – | 1 | 3 | 3 Med | No static route to the app folder is documented; impact would be all data | TC-SEC-013 Pass |
| I9 | A9 | Secret stored in source code | L13; STQA08 s.5 'hardcoded secrets' (SAST) | **3** | 3 | **9 High** | Likelihood raised 2→3: the value is in the source, as for S3 | TC-SEC-014 Fail → DEF-031 (static) |
| D1 | A3 | One bad due date makes a user's pages fail permanently | DEF-017 | 2 | 3 | 6 High | Needs a direct request (browser picker sends ISO); the user loses access to all own data | TC-SEC-015 Fail → DEF-017 |
| D2 | A5 | `per_page=-1` returns every task in one response | L16, OB-03 | 2 | 2 | 4 Med | Large lists make each response large; no limit documented | OC-014 (recorded) |
| D3 | A1 login | Password hashing cost + no rate limit under concurrency | perf link | 2 | 2 | 4 Med | Hashing is CPU-heavy; measured in the login load scenario | TC-PERF-005 measured (scrypt memory; no defect) |
| D4 | A5 | No request size limit | – | 2 | 2 | 4 Med | No size limit is documented; one oversized request per size only | TC-SEC-016 Pass |
| E1 | A3 | API delete of another user's task | L6, R-02 | **3** | 3 | **9 High** | Likelihood raised 2→3 to match risk R-02 (recon shows the delete is not scoped) | TC-SEC-017 Fail → DEF-028 |
| E2 | A3 | API update / web edit, toggle, delete of another user's task | L36 | **1** | 3 | **3 Med** | Impact stays 3 (another user's data); TC-SEC-018 Pass lowers likelihood to 1 (API PUT and web edit/toggle/delete are owner-scoped), so 1 x 3 = 3 Medium | TC-SEC-018 Pass (re-rated) |
| E3 | A7 | Debug console allows code execution if PIN is known | DEF-018 | 1 | 3 | 3 Med | PIN printed only in the server console; console never opened (observation) | OC-015 (recorded) |
| E4 | A9 | Session forged as any user via known key | L13 | **3** | 3 | **9 High** | Likelihood raised 2→3 with S3/I9; static only, no forging (D3) | TC-SEC-014 Fail → DEF-031 (static) |

Rows per category: **S 6, T 5, R 2, I 9, D 4, E 4 = 30.**

**Note (7B finalisation):** rows R1 and R2 have no documented pass/fail rule – STQA08 s.8 'Logging and auditing' is a mitigation, not a requirement, and NFR-01 does not cover repudiation – so their checks are observation checks OC-017 and OC-018 (A-7), not pass/fail test cases (consistent with Stage 6 OC-006). The former TC-SEC-008/009 IDs are retired; no TC is renumbered. Risk levels (after the E2 Stage 7 re-rate): High 13, Medium 16, Low 1.

**Cross-cutting:** OC-016 (ZAP passive scan, optional, last) supports I2, I5, I6.

## L×I changes in the 7B review

| Row | Recon | 7B | Reason |
|---|---|---|---|
| S1 | 2 × 2 = 4 Med | 2 × 3 = 6 High | Impact of a guessed password is full account access |
| S3 | 2 × 3 = 6 High | 3 × 3 = 9 High | Key is in the source |
| T4 | 2 × 2 = 4 Med | 3 × 2 = 6 High | Already confirmed by DEF-005 |
| I9 | 2 × 3 = 6 High | 3 × 3 = 9 High | Key is in the source |
| E1 | 2 × 3 = 6 High | 3 × 3 = 9 High | Matches Risks sheet R-02 (L3) |
| E2 | 2 × 3 = 6 High | 1 × 3 = 3 Med | Recon shows the routes are scoped |
| E4 | 2 × 3 = 6 High | 3 × 3 = 9 High | Same basis as S3/I9 |

All other rows unchanged.

## Mitigation notes (STQA08 s.9 'Determine Mitigation')

Recorded for the final report, not tested as requirements: rate limiting / lockout (S1, D3); server-side session invalidation or expiry (S2, S5, S6); secret outside the source and debug off in deployment (S3, I1, I9, E3, E4; STQA08 s.11 'Configuration errors – … debug mode enabled'); parameterised queries (T1); output escaping (T4); CSRF token and SameSite (T3); HTTPS + Secure flag (I5; STQA08 s.8 'Encryption (HTTPS)'); Cache-Control on pages with user data (I6); logging and auditing (R1, R2; STQA08 s.8 'Logging and auditing'); authorization checks on every task route (E1, E2; STQA08 s.8 'Authorization checks'); request size limit (D4).
