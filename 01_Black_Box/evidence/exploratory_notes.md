# Exploratory Notes (Stage 3 manual execution)

Anything odd noticed **outside** the TC-BB test steps: typos, confusing messages, layout glitches, slowness, unexpected behaviour.
These are observations only, not confirmed defects. Do not investigate beyond the test steps; just record.

Tester: Manual | Browser: Chrome 156.0.8078.80 (version taken from 07_Test_Management/environment/environment_record.md) | App: http://127.0.0.1:5000

| # | Date / time | Page / URL | What I did | What I saw | Nearby TC (if any) | Screenshot (if any) |
|---|---|---|---|---|---|---|
| 1 | 2026-11-05 | | | After a rejected registration (TC-BB-002, 007) both Username and Password fields are cleared, so the user must retype everything. | TC-BB-002, TC-BB-007 | |
| 2 | 2026-11-05 | | | When both username and password are invalid (TC-BB-015) only the username error is shown. | TC-BB-015 | |
| 3 | 2026-11-05 | | | After logging out, Chrome's Back button still shows a stored copy of the My Tasks page (TC-BB-021); any action on it redirects to /login. | TC-BB-021 | |
| 4 | 2026-11-05 | | | A title of spaces only is saved on create (TC-BB-024) and on edit (TC-BB-030; the old title is erased) and shows as an empty row. | TC-BB-024, TC-BB-030 | |
| 5 | 2026-11-05 | | | An empty title is blocked only by the browser's required-field check (TC-BB-025); the server does not check (see 024, 030). | TC-BB-025 | |
| 6 | 2026-11-05 | | | A 300-character title does not wrap and widens the whole My Tasks list, hiding the Category, Due Date, Urgency and Edit/Delete columns at normal zoom (TC-BB-026). Later screenshots were taken with the browser zoomed out because of this. | TC-BB-026 | |
| 7 | 2026-11-05 | | | HTML typed in a title is rendered as HTML on the list (TC-BB-027). | TC-BB-027 | |
| 8 | 2026-11-05 | | | A task due today shows "Overdue", never "Due Today" (TC-BB-044, 048); the dashboard counts it as overdue (TC-BB-049, 050). | TC-BB-044, TC-BB-048, TC-BB-049, TC-BB-050 | |
| 9 | 2026-11-05 | | | Wrong password and unknown username give the same error message (TC-BB-017, 018). | TC-BB-017, TC-BB-018 | |
| 10 | 2026-11-05 | | | The category dropdown lists None, Personal, Study, Urgent, Work in alphabetical order (TC-BB-051). | TC-BB-051 | |
| 11 | 2026-11-05 | | | Test-order note: TC-BB-031 was done in an Incognito window for qa_bob (task id 7). | TC-BB-031 | |
