# Control Flow Analysis (Stage 4A)

Method (lecturer slides STQA05): Step 1 draw the control flow graph (CFG); Step 2 compute cyclomatic complexity V(G) three ways; Step 3 list a basis set of independent paths; Step 4 design one test case per path. Statement and branch coverage will be measured in Stage 4B.

Source: `pytodo-pro/helpers.py` (read-only). Node tables give a short text anchor from each line, not the full line, so the functions are not reproduced; the line numbers and anchors were checked by script against the file (see [tools/verify_node_lines.py](tools/verify_node_lines.py)). Full lines are quoted only for single decisions or spec-vs-code points. Test cases: TC-WB-001 to TC-WB-032 in the TestCases sheet of [PyTodo_QA_Master.xlsx](../07_Test_Management/PyTodo_QA_Master.xlsx).

Fixed test clock: **today = 2026-11-05** (U1), **now = 2026-11-05 12:00:00** (U4).

## Counting rules (apply to all units)

- **Node:** one executable statement (or one atomic condition at condition level). Docstrings, `def` lines and blank lines are not nodes. One virtual **exit** node collects all `return` statements.
- **Decision level:** a predicate node is an `if` statement. A boolean expression that is only returned (e.g. `return len(password) > 8`) is one ordinary node: its value is returned, it does not choose which statement runs next. This matches the decision counts in [code_inventory.csv](code_inventory.csv) for `if` statements.
- **Condition level:** every atomic condition that chooses what is evaluated next becomes its own predicate node. This splits chained comparisons (`3 <= x <= 20` = `3 <= x` and `x <= 20`), short-circuit `and` / `or`, and the hidden loop inside `all(...)`. The **last** condition of a returned `and` expression still does not branch (its value is returned), so it is not a predicate node.
- **Outcome checks:** a returned comparison that is not a predicate node (e.g. helpers.py:49) still has both outcomes (True, False) tested. These are listed per unit.
- **Exceptions:** `datetime.strptime` raises `ValueError` on a badly formatted string (helpers.py:31, 73). This exceptional exit is not drawn as a CFG edge and is not counted in V(G) (McCabe counts normal control flow only). It is tested separately (TC-WB-008, TC-WB-032).
- **Three ways:** (1) regions = enclosed areas of the planar CFG + 1 outer region; (2) predicates + 1; (3) V(G) = E − N + 2. For a connected planar graph whose predicates all have two exits, the three must agree (Euler's formula); any difference would mean a counting error.

---

## U1 `compute_urgency` (helpers.py:12-39)

### Node table

| Node | Line | Text anchor on that line | What happens |
|---|---|---|---|
| 1 | 26 | `today is None` | Decision D1: was a date injected? |
| 2 | 27 | `date.today()` | Use the real system date |
| 3 | 28 | `not due_date_str` | Decision D2: is a due date given? (None or "" = no) |
| 4 | 29 | `"No due date"` | Return label |
| 5 | 31 | `strptime(` | Parse the string to a date (raises ValueError if bad format; not drawn) |
| 6 | 33 | `due <= today` | Decision D3: due today or earlier? |
| 7 | 34 | `"Overdue"` | Return label |
| 8 | 36 | `delta_days =` | Days until due (always ≥ 1 here) |
| 9 | 37 | `delta_days <= 2` | Decision D4: 1-2 days away? |
| 10 | 38 | `"Due Soon"` | Return label |
| 11 | 39 | `"Upcoming"` | Return label |
| 12 | — | (exit) | Function returns |

### CFG

```
              (ENTRY)
                 |
                [1]  L26 today is None?
               T/   \F
             [2]     |
           L27 \     |
                \    |
                [3]  L28 not due_date_str?
               T/   \F
             [4]    [5]  L31 parse due
            L29      |
             |      [6]  L33 due <= today?
             |     T/   \F
             |   [7]    [8]  L36 delta_days
             |   L34     |
             |    |     [9]  L37 delta_days <= 2?
             |    |    T/   \F
             |    |  [10]   [11]
             |    |  L38    L39
              \   |   |     /
               \  |   |    /
                  [12] (EXIT)
```

Edges (E = 15): 1-2, 1-3, 2-3, 3-4, 3-5, 5-6, 6-7, 6-8, 8-9, 9-10, 9-11, 4-12, 7-12, 10-12, 11-12.

### Decisions

| ID | Line | Predicate | Atomic conditions |
|---|---|---|---|
| D1 | 26 | `today is None` | 1 |
| D2 | 28 | `not due_date_str` | 1 |
| D3 | 33 | `due <= today` | 1 |
| D4 | 37 | `delta_days <= 2` | 1 |

No compound conditions, so decision level = condition level: **4 predicates, 4 conditions**.

### Cyclomatic complexity

| Method | Working | V(G) |
|---|---|---|
| Regions | R1 between 1-2-3 and 1-3; R2 between 3-4-12 and 3-5-6-7-12; R3 between 6-7-12 and 6-8-9-10-12; R4 between 9-10-12 and 9-11-12; R5 outer region | **5** |
| Predicates + 1 | 4 + 1 | **5** |
| E − N + 2 | 15 − 12 + 2 | **5** |

All three agree: **V(G) = 5**.

### Basis path set (5 paths)

| Path | Node sequence | Driving input | New edges introduced | TC |
|---|---|---|---|---|
| P1 | 1-2-3-4-12 | `due_date_str=""`, `today` omitted | 1-2, 2-3, 3-4, 4-12 | TC-WB-001 |
| P2 | 1-3-4-12 | `due_date_str=None`, `today=2026-11-05` | 1-3 | TC-WB-002 |
| P3 | 1-3-5-6-7-12 | `"2026-11-04"`, `today=2026-11-05` | 3-5, 5-6, 6-7, 7-12 | TC-WB-003 |
| P4 | 1-3-5-6-8-9-10-12 | `"2026-11-06"`, `today=2026-11-05` | 6-8, 8-9, 9-10, 10-12 | TC-WB-005 |
| P5 | 1-3-5-6-8-9-11-12 | `"2026-11-08"`, `today=2026-11-05` | 9-11, 11-12 | TC-WB-007 |

P1 is the only path through node 2 (real clock). Its input has no due date, so the result does not depend on the real date. Together the 5 paths cover all 15 edges and all 11 statement nodes.

Boundary tests on the same paths: today (TC-WB-004, path P3), today+2 (TC-WB-006, path P4), invalid format (TC-WB-008, exception at node 5).

### Data flow

| Variable | Defined | Used | Note |
|---|---|---|---|
| `today` | 12 (parameter) or 27 | 33 (predicate), 36 | The app never injects `today` (app.py:94, 301, 302, 471, 472), so in the app it is always `date.today()` (local date). |
| `due_date_str` | 12 (parameter) | 28 (predicate), 31 | Comes from the database. The due date is not format-checked when saved (REQ-11 lead), so a bad string reaches line 31 and raises `ValueError` while the list or dashboard is being built. |
| `due` | 31 | 33 (predicate), 36 | Every def-use pair is def-clear (no redefinition in between). |
| `delta_days` | 36 | 37 (predicate) | Line 36 runs only when `due > today`, so `delta_days` is always ≥ 1. Therefore D4 true means 1 or 2 days, which matches the spec at helpers.py:20. |

### Spec vs code

- **L1 / DEF-006:** spec "due date is today -> "Due Today"" (helpers.py:19; README.md:46-47) vs code `if due <= today:` returning "Overdue" (helpers.py:33-34). No node in the CFG returns "Due Today", so no input can produce it; the spec outcome is unreachable. The equal case is absorbed into D3. TC-WB-004 is expected to fail.
- **Invalid date format:** the spec states the input format (helpers.py:23) but not what happens with anything else. Ruling 2026-11-06: the format is an input contract, so the expected result of TC-WB-008 is that `ValueError` is raised. What this does to the task list and dashboard is an app-level question, tested in Stage 6 (lead L11).

---

## U2 `is_valid_password` (helpers.py:42-49)

### Node table

| Node | Line | Text anchor on that line | What happens |
|---|---|---|---|
| 1 | 47 | `isinstance(password, str)` | Decision D1: not a string? |
| 2 | 48 | `return False` | Reject non-strings |
| 3 | 49 | `len(password) > 8` | Return the length check (returned comparison, no branch) |
| 4 | — | (exit) | Function returns |

### CFG

```
        (ENTRY)
           |
          [1]  L47 not isinstance(password, str)?
         T/   \F
       [2]     [3]  L49 return len(password) > 8
       L48      |
          \    /
           [4] (EXIT)
```

Edges (E = 4): 1-2, 1-3, 2-4, 3-4.

### Decisions

| ID | Line | Predicate | Atomic conditions |
|---|---|---|---|
| D1 | 47 | `not isinstance(password, str)` | 1 |
| (outcome check) | 49 | `len(password) > 8` | returned, not a predicate node |

Decision level: **1 predicate**. Condition level: **1 predicate** (the comparison on line 49 is returned, so it does not branch). If line 49 were counted as a decision, V(G) would be 3; we do not count it, but we test both of its outcomes.

### Cyclomatic complexity

| Method | Working | V(G) |
|---|---|---|
| Regions | R1 between 1-2-4 and 1-3-4; R2 outer | **2** |
| Predicates + 1 | 1 + 1 | **2** |
| E − N + 2 | 4 − 4 + 2 | **2** |

**V(G) = 2.**

### Basis path set (2 paths)

| Path | Node sequence | Driving input | TC |
|---|---|---|---|
| P1 | 1-2-4 | `None` | TC-WB-009 |
| P2 | 1-3-4 | `"Abcdefg"` (7 chars) | TC-WB-010 |

Outcome checks on line 49: False (TC-WB-010, 7 chars; TC-WB-013, empty) and True (TC-WB-012, 9 chars). Boundary 8 chars: TC-WB-011.

### Data flow

`password` is defined at 42 (parameter), used at 47 (predicate) and 49. Callers pass the raw value without stripping (app.py:143 for the form; app.py:319 for the API, `data.get("password") or ""`). From the API a non-string JSON value such as the number 12345678 is truthy, so it reaches line 47 and takes path P1. `None` and `""` from the API become `""` and take P2.

### Spec vs code

- **L2 / DEF-001:** spec "passwords must be at least 8 characters long" (helpers.py:44) and the UI message "Password must be at least 8 characters." (app.py:147) vs code `len(password) > 8` (helpers.py:49). TC-WB-011 (8 chars) is expected to fail.

---

## U3 `is_valid_username` (helpers.py:52-58)

### Node table (decision level)

| Node | Line | Text anchor on that line | What happens |
|---|---|---|---|
| 1 | 54 | `isinstance(username, str)` | Decision D1: not a string? |
| 2 | 55 | `return False` | Reject non-strings |
| 3 | 56 | `3 <= len(username) <= 20` | Decision D2: length outside 3-20? |
| 4 | 57 | `return False` | Reject bad length |
| 5 | 58 | `all(` | Check every character (returned) |
| 6 | — | (exit) | Function returns |

### CFG (decision level)

```
        (ENTRY)
           |
          [1]  L54 not isinstance(username, str)?
         T/   \F
       [2]     [3]  L56 not (3 <= len <= 20)?
       L55    T/   \F
        |   [4]     [5]  L58 return all(...)
        |   L57      |
         \   |      /
           [6] (EXIT)
```

Edges (E = 7): 1-2, 1-3, 2-6, 3-4, 3-5, 4-6, 5-6.

### Node table (condition level)

Node 3 is split into its two comparisons, and node 5 into the loop inside `all()` and the two sides of `or`.

| Node | Line | Text anchor on that line | What happens |
|---|---|---|---|
| 1 | 54 | `isinstance(username, str)` | C1: not a string? |
| 2 | 55 | `return False` | Reject non-strings |
| 3a | 56 | `3 <= len(username)` | C2: `3 <= len(username)`? (false skips 3b) |
| 3b | 56 | `len(username) <= 20` | C3: `len(username) <= 20`? |
| 4 | 57 | `return False` | Reject bad length |
| 5L | 58 | `for c in username` | C4: another character `c` left? |
| 5a | 58 | `c.isalnum()` | C5: `c.isalnum()`? (true goes to next character) |
| 5b | 58 | `c == "_"` | C6: `c == "_"`? (false makes `all()` stop) |
| 6T | 58 | `all(` | `all()` returns True (no characters left) |
| 6F | 58 | `all(` | `all()` returns False (first bad character) |
| X | — | (exit) | Function returns |

### CFG (condition level)

```
        (ENTRY)
           |
          [1]  C1 not a str?
         T/   \F
       [2]    [3a] C2 3 <= len?
       L55   F/   \T
        |  [4] <-F-[3b] C3 len <= 20?
        |  L57      |T
        |   |       v
        |   |     [5L] C4 next char? <------------+-------+
        |   |    no/   \yes                       |       |
        |   |  [6T]    [5a] C5 isalnum? ---T------+       |
        |   |  True     |F                                |
        |   |   |      [5b] C6 c == "_"? ---T-------------+
        |   |   |       |F
        |   |   |      [6F] False
         \  |   |      /
           [X] (EXIT)
```

Edges (E = 16): 1-2, 1-3a, 2-X, 3a-4, 3a-3b, 3b-4, 3b-5L, 4-X, 5L-5a, 5L-6T, 5a-5L, 5a-5b, 5b-5L, 5b-6F, 6T-X, 6F-X.

### Decisions and counting

| Line | Decision (decision level) | Atomic conditions (condition level) |
|---|---|---|
| 54 | D1 `not isinstance(username, str)` | C1 |
| 56 | D2 `not (3 <= len(username) <= 20)` | C2 `3 <= len`, C3 `len <= 20` (chained comparison = `and`) |
| 58 | none (returned value) | C4 loop "another character?", C5 `c.isalnum()`, C6 `c == "_"` (`or`; its result is what `all()` tests) |

Decision level: **2 predicates**. Condition level: **6 predicates**.

### Cyclomatic complexity

| Level | Regions | Predicates + 1 | E − N + 2 | V(G) |
|---|---|---|---|---|
| Decision | R1 between 1-2-6 and 1-3-…-6; R2 between 3-4-6 and 3-5-6; R3 outer = **3** | 2 + 1 = **3** | 7 − 6 + 2 = **3** | **3** |
| Condition | one enclosed region per predicate (closed at 1, 3a, 3b, 5L, 5a, 5b; the regions at 5a and 5b are the two loop-back cycles) + outer = **7** | 6 + 1 = **7** | 16 − 11 + 2 = **7** | **7** |

The two levels differ (3 vs 7) only because of the counting rule: the decision-level graph hides the chained comparison and the loop in `all()` inside single nodes. Within each level the three methods agree.

### Basis path sets

Decision level (3 paths):

| Path | Node sequence | Driving input | TC |
|---|---|---|---|
| P1 | 1-2-6 | `None` | TC-WB-014 |
| P2 | 1-3-4-6 | `"ab"` (2 chars) | TC-WB-015 |
| P3 | 1-3-5-6 | `"abc"` (3 chars) | TC-WB-016 |

Condition level (basis set C1-C6, used for test design). `[5a-5L]×k` means the loop body runs k times for k accepted characters:

| Path | Node sequence | Driving input | What is new | TC |
|---|---|---|---|---|
| C1 | 1-2-X | `None` | edges 1-2, 2-X | TC-WB-014 |
| C2 | 1-3a-4-X | `"ab"` | C2 false | TC-WB-015 |
| C3 | 1-3a-3b-4-X | `"abcdefghijklmnopqrstu"` (21) | C3 false | TC-WB-018 |
| C4 | 1-3a-3b-5L-[5a-5L]×3-6T-X | `"abc"` | loop, C5 true, C4 exhausted | TC-WB-016 |
| C5 | 1-3a-3b-5L-[5a-5L]×2-5a-5b-5L-[5a-5L]×3-6T-X | `"qa_bob"` | C5 false, C6 true | TC-WB-019 |
| C6 | 1-3a-3b-5L-[5a-5L]×2-5a-5b-6F-X | `"qa-bob"` | C6 false (early exit) | TC-WB-020 |

C1-C6 cover all 16 edges, so the basis set has **6 paths (6 ≤ V(G) = 7)**. The STQA05 rule is that each independent path must add at least one new edge. A 7th path (for example a 20-character valid username, which only runs the loop more times) adds no new edge, so it is not part of the basis set. Revision 2026-11-06 (audit ruling): Stage 4A listed such a path as "C7"; it was removed from the basis set, and its test TC-WB-017 is kept as a boundary test, "BVA (max length 20)". V(G) = 7 stays an upper bound on the number of independent paths; it is not a count that must be reached.

Extra tests on these paths: maximum length `"abcdefghijklmnopqrst"` (20 chars, path C4 shape with 20 loop iterations; TC-WB-017, BVA), surrounding spaces `" qa_bob "` (path C6, fails on the first character; TC-WB-021) and a non-ASCII letter `"josé_1"` (path C4/C5 shape, C5 true for `é`; TC-WB-022).

### Data flow

- `username` is defined at 52 (parameter) and used at 54, 56 (twice, via `len`) and 58. `c` is defined once per loop iteration at 58 and used twice in the same iteration (C5, C6).
- **The function does not strip spaces.** Lines 52-58 contain no `strip()`. The callers strip before calling: app.py:142 (`request.form.get("username", "").strip()`) and app.py:318 (`(data.get("username") or "").strip()`). That is why TC-BB-009 (spaces around a username in the UI) passed, while the unit itself rejects `" qa_bob "` (TC-WB-021).
- Lead for Stage 6 (recon lead L14, not tested here): app.py:318 calls `.strip()` on any truthy JSON value, so a non-string username (e.g. the number 123) would fail in app.py before `is_valid_username` is reached.

### Spec vs code

- Spec: "usernames must be 3-20 characters, letters/numbers/underscore only" (helpers.py:53); UI message app.py:145. Length (line 56) and character rules (line 58) match the spec for ASCII input.
- **New white-box observation (not a recon lead):** `str.isalnum()` (helpers.py:58) is also true for non-ASCII letters and digits, e.g. `é`, `²`, `١` (checked in Python 3.12.15 on 2026-11-06, built-in only, no app code run). Ruling 2026-11-06: under the literal spec wording `é` is a letter, so TC-WB-022 expects True. Lookalike and non-ASCII usernames are noted as an observation for Stage 7.

---

## U4 `completed_in_last_n_days` (helpers.py:61-75)

### Node table (decision level)

| Node | Line | Text anchor on that line | What happens |
|---|---|---|---|
| 1 | 69 | `not completed_at_str` | Decision D1: not completed? (None or "") |
| 2 | 70 | `return False` | Not counted |
| 3 | 71 | `now is None` | Decision D2: was a time injected? |
| 4 | 72 | `datetime.now()` | Use the real system time |
| 5 | 73 | `strptime(` | Parse (raises ValueError if bad format; not drawn) |
| 6 | 74 | `age =` | Time since completion (timedelta) |
| 7 | 75 | `age.days < n` | Return the window check |
| 8 | — | (exit) | Function returns |

### CFG (decision level)

```
        (ENTRY)
           |
          [1]  L69 not completed_at_str?
         T/   \F
       [2]    [3]  L71 now is None?
       L70   T/   \F
        |  [4]     |
        |  L72 \   |
        |       \  |
        |       [5]  L73 parse completed_at
        |        |
        |       [6]  L74 age = now - completed_at
        |        |
        |       [7]  L75 return ... > 0 and ... < n
         \      /
          [8] (EXIT)
```

Edges (E = 9): 1-2, 1-3, 2-8, 3-4, 3-5, 4-5, 5-6, 6-7, 7-8.

### Condition level

Node 7 is split: **7a** = `age.total_seconds() > 0` (false: `and` stops and returns False); **7b** = `age.days < n` (its value is returned, so it is not a predicate node, see counting rules). Edges change from 6-7, 7-8 to 6-7a, 7a-7b, 7a-8, 7b-8: **N = 9, E = 11**.

```
          ...
          [6]
           |
          [7a] L75 age.total_seconds() > 0 ?
         F/   \T
         |    [7b] L75 return age.days < n
          \   /
           [8] (EXIT)
```

### Decisions and counting

| Line | Decision level | Condition level |
|---|---|---|
| 69 | D1 `not completed_at_str` | C1 |
| 71 | D2 `now is None` | C2 |
| 75 | none (returned value) | C3 `age.total_seconds() > 0` (predicate); `age.days < n` = outcome check only |

Decision level: **2 predicates**. Condition level: **3 predicates** (4 atomic conditions, of which the last is returned).

### Cyclomatic complexity

| Level | Regions | Predicates + 1 | E − N + 2 | V(G) |
|---|---|---|---|---|
| Decision | R1 between 1-2-8 and 1-3-…-8; R2 between 3-4-5 and 3-5; R3 outer = **3** | 2 + 1 = **3** | 9 − 8 + 2 = **3** | **3** |
| Condition | the 3 above, plus R between 7a-8 and 7a-7b-8 = **4** | 3 + 1 = **4** | 11 − 9 + 2 = **4** | **4** |

Decision level V(G) = 3; condition level V(G) = 4. The difference is the `and` on line 75 (counting rule).

### Basis path set

| Path | Node sequence (condition level) | Driving input (`n` = 7 default) | TC |
|---|---|---|---|
| P1 | 1-2-8 | `None` | TC-WB-023 |
| P2 | 1-3-5-6-7a-7b-8 | `"2026-11-01 12:00:00"`, `now=2026-11-05 12:00:00` (4 days ago) | TC-WB-025 |
| P3 | 1-3-4-5-6-7a-7b-8 | `"2000-01-01 00:00:00"`, `now` omitted | TC-WB-026 |
| P4 (condition level only) | 1-3-5-6-7a-8 | `"2026-11-05 12:00:01"`, `now=2026-11-05 12:00:00` (1 s in the future) | TC-WB-030 |

Decision level uses P1-P3 (P2 and P3 written as 1-3-5-6-7-8 and 1-3-4-5-6-7-8). P3 goes through node 4 (real clock); its input is about 26 years old, so the result is False on any real date after 2000-01-08 and does not depend on when the test runs.

Outcome checks for 7b (`age.days < n`): True at 6d 23h 59m 59s (TC-WB-027), False at exactly 7 d (TC-WB-028) and at 7 d + 1 s (TC-WB-029). Other boundaries: `""` (TC-WB-024), age 0 s (TC-WB-031, path P4), invalid format (TC-WB-032, exception at node 5).

### Data flow

| Variable | Defined | Used | Note |
|---|---|---|---|
| `completed_at_str` | 61 (parameter) | 69 (predicate), 73 | Written by the app as `datetime.now().strftime("%Y-%m-%d %H:%M:%S")` (app.py:278, 441), so in normal use the format always matches line 73. |
| `now` | 61 (parameter) or 72 | 74 | The app never injects `now` (app.py:303, 473). Writer (app.py:278, 441) and reader (helpers.py:72) both use local `datetime.now()`, so there is no time-zone offset between them. |
| `completed_at` | 73 | 74 | def-clear |
| `age` | 74 | 75 (twice) | `timedelta.days` is the whole number of days, rounded down: 6 d 23 h 59 m 59 s gives 6, exactly 7 d gives 7. So `age.days < 7` means "less than 7 days", which excludes exactly 7 days. The writer drops microseconds, so in real use `age` is almost never exactly 0. |
| `n` | 61 (parameter, default 7) | 75 | Callers pass `n=7` (app.py:303, 473). |

### Spec vs code

- **L3:** spec "inclusive of exactly N days ago" (helpers.py:63-65) vs code `age.days < n` (helpers.py:75). Exactly 7 days gives `age.days == 7`, which is not `< 7`, so the task is not counted. TC-WB-028 is expected to fail (REQ-21, R-06).
- **New white-box observation (assumption A-1):** `age.total_seconds() > 0` (helpers.py:75) returns False when the task was completed at exactly `now` (age 0). Under assumption A-1 (see Assumptions) a task completed 0 seconds ago is within the last N days, so TC-WB-031 expects True.
- **Future timestamp and invalid format (rulings 2026-11-06):** a completion time after `now` is not within the last N days, so TC-WB-030 expects False. The format "YYYY-MM-DD HH:MM:SS" (helpers.py:67) is an input contract, so TC-WB-032 expects `ValueError`.

---

## Summary

| Unit | N | E | Predicates (decision / condition) | V(G) decision level (3 ways) | V(G) condition level | Basis paths listed |
|---|---|---|---|---|---|---|
| U1 compute_urgency | 12 | 15 | 4 / 4 | 5 / 5 / 5 | 5 | 5 |
| U2 is_valid_password | 4 | 4 | 1 / 1 | 2 / 2 / 2 | 2 | 2 |
| U3 is_valid_username | 6 (11) | 7 (16) | 2 / 6 | 3 / 3 / 3 | 7 | 3 (6) |
| U4 completed_in_last_n_days | 8 (9) | 9 (11) | 2 / 3 | 3 / 3 / 3 | 4 | 3 (4) |

Values in brackets are for the condition-level graph. In every unit the number of basis paths is ≤ V(G) for that level (equal except U3 condition level: 6 ≤ 7, see U3), and every path has a driving input and a test case.

## Assumptions

| ID | Assumption | Used by | Basis |
|---|---|---|---|
| A-1 | "Completed within the last N days" includes a task completed 0 seconds ago (age 0, completed at exactly `now`). | TC-WB-031 | Spec wording helpers.py:63-65; the spec does not mention age 0 explicitly. Agreed in the Stage 4A audit (2026-11-06). |
