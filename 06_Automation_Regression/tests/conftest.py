"""Stage 8 AT tests: Stage 6 guard, evidence log and client reused through aut_harness (no copy).

Selenium: headless Chrome via Selenium Manager. On a failed (or expected-to-fail) browser step a
screenshot and the page source are saved to the run's evidence folder - unless the page is a
Werkzeug debug page, which goes to <workspace>/tools_out/stage8/ and never into the repo.
"""
import sys
from datetime import date

import pytest

sys.dont_write_bytecode = True

import aut_harness  # noqa: E402

s6 = aut_harness.s6
from aut_support import BASE_URL, path_of  # noqa: E402
DEBUG_MARKERS = ("Werkzeug Debugger", "Traceback (most recent call last)", "__debugger__")

stage6_guard = s6.stage6_guard
log = s6.log
client = s6.client
user = s6.user
web_user = s6.web_user


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when != "call":
        return
    item.stage6_outcome = rep.outcome          # read by the Stage 6 evidence log at teardown
    drv = getattr(item, "_driver", None)
    failed = rep.failed or (rep.skipped and hasattr(rep, "wasxfail"))
    if drv is None or not failed:
        return
    try:
        source = drv.page_source
        png = drv.get_screenshot_as_png()
    except Exception:                          # browser already gone: nothing to save
        return
    is_debug = any(m in source for m in DEBUG_MARKERS)
    folder = aut_harness.OUTSIDE_DIR if is_debug else aut_harness.EVIDENCE_DIR
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"EV_{aut_harness.tc_id(item.originalname)}_{date.today().isoformat()}_fail"
    (folder / f"{stem}.png").write_bytes(png)
    (folder / f"{stem}.html").write_text(source, encoding="utf-8")


@pytest.fixture
def driver(request):
    from selenium import webdriver
    opts = webdriver.ChromeOptions()
    for arg in ("--headless=new", "--window-size=1280,900", "--no-first-run", "--disable-extensions"):
        opts.add_argument(arg)
    drv = webdriver.Chrome(options=opts)
    drv.set_page_load_timeout(20)
    request.node._driver = drv
    caps = drv.capabilities
    aut_harness.EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    (aut_harness.EVIDENCE_DIR / "browser_versions.txt").write_text(
        f"browser {caps.get('browserName')} {caps.get('browserVersion')}\n"
        f"chromedriver {caps.get('chrome', {}).get('chromedriverVersion', '').split(' ')[0]}\n"
        f"selenium {__import__('selenium').__version__}\n")
    yield drv
    drv.quit()


def browser_login(drv, username, password):
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    drv.get(BASE_URL + "/login")
    drv.find_element(By.NAME, "username").send_keys(username)
    drv.find_element(By.NAME, "password").send_keys(password)
    drv.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
    WebDriverWait(drv, 10).until(lambda d: path_of(d) == "/")


@pytest.fixture
def browser_user(client, driver):
    """Factory: account registered over HTTP (setup), then logged in through the browser's form."""
    def make(username, password=s6.PW):
        r = client(f"register {username}").api_register(username, password)
        if r.status_code != 201:
            raise RuntimeError(f"setup: register {username} -> {r.status_code}")
        api = client(username)
        if api.api_login(username, password).status_code != 200:
            raise RuntimeError(f"setup: API login {username} failed")
        browser_login(driver, username, password)
        return api
    return make
