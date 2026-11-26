"""Stage 8 HTTP-level HTML checks (AT-020..023) for open defects found by manual accessibility and
compatibility tests (decision Q6).

They are **proxies**: each checks one deterministic part of a manual TC's Expected Result in the
returned HTML. They do not replace the manual TC (screen reader output, visual layout and WCAG
judgement stay manual). Expected Results are copied from the frozen TC row and the defect.
"""
import pytest
from support import Checks

from aut_support import (empty_table_headers, task_id, toggle_button_names, unlabelled_controls,
                         viewport_content, web_create)

pytestmark = [pytest.mark.http, pytest.mark.proxy, pytest.mark.regression]


@pytest.fixture
def pages(web_user, client):
    """Logged-in client with one task, plus a logged-out client."""
    c = web_user("at_html_user")
    web_create(c, "Proxy task")
    return c, task_id(c, "Proxy task"), client("logged out")


def test_at_020_form_labels_are_programmatically_linked(pages):
    """AT-020 - proxy for part of TC-ACC-007 (Every control exposes a name and role that match its
    visible label and purpose).

    Expected (frozen, TestCases row TC-ACC-007): Each form control has an accessible name that
    matches its visible label, and the label is programmatically linked to the control (WCAG 2.2 SC
    1.3.1 Info and Relationships, A; SC 3.3.2 Labels or Instructions, A); every button, link and
    control exposes a name and role that describe its purpose (SC 4.1.2 Name, Role, Value, A);
    VoiceOver announces the label when each field receives focus and the purpose of each button.
    Sources: NFR-02 'labels'; WCAG 2.2 SC 1.3.1, 3.3.2, 4.1.2 (A)

    Source: TC-ACC-007; NFR-02. Test data: -.

    Proxy check (decision Q6): checks the part 'the label is programmatically linked to the
    control': every input, select and textarea on Register, Login, New task and Edit task has a
    <label for>, a wrapping <label> or aria-label/aria-labelledby.

    DEF-010 expected: Each visible label is programmatically tied to its input, so the field's
    accessible name is the label text and assistive technology announces it (WCAG 2.2 SC 1.3.1, SC
    3.3.2, SC 4.1.2; NFR-02 "labels").

    Known open defect checked here: DEF-010 (strict xfail via known_defects.json).
    """
    c, tid, anon = pages
    chk = Checks()
    for label, resp in (("/register", anon.get("/register")), ("/login", anon.get("/login")),
                        ("/tasks/new", c.get("/tasks/new")), ("/tasks/<id>/edit", c.get(f"/tasks/{tid}/edit"))):
        bad = unlabelled_controls(resp.text)
        chk.true(not bad, f"{label}: controls without a linked label: {bad}")
    chk.done()


def test_at_021_no_empty_table_headers(pages):
    """AT-021 - proxy for part of TC-ACC-001 (Automated WAVE check of every screen; confirm each
    reported error against its WCAG criterion).

    Expected (frozen, TestCases row TC-ACC-001): 0 WAVE errors and 0 contrast errors on each screen;
    every non-text element (icons, symbols used as controls) has a text alternative (WCAG 2.2 SC
    1.1.1 Non-text Content, A). Alerts are recorded but are not failures by themselves. If a screen
    has no images, record 'no images present' for that screen; this counts as Pass for that screen.
    Sources: NFR-02; WCAG 2.2 AA (A-2); Brief W3: "Conduct a basic accessibility review using WCAG
    concepts introduced in class."

    Source: TC-ACC-001; NFR-02. Test data: Seed tasks visible on the task list.

    Proxy check (decision Q6): checks the WAVE error 'empty table header' (one cause of the expected
    '0 WAVE errors'): every <th> of the task table has text or aria-label.

    DEF-011 expected: Every column header identifies its column, so the table structure is available
    to assistive technology (WCAG 2.2 SC 1.3.1).

    Known open defect checked here: DEF-011 (strict xfail via known_defects.json).
    """
    c, _, _ = pages
    empty = empty_table_headers(c.get("/").text)
    assert not empty, f"task list: empty header cells in {empty}"


def test_at_022_toggle_button_name_describes_action(pages):
    """AT-022 - proxy for part of TC-ACC-007 (Every control exposes a name and role that match its
    visible label and purpose).

    Expected (frozen, TestCases row TC-ACC-007): Each form control has an accessible name that
    matches its visible label, and the label is programmatically linked to the control (WCAG 2.2 SC
    1.3.1 Info and Relationships, A; SC 3.3.2 Labels or Instructions, A); every button, link and
    control exposes a name and role that describe its purpose (SC 4.1.2 Name, Role, Value, A);
    VoiceOver announces the label when each field receives focus and the purpose of each button.
    Sources: NFR-02 'labels'; WCAG 2.2 SC 1.3.1, 3.3.2, 4.1.2 (A)

    Source: TC-ACC-007; NFR-02. Test data: -.

    Proxy check (decision Q6): checks the part 'every button ... exposes a name ... that describe[s]
    its purpose' for the done/open toggle: its name (aria-label, title or text) contains words, not
    only a glyph.

    DEF-014 expected: The button's accessible name describes what it does (WCAG 2.2 SC 4.1.2, SC
    1.1.1).

    Known open defect checked here: DEF-014 (strict xfail via known_defects.json).
    """
    c, _, _ = pages
    names = toggle_button_names(c.get("/").text)
    if not names:
        raise RuntimeError("no toggle button on the task list")
    glyph_only = [n for n in names if not any(ch.isalpha() for ch in n)]
    assert not glyph_only, f"toggle button names without words: {glyph_only}"


def test_at_023_viewport_meta_tag_present(pages):
    """AT-023 - proxy for part of TC-CMP-005 (Task list, new task form and dashboard are usable at 375
    and 768 px in Chrome).

    Expected (frozen, TestCases row TC-CMP-005): At 375 and 768 px width the page fits the viewport
    width, text is readable without pinch-zoom, controls are usable, and there is no horizontal
    scrolling (data tables excepted). Screens: Task list, New task, Dashboard; the task can be
    created at 375 px. Sources: NFR-03; STQA06, UI test checklist: "Mobile responsiveness"; Brief
    W3: "Test selected browser/configuration combinations available to the group."

    Source: TC-CMP-005; NFR-03, NFR-02. Test data: DevTools device toolbar (Cmd+Shift+M),
    Responsive, width 375 then 768; title 'CMP Chrome 375 task' created at 375 px.

    Proxy check (decision Q6): checks a necessary condition of 'the page fits the viewport width':
    the Task list, New task and Dashboard pages declare <meta name="viewport"
    content="width=device-width ..."> (recon lead L17); fitting, readability and usability stay
    manual.

    DEF-016 expected: At 375 and 768 px width the page fits the viewport width, text is readable
    without pinch-zoom, controls are usable, and there is no horizontal scrolling (data tables
    excepted).

    Known open defect checked here: DEF-016 (strict xfail via known_defects.json).
    """
    c, _, _ = pages
    chk = Checks()
    for path in ("/", "/tasks/new", "/dashboard"):
        content = viewport_content(c.get(path).text)
        chk.true(content is not None and "width=device-width" in content.replace(" ", ""),
                 f"{path}: viewport meta = {content!r}")
    chk.done()
