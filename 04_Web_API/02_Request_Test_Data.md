# Request and Test Data – Web and API Testing (Stage 6)

The brief's Week 4 deliverable "Request/test data": every request body, form payload, query parameter and data value used by the Stage 6 test cases (TC-WEB-001..025, TC-API-001..050) and observation checks (OC-001..005), grouped by technique. The same values are in the Test Data column of the TestCases sheet and in the test code under [tests/](tests/). Oracle and rules: [01_Scope_and_Approach.md](01_Scope_and_Approach.md).

## Common values

| Item | Value | Why |
|---|---|---|
| Base URL | `http://127.0.0.1:5000` (disposable copy only) | Section 8 of the scope document |
| Standard password (automated) | `Passw0rd123` (11 characters) | Valid under both readings of the password rule, so DEF-001 never blocks setup |
| Standard password (manual) | `Manual12345` (11 characters) | Same reason |
| Usernames | `a###_…` (TC-API-###), `w###_…` (TC-WEB-###, automated), `m###_…` (manual), `oc###_…` (observation checks); all 3-20 characters, letters/digits/underscore | Unique per test case, so tests never share data in one run |
| Dates | `D` = run date; `D+n` written as YYYY-MM-DD (README.md:34), computed at run time | Urgency and dashboard expectations stay valid on any run date |
| Categories | Read from `GET /api/categories` by name (Work, Personal, Study, Urgent) | ids are not assumed |
| JSON requests | `Content-Type: application/json` (set by `requests` `json=`) unless the test sends a raw or form body on purpose | README.md:30-36 request bodies |
| Form requests | `application/x-www-form-urlencoded` with the template field names `username`, `password`, `title`, `description`, `category_id`, `due_date` | Same requests the browser sends |

## Edge values at a glance

| Field | Valid | Invalid / edge |
|---|---|---|
| username | `a13` (3), `a012_xxxxxxxxxxxxxxx` (20) | `ab`, `cd` (2), `a012_yyyyyyyyyyyyyyyy` (21), `a013-dash`, `a013 space`, `a013!`, `a013.dot`, `w004 bad!`, 12345, null, `["a017"]`, true |
| password | `Abcdefgh` (8, per spec), `Abcdefghi` (9) – in the browser (TC-WEB-002), the web form route (TC-WEB-005) and the API (TC-API-014) | `Abcdefg` (7) in the same three channels; 123456789 (number); wrong password `Wrong12345`, `passw0rd123` (case) |
| title | `Mum's birthday`, `a006 report` | missing, `""`, `"   "`, null, 123, true, `["a029"]`, `{"t": 1}` |
| due_date | `2026-02-28`, `2028-02-29`, `2026-12-31`, D±n | `31/12/2026`, `2026/12/31`, `tomorrow`, `2026-1-5`, `next week`, `2026-02-29`, `2026-13-01`, `2026-00-10`, 20261231 (number) |
| category_id | ids from `/api/categories` | 999, 0, -1, `abc`, `"Work"` (name instead of id) |
| done | true, false | `"false"`, `"no"`, `"true"`, 0, 1, null |
| page / per_page | per_page=2, page=0..3 | per_page 0, -1, `abc`; page -1, `abc` |
| task id in URL | own task id | 999999, `abc`, -1 |
| JSON body | object | `["x"]`, `"text"`, 42, no body, form-encoded body |
| Lengths without a documented maximum | – | title, description and password have no documented maximum, so no upper-boundary values are used (oracle gap, 01_Scope_and_Approach.md Section 4) |
| search / filter | `ilk`, `rent`, `alpha`, `beta`, `Mum's`, `O'Brien` | `zzz`, category `Nope`, status `closed` / `DONE`, empty q |

## Data by technique

### EP – valid

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| OC-002 | POST + GET /api/tasks | title oc002 task, Work, D+3 | field set record |
| TC-API-002 | POST /api/register | {"username": "a002_ok", "password": "Passw0rd123"} | valid account |
| TC-API-003 | POST /api/login | {"username": "a003_u", "password": "Passw0rd123"} | correct credentials |
| TC-API-004 | GET /api/categories | logged in | seeded category list |
| TC-API-005 | GET /api/tasks | category=Work&status=open&q=a005&per_page=10 | all documented filters together |
| TC-API-006 | POST /api/tasks | title a006 report, description a006 desc, category Study, due D+5 | all fields valid |
| TC-API-007 | GET /api/tasks/<id> | id of own task | existing id |
| TC-API-008 | PUT /api/tasks/<id> | {"title": "a008 renamed"} | partial update |
| TC-API-009 | DELETE /api/tasks/<id> | id of own task | existing id |
| TC-API-010 | GET /api/dashboard | user with no tasks | all counters 0 |
| TC-API-022 | GET /api/tasks | 7 filter combinations | decision-table rules |
| TC-API-023 | GET /api/tasks | q=ilk / q=rent | substring match |
| TC-API-024 | GET /api/tasks | per_page=2, page=0..3 | page partition |
| TC-WEB-003 | Browser /tasks/new form | category list | only seeded categories offered |

### EP – invalid

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| TC-API-001 | 6 protected endpoints | no session cookie | unauthenticated class |
| TC-API-013 | POST /api/register | a013-dash, 'a013 space', a013!, a013.dot | forbidden characters |
| TC-API-019 | POST /api/login | a019_nobody / Passw0rd123 | unknown user |
| TC-API-020 | POST /api/login | a020_u / Wrong12345; a020_u / passw0rd123 | wrong password, wrong case |
| TC-API-023 | GET /api/tasks | q=zzz | no match |
| TC-API-026 | GET /api/tasks | category=Nope / status=closed / status=DONE | unknown filter values |
| TC-API-027 | GET /api/tasks/<id> | 999999 / abc / -1 | missing and non-numeric ids |
| TC-API-030 | POST /api/tasks | due_date 31/12/2026 / 2026/12/31 / tomorrow / 2026-1-5 | not YYYY-MM-DD |
| TC-API-032 | POST /api/tasks | category_id 999 / 0 / -1 | ids that do not exist |
| TC-API-037 | PUT /api/tasks/<id> | due_date 31/12/2026 / 2026-02-29 | invalid date on update |
| TC-API-037 | PUT /api/tasks/<id> | category_id 999 / "abc" | unknown category on update |
| TC-API-038 | PUT /api/tasks/<id> | id 999999 | id that does not exist |
| TC-API-039 | DELETE /api/tasks/<id> | id 999999 | id that does not exist |
| TC-API-050 | web create, API create, API PUT | 31/12/2026 / 2026/12/31 / tomorrow | bad date in every channel |
| TC-WEB-004 | POST /register (form) | username='w004 bad!', password=Passw0rd123 | space and ! not allowed |
| TC-WEB-007 | POST /tasks/new (form) | due_date=31/12/2026 | day-first format |
| TC-WEB-007 | POST /tasks/new (form) | due_date=next week | free text |
| TC-WEB-008 | POST /tasks/new (form) | category_id=999 | id that does not exist |
| TC-WEB-009 | POST /tasks/<id>/edit (form) | due_date=31/12/2026 | day-first format on edit |
| TC-WEB-016 | 8 protected web routes | no session cookie | logged-out class |
| TC-WEB-020 | web task routes | id 999999 / abc | missing and non-numeric ids |
| TC-WEB-021 | GET / | category=Nope / status=closed / status=DONE | unknown filter values |

### BVA

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| OC-005 | POST /api/register; POST /register | ab / Passw0rd123; oc005_pw / Abcdefg | error message record |
| TC-API-011 | POST /api/tasks | due_date D-1, D, D+1, D+2, D+3, none; one D+3 done | urgency boundaries |
| TC-API-012 | POST /api/register | ab / a13 / a012_+15×x / a012_+16×y | lengths 2, 3, 20, 21 |
| TC-API-014 | POST /api/register | Abcdefg / Abcdefgh / Abcdefghi | password 7, 8, 9 chars |
| TC-API-025 | GET /api/tasks | per_page=0, per_page=-1, page=-1 | zero and negative |
| TC-API-031 | POST /api/tasks | 2026-02-28 / 2026-02-29 / 2028-02-29 | February and leap-year boundary |
| TC-API-031 | POST /api/tasks | 2026-12-31 / 2026-13-01 / 2026-00-10 | month boundaries |
| TC-WEB-002 | Browser /register form | username cd (2 chars) | below 3-20 |
| TC-WEB-002 | Browser /register form | password Abcdefg (7) / Abcdefgh (8) / Abcdefghi (9) | password boundary, browser channel |
| TC-WEB-004 | POST /register (form) | username=cd, password=Passw0rd123 | 2 chars, below minimum 3 |
| TC-WEB-005 | POST /register (form) | Abcdefg / Abcdefgh / Abcdefghi | password 7, 8, 9 chars, web channel |

### Wrong data types

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| TC-API-017 | POST /api/register | username 12345 / null / ["a017"] / true | non-string username |
| TC-API-017 | POST /api/register | password 123456789 | non-string password |
| TC-API-018 | 4 JSON endpoints | ["x"] / "text" / 42 | JSON that is not an object |
| TC-API-021 | POST /api/login | username 12345; password 12345678; ["x"] | malformed body |
| TC-API-025 | GET /api/tasks | per_page=abc, page=abc | not a number |
| TC-API-029 | POST /api/tasks | title 123 / true / ["a029"] / {"t": 1} | non-string title |
| TC-API-032 | POST /api/tasks | category_id "abc" | not a number |
| TC-API-033 | POST /api/tasks | description 123 / {"x": 1} | non-text description |
| TC-API-033 | POST /api/tasks | due_date 20261231; category_id "Work" | number date; name instead of id |
| TC-API-035 | PUT /api/tasks/<id> | done "false" / "no" / "true" (strings) | string instead of boolean |
| TC-API-035 | PUT /api/tasks/<id> | done 0 / 1 / null | number or null instead of boolean |
| TC-API-036 | PUT /api/tasks/<id> | title null / 123 | null and number |
| TC-WEB-008 | POST /tasks/new (form) | category_id=abc | not a number |

### Missing fields

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| TC-API-016 | POST /api/register | {} / username only / password only / empty strings | missing data |
| TC-API-016 | POST /api/register | no body; form-encoded body | wrong or no content type |
| TC-API-021 | POST /api/login | {} / username only / password only / form-encoded | missing data |
| TC-API-028 | POST /api/tasks | no title / title '' / title null | missing title |
| TC-API-028 | POST /api/tasks | form-encoded title=a028 form | not JSON |
| TC-WEB-002 | Browser /register form | username and password empty | required check |
| TC-WEB-003 | Browser /tasks/new form | title empty | required check |
| TC-WEB-004 | POST /register (form) | password=Passw0rd123 only (no username field) | username missing |
| TC-WEB-004 | POST /register (form) | username=w004_nopw only | password missing |
| TC-WEB-006 | POST /tasks/new (form) | description=w006 a (no title field) | title missing |
| TC-WEB-006 | POST /tasks/new (form) | title='' description=w006 b | title empty |
| TC-WEB-010 | POST /tasks/<id>/edit (form) | description=x, no title field | title missing on edit |
| TC-WEB-011 | POST /login (form) | no fields | both missing |
| TC-WEB-011 | POST /login (form) | username=w011_u only | password missing |
| TC-WEB-011 | POST /login (form) | password=Passw0rd123 only | username missing |
| TC-WEB-011 | POST /login (form) | username='' password='' | both empty |

### Edge cases

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| TC-API-015 | POST /api/register | a015_dup twice (Passw0rd123, then Other12345) | duplicate username |
| TC-API-028 | POST /api/tasks | title '   ' (3 spaces) | whitespace-only title |
| TC-API-036 | PUT /api/tasks/<id> | title "" / "   " | empty and whitespace-only |
| TC-API-039 | DELETE /api/tasks/<id> | same id twice | repeated delete |
| TC-API-041 | 7 endpoint/method pairs | PATCH, POST, PUT, DELETE, GET on wrong routes | unsupported methods |
| TC-API-042 | web create, API create, API PUT | title '   ' | same input, three channels |
| TC-API-043 | web create + API create | description '  padded text  ' | surrounding spaces |
| TC-WEB-003 | Browser /tasks/new form | due date 31/02/2026 typed | impossible date |
| TC-WEB-007 | POST /tasks/new (form) | due_date=2026-02-29 | right format, not a real date |
| TC-WEB-019 | 6 web route/method pairs | GET on POST routes, POST on GET routes, PUT, DELETE | unsupported methods |
| TC-WEB-021 | GET / | q= (empty) | empty search |
| TC-WEB-022 | GET | /no-such-page; /tasks/abc/edit; GET on /tasks/<id>/toggle | 404 and 405 pages |
| TC-WEB-023 | error-prone inputs | ["x"]; due 2026-02-29; q=Mum's; title null; unknown page | error page content |

### Apostrophe text

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| TC-API-044 | POST /tasks/new; POST /api/tasks | Mum's birthday (web) / Mum's birthday (api) | apostrophe in title |
| TC-API-045 | GET /?q= ; GET /api/tasks?q= | Mum's / O'Brien | apostrophe in search text |

### Datasets

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| TC-API-022 | POST /api/tasks | DT1 alpha Work open; DT2 beta Work done; DT3 alpha Study open; DT4 beta Study done | decision-table dataset |
| TC-API-024 | POST /api/tasks | a024 P1..P5 | five tasks |
| TC-API-040 | POST /api/tasks | D-2, D+1, D+2, D+5, none, D+3 done | dashboard dataset |
| TC-API-046 | POST /api/tasks | D-3, D+1, D+6, none, D+4 done | comparison dataset |
| TC-API-047 | API workflow | a047_u; a047 task Work D+3 → a047 renamed D+1 | life cycle |
| TC-API-048 | API workflow | 4 tasks across Study/Personal/Work, 1 done | week plan |
| TC-API-049 | API create + web toggle/delete | a049 shared task | mixed channels |
| TC-WEB-024 | Web workflow | w024_u; w024 task D+3 | journey |
| TC-WEB-025 | Web workflow | w025 task Work D+5 → w025 edited Study D-3 | edit journey |

### State transition

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| OC-003 | PUT /api/tasks/<id> | done true then false | completed_at record |
| TC-API-034 | PUT /api/tasks/<id> | done true, then done false | Open → Done → Open |
| TC-WEB-012 | POST /login, GET /, GET /logout | w012_u / Passw0rd123 | session states |

### Session & navigation

| TC | Request | Data value(s) | Class / purpose |
|---|---|---|---|
| OC-001 | POST /api/register then GET /api/tasks | oc001_u / Passw0rd123 | auto-login record |
| OC-004 | Browser GET of a 500 URL | test user from the automated run | debug page record |
| TC-WEB-001 | POST /login, GET /, GET /api/tasks | w001_u / Passw0rd123 | one cookie, both channels |
| TC-WEB-013 | Browser login/logout | m013_u / Manual12345 | cookie flags record |
| TC-WEB-014 | Browser Back after /logout | task 'M013 private' | cached page check |
| TC-WEB-015 | 2 clients | w015_a twice, then w015_b | multiple logins |
| TC-WEB-017 | Web forms | w017_u; w017 task → w017 edited | redirect chains |
| TC-WEB-018 | All screens | every href + style.css | link status check |
