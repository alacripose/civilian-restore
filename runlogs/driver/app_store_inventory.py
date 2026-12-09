"""Read the app's own inventory: projects from state.json, threads and archive state per project DB.

Read-only, and used for two things only: planning the UI walk, and the reconciliation count the
inventory artifact is checked against. The evidence for each row stays the driver call ids.

    python3 - < runlogs/driver/app_store_inventory.py
"""
import glob
import json
import os
import sqlite3

BASE = "/home/alacrity/.config/freebuff-desktop"
with open(os.path.join(BASE, "state.json"), encoding="utf-8") as handle:
    state = json.load(handle)
print("state keys:", sorted(state)[:12])

projects = state.get("projects") or state.get("workspaces") or []
print("projects in state:", len(projects))
out = []
for entry in projects:
    if not isinstance(entry, dict):
        continue
    out.append({key: entry.get(key) for key in
                ("id", "name", "path", "root", "folder", "lastOpenedAt", "createdAt")})
print(json.dumps(out, indent=1)[:3000])

for db in sorted(glob.glob(os.path.join(BASE, "projects", "*", "desktop-v2.db"))):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    tables = [row[0] for row in con.execute(
        "select name from sqlite_master where type='table' order by name")]
    thread_table = next((t for t in tables if "thread" in t.lower()), "")
    print(f"\n== {db.split('/')[-2][:16]} tables={tables[:10]}")
    if not thread_table:
        con.close()
        continue
    cols = [row[1] for row in con.execute(f'pragma table_info("{thread_table}")')]
    print("   cols:", cols)
    sql = f'select * from "{thread_table}"'
    rows = con.execute(sql).fetchall()
    print("   threads:", len(rows))
    for row in rows:
        record = dict(zip(cols, row))
        print("   -", json.dumps({k: record.get(k) for k in
                                  ("id", "title", "project_id", "sidebar_archived_at",
                                   "archived_at", "created_at", "updated_at") if k in record})[:300])
    con.close()
