"""Stage 8 helpers: read the web pages the manual tests looked at, and act through the web forms.

The app's HTML is only parsed to find what a tester would read on screen (titles, category,
urgency badge, dashboard counters); Expected Results come from the frozen manual TC rows.
"""
import html
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit

import aut_harness

from support import d, page_text, web_dashboard_counts

__all__ = ["BASE_URL", "path_of", "d", "page_text", "web_dashboard_counts", "rows", "titles_on_page",
           "row", "nav_user", "web_create", "task_id", "web_edit", "toggle", "unlabelled_controls",
           "empty_table_headers", "toggle_button_names", "viewport_content"]

BASE_URL = aut_harness.s6.BASE_URL


def path_of(drv):
    """Path of the browser's current URL."""
    return urlsplit(drv.current_url).path


_TR = re.compile(r"<tr([^>]*)>(.*?)</tr>", re.S)
_TD = re.compile(r"<td([^>]*)>(.*?)</td>", re.S)
_TAG = re.compile(r"<[^>]+>")


def _text(fragment):
    return re.sub(r"\s+", " ", html.unescape(_TAG.sub(" ", fragment))).strip()


def rows(resp):
    """Task rows of the web task list as a tester reads them."""
    body = resp.text.split("<tbody>", 1)[-1].split("</tbody>", 1)[0]
    out = []
    for attrs, tr in _TR.findall(body):
        tds = _TD.findall(tr)
        if len(tds) < 5 or 'class="empty"' in tds[0][0]:
            continue
        badge = re.search(r'<span class="badge[^"]*">(.*?)</span>', tds[4][1], re.S)
        out.append({
            "title": _text(tds[1][1]),
            "title_html": tds[1][1].strip(),
            "category": _text(tds[2][1]),
            "due": _text(tds[3][1]),
            "urgency": _text(badge.group(1)) if badge else _text(tds[4][1]),
            "done": "done" in attrs,
        })
    return out


def titles_on_page(resp):
    return {r["title"] for r in rows(resp)}


def row(resp, title):
    for r in rows(resp):
        if r["title"] == title:
            return r
    return None


def nav_user(resp):
    m = re.search(r'<span class="nav-user">(.*?)</span>', resp.text, re.S)
    return _text(m.group(1)) if m else None


def web_create(c, title, description="", category_id="", due_date=""):
    """Submit the New Task form as the browser would (all four fields sent)."""
    resp = c.post("/tasks/new", data={"title": title, "description": description,
                                     "category_id": category_id, "due_date": due_date})
    return c.follow(resp)


def task_id(c, title):
    """Id of the user's task with this title (the web pages show no id; API list, same cookie A-5)."""
    for t in c.get("/api/tasks", params={"per_page": 100}).json():
        if t.get("title") == title:
            return t["id"]
    raise RuntimeError(f"task {title!r} not found for this user")


class _EditForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.values = {}
        self._in_textarea = None
        self._select = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "input" and a.get("name") in ("title", "due_date"):
            self.values[a["name"]] = a.get("value") or ""
        elif tag == "textarea":
            self._in_textarea = a.get("name")
            self.values[self._in_textarea] = ""
        elif tag == "select":
            self._select = a.get("name")
            self.values.setdefault(self._select, "")
        elif tag == "option" and self._select and "selected" in a:
            self.values[self._select] = a.get("value") or ""

    def handle_endtag(self, tag):
        if tag == "textarea":
            self._in_textarea = None
        elif tag == "select":
            self._select = None

    def handle_data(self, data):
        if self._in_textarea:
            self.values[self._in_textarea] += data


def web_edit(c, tid, **changes):
    """Open the edit form, keep its pre-filled values, change only `changes`, submit."""
    p = _EditForm()
    p.feed(c.get(f"/tasks/{tid}/edit").text)
    data = {k: p.values.get(k, "") for k in ("title", "description", "category_id", "due_date")}
    data.update(changes)
    return c.post(f"/tasks/{tid}/edit", data=data)


def toggle(c, tid):
    return c.follow(c.post(f"/tasks/{tid}/toggle"))


# ---------------------------------------------------------------- HTML structure checks (AT-020..023)

class _Controls(HTMLParser):
    """Form controls and how they are labelled (label[for], wrapping label, aria-label/-labelledby)."""

    SKIP_TYPES = {"hidden", "submit", "button", "reset", "image"}

    def __init__(self):
        super().__init__()
        self.controls = []
        self.for_ids = set()
        self._label_depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.for_ids.add(a["for"])
        elif tag in ("input", "select", "textarea"):
            if tag == "input" and (a.get("type") or "text") in self.SKIP_TYPES:
                return
            self.controls.append({"tag": tag, "name": a.get("name"), "id": a.get("id"),
                                  "aria": bool(a.get("aria-label") or a.get("aria-labelledby")),
                                  "wrapped": self._label_depth > 0})

    def handle_endtag(self, tag):
        if tag == "label" and self._label_depth:
            self._label_depth -= 1


def unlabelled_controls(page_html):
    p = _Controls()
    p.feed(page_html)
    return [f"{c['tag']} name={c['name']!r}" for c in p.controls
            if not (c["wrapped"] or c["aria"] or (c["id"] and c["id"] in p.for_ids))]


def empty_table_headers(page_html):
    out = []
    for i, (attrs, inner) in enumerate(re.findall(r"<th([^>]*)>(.*?)</th>", page_html, re.S), start=1):
        if not _text(inner) and "aria-label" not in attrs:
            out.append(f"column {i}")
    return out


def toggle_button_names(page_html):
    """Accessible name of each done/open toggle button (aria-label, else title, else its text)."""
    names = []
    for attrs, inner in re.findall(r'<button([^>]*class="check-btn"[^>]*)>(.*?)</button>', page_html, re.S):
        m = re.search(r'aria-label="([^"]*)"', attrs) or re.search(r'title="([^"]*)"', attrs)
        names.append(html.unescape(m.group(1)) if m else _text(inner))
    return names


class _Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.viewport = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("name") or "").lower() == "viewport":
            self.viewport = a.get("content") or ""


def viewport_content(page_html):
    p = _Meta()
    p.feed(page_html)
    return p.viewport
