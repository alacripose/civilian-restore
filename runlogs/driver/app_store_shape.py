"""Print the app store's shape: projects mapping, message/thread counts, orchestrator routes.

Read-only. Used to plan the UI walk and to know the app's own count for reconciliation.

    python3 - < runlogs/driver/app_store_shape.py
"""
import glob
import json
import os
import sqlite3
import urllib.request

BASE = "/home/alacrity/.config/freebuff-desktop"
state = json.load(open(os.path.join(BASE, "state.json"), encoding="utf-8"))
projects = state.get("projects")
print("projects type:", type(projects).__name__, "len:", len(projects))
if isinstance(projects, dict):
    for key, value in list(projects.items())[:12]:
        print("  ", key, "->", json.dumps(value)[:220] if isinstance(value, (dict, list))
              else str(value)[:120])
elif isinstance(projects, list):
    for value in projects[:12]:
        print("  ", json.dumps(value)[:220])
print("recentProjects:", json.dumps(state.get("recentProjects"))[:400])
print("uiPrefs:", json.dumps(state.get("uiPrefs"))[:300])

for db in sorted(glob.glob(os.path.join(BASE, "projects", "*", "desktop-v2.db"))):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    name = db.split("/")[-2][:16]
    try:
        total = con.execute("select count(*) from messages").fetchone()[0]
        threads = con.execute(
            "select thread_id, count(*) from messages group by thread_id").fetchall()
        print(f"\n== {name} messages={total} threads={len(threads)}")
        for thread_id, count in threads[:12]:
            print("   ", thread_id, count)
        cols = [row[1] for row in con.execute("pragma table_info('messages')")]
        print("   message cols:", cols)
    except sqlite3.Error as error:
        print(f"== {name} error:", error)
    con.close()

for path in glob.glob(os.path.join(BASE, "*.json")) + glob.glob(os.path.join(BASE, "projects", "*", "*.json")):
    print("json:", path, os.path.getsize(path))

for port in (40959,):
    for route in ("/", "/api/state", "/api/projects", "/health"):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{route}", timeout=3) as answer:
                body = answer.read(400)
            print(f"orchestrator {route}: {answer.status} {body[:300]!r}")
        except Exception as error:  # noqa: BLE001
            print(f"orchestrator {route}: {type(error).__name__} {error}")
