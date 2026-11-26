"""Stage 8 automated tests in a real browser (Selenium, headless Chrome) – AT-004, 009, 018, 019.

Used only where browser behaviour is part of the check (rendered text, JavaScript confirm dialog,
the browser's own form checks, Back after logout). Expected Results are copied from the frozen
TestCases row. Setup (accounts, tasks, login) is done in fixtures; a missing page element raises
RuntimeError (reported as an error), so only the checked outcome can become an expected failure.
"""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from support import Checks

from aut_support import BASE_URL, d, path_of

pytestmark = pytest.mark.selenium


def _title_cells(drv):
    return drv.find_elements(By.CSS_SELECTOR, "td.title-cell")


def _row_of(drv, text):
    for tr in drv.find_elements(By.CSS_SELECTOR, "table.task-table tbody tr"):
        if text in tr.text:
            return tr
    return None


@pytest.mark.regression
def test_at_004_title_with_html_characters_shown_literally(browser_user, driver, log):
    """AT-004 automates TC-BB-027 - Special characters in a title are shown literally.

    Expected (frozen, TestCases row TC-BB-027): List shows the text exactly as typed, including
    '<b>' and '</b>' as visible characters (not rendered as bold)

    Source: TC-BB-027; REQ-09. Test data: title: Test <b>bold</b> & co.

    Known open defect at automation time: DEF-005 (strict xfail via known_defects.json).
    """
    browser_user("at004_alice")
    driver.find_element(By.LINK_TEXT, "+ New Task").click()
    driver.find_element(By.NAME, "title").send_keys("Test <b>bold</b> & co")
    driver.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    WebDriverWait(driver, 10).until(lambda dr: path_of(dr) == "/")
    cells = [c for c in _title_cells(driver) if "bold" in c.text]
    if not cells:
        raise RuntimeError("task row not found after create")
    shown = cells[0].text
    bold = driver.execute_script("return arguments[0].querySelector('b') !== null;", cells[0])
    log.observe(f"list shows {shown!r}; rendered as bold element: {bold}")
    assert shown == "Test <b>bold</b> & co", f"list shows {shown!r} (rendered bold: {bold})"


@pytest.fixture
def late_task_in_browser(browser_user):
    api = browser_user("at009_alice")
    if api.post("/api/tasks", json={"title": "Late task", "due_date": d(-1)}).status_code != 201:
        raise RuntimeError("setup: 'Late task' not created")


def test_at_009_delete_after_confirm(late_task_in_browser, driver, log):
    """AT-009 automates TC-BB-035 - Delete a task after confirming.

    Expected (frozen, TestCases row TC-BB-035): Task removed from the list

    Source: TC-BB-035; REQ-14. Test data: -.
    """
    driver.get(BASE_URL + "/")
    tr = _row_of(driver, "Late task")
    if tr is None:
        raise RuntimeError("'Late task' not in the list")
    tr.find_element(By.CSS_SELECTOR, "button.link-btn").click()
    alert = WebDriverWait(driver, 5).until(EC.alert_is_present())
    log.observe(f"confirm dialog text: {alert.text!r}")
    alert.accept()
    WebDriverWait(driver, 10).until(EC.staleness_of(tr))
    assert _row_of(driver, "Late task") is None, "task still in the list after OK"


def _submit_register(drv, username, password):
    drv.get(BASE_URL + "/register")
    if username:
        drv.find_element(By.NAME, "username").send_keys(username)
    if password:
        drv.find_element(By.NAME, "password").send_keys(password)
    drv.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    try:
        WebDriverWait(drv, 3).until(lambda dr: path_of(dr) == "/" or dr.find_elements(By.CSS_SELECTOR, "p.error"))
    except Exception:
        pass  # browser blocked the submit: nothing happened
    error = drv.find_elements(By.CSS_SELECTOR, "p.error")
    return path_of(drv), (error[0].text if error else None)


@pytest.mark.regression
def test_at_018_register_form_rules_and_password_boundary(driver, log):
    """AT-018 automates TC-WEB-002 - Record which register-form rules the browser enforces and check
    that browser hint and server agree at the password boundary 7/8/9.

    Expected (frozen, TestCases row TC-WEB-002): Hard: an empty form creates no account (STQA07 s.8
    'Required field check'); the 2-character username is refused with an error message (REQ-02,
    /register UI hint '(3-20 chars, letters/numbers/underscore)', Stage 3 TC-BB-002..008); the
    7-character password is refused, the 8- and 9-character passwords are accepted, so the hint
    '(min 8 characters)' and the server rule agree (REQ-03, /register UI hint '(min 8 characters)',
    Stage 3 TC-BB-010..012; STQA07 s.10 'Maintain consistent validation rules'). Recorded only:
    which of these checks the browser itself performs (STQA07 s.10: client-side validation is
    optional).

    Source: TC-WEB-002; REQ-02, REQ-03. Test data: Both fields empty; username cd / Manual12345;
    m002_pw7 / Abcdefg (7); m002_pw8 / Abcdefgh (8); m002_pw9 / Abcdefghi (9).

    Known open defect at automation time: DEF-001 (strict xfail via known_defects.json).
    """
    chk = Checks()
    driver.get(BASE_URL + "/register")
    attrs = {n: {a: driver.find_element(By.NAME, n).get_attribute(a) for a in ("required", "minlength", "maxlength", "pattern")}
             for n in ("username", "password")}
    log.observe(f"input attributes (recorded only): {attrs}")
    where, err = _submit_register(driver, "", "")
    missing = driver.execute_script("return document.querySelector('input[name=username]').validity.valueMissing;")
    log.observe(f"empty form: stays on {where}, browser valueMissing={missing}, page error {err!r}")
    chk.true(where == "/register" and err is None, "empty form was submitted")
    for name, pw, accepted in (("cd", "Manual12345", False), ("m002_pw7", "Abcdefg", False),
                               ("m002_pw8", "Abcdefgh", True), ("m002_pw9", "Abcdefghi", True)):
        where, err = _submit_register(driver, name, pw)
        log.observe(f"{name}/{len(pw)}-char password: page {where}, error {err!r}")
        if accepted:
            chk.true(where == "/", f"{name} with a {len(pw)}-character password was refused ({err!r})")
        else:
            chk.true(where == "/register" and bool(err), f"{name} with {pw!r} was not refused with a message")
        driver.get(BASE_URL + "/logout")
    chk.done()


@pytest.fixture
def m014_on_list(browser_user, driver):
    api = browser_user("m014_u")
    if api.post("/api/tasks", json={"title": "M013 private"}).status_code != 201:
        raise RuntimeError("setup: 'M013 private' not created")
    driver.get(BASE_URL + "/")


def test_at_019_back_after_logout_requires_login(m014_on_list, driver, log):
    """AT-019 automates TC-WEB-014 - After logout, the browser Back button does not give access to the
    app again.

    Expected (frozen, TestCases row TC-WEB-014): Hard: after logout every action and reload requires
    login (REQ-06 'log out … ends the session'; STQA07 s.16 'logout behavior', 'back/forward browser
    functionality'). Recorded only: whether Back shows the cached task list with data, and the
    Cache-Control header (STQA07 s.17 'caching behavior validation'); security impact in Stage 7
    (NFR-01, lead L26). Re-sending a saved pre-logout cookie (session replay) is not done here
    (Stage 7, lead L39).

    Source: TC-WEB-014; REQ-06. Test data: Task 'M013 private'.
    """
    chk = Checks()
    driver.find_element(By.LINK_TEXT, "Log out").click()
    WebDriverWait(driver, 10).until(lambda dr: path_of(dr) == "/login")
    driver.back()
    log.observe(f"Back: page {path_of(driver)}, cached task visible: {'M013 private' in driver.page_source} (recorded only)")
    links = driver.find_elements(By.LINK_TEXT, "Dashboard")
    if links:
        links[0].click()
    else:
        driver.get(BASE_URL + "/dashboard")
    WebDriverWait(driver, 10).until(lambda dr: path_of(dr) in ("/login", "/dashboard"))
    chk.true(path_of(driver) == "/login", f"action after logout reached {path_of(driver)}")
    driver.refresh()
    chk.true(path_of(driver) == "/login", f"reload after logout reached {path_of(driver)}")
    chk.done()
