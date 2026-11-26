"""Seed the disposable copy for the performance runs (decision D8): 5 users x 200 tasks.

Only valid data: due dates are real YYYY-MM-DD dates (README.md:34), categories are the seeded
ones read from GET /api/categories, about 20 % of tasks are marked done. Run ONLY through
run_perf.py, right after the Stage 6 guard has confirmed a fresh copy.
"""
import os
import sys
from datetime import date, timedelta
from urllib.parse import urlsplit

import requests

BASE = os.environ.get("PYTODO_BASE_URL", "http://127.0.0.1:5000").rstrip("/")
PW = os.environ.get("PERF_PASSWORD", "Passw0rd123")
USERS, TASKS = 5, 200


def main():
    if urlsplit(BASE).hostname not in ("127.0.0.1", "localhost"):
        sys.exit(f"seed: base URL {BASE} is not local - refused")
    today = date.today()
    for u in range(1, USERS + 1):
        name = f"perf_{u}"
        s = requests.Session()
        s.headers["User-Agent"] = "pytodo-qa-stage7-seed"
        r = s.post(f"{BASE}/api/register", json={"username": name, "password": PW}, timeout=15)
        if r.status_code != 201:
            sys.exit(f"seed: register {name} -> {r.status_code}")
        r = s.post(f"{BASE}/api/login", json={"username": name, "password": PW}, timeout=15)
        if r.status_code != 200:
            sys.exit(f"seed: login {name} -> {r.status_code}")
        cats = [c["id"] for c in s.get(f"{BASE}/api/categories", timeout=15).json()] + [None]
        for i in range(TASKS):
            due = None if i % 10 == 9 else (today + timedelta(days=(i % 91) - 30)).isoformat()
            payload = {"title": f"perf u{u} task {i:03d}", "description": "seeded for TC-PERF",
                       "category_id": cats[i % len(cats)], "due_date": due}
            r = s.post(f"{BASE}/api/tasks", json={k: v for k, v in payload.items() if v is not None}, timeout=15)
            if r.status_code != 201:
                sys.exit(f"seed: create task {i} for {name} -> {r.status_code}")
            if i % 5 == 0:
                s.put(f"{BASE}/api/tasks/{r.json()['id']}", json={"done": True}, timeout=15)
        print(f"seed: {name} {TASKS} tasks")
    print(f"seed: done ({USERS} users x {TASKS} tasks)")


if __name__ == "__main__":
    main()
