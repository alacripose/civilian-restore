"""Read the Freebuff desktop store on the Debian host: schema and counts only.

This is the app's own record, used to plan the UI walk and to reconcile the inventory against the
app's count. It is not the evidence: every inventory row still carries the driver call ids that
observed it on screen.

    python3 - < runlogs/driver/app_store_probe.py
"""
import glob
import os
import sqlite3

ROOTS = [os.path.expanduser("~/.config/Freebuff"), "/home/alacrity/.config/Freebuff",
         "/home/alacrity/.local/share"]
files = []
for root in ROOTS:
    for pattern in ("**/*.db", "**/*.sqlite", "**/*.sqlite3"):
        files.extend(glob.glob(os.path.join(root, pattern), recursive=True))
files = sorted(set(files))
print("stores:", len(files))
for path in files:
    try:
        size = os.path.getsize(path)
    except OSError:
        continue
    print(f"\n== {path} ({size} bytes)")
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        tables = [row[0] for row in con.execute(
            "select name from sqlite_master where type='table' order by name")]
        print("tables:", ", ".join(tables)[:400])
        for table in tables:
            if any(word in table.lower() for word in ("thread", "project", "workspace", "chat")):
                cols = [row[1] for row in con.execute(f'pragma table_info("{table}")')]
                try:
                    count = con.execute(f'select count(*) from "{table}"').fetchone()[0]
                except sqlite3.Error:
                    count = -1
                print(f"   {table}: rows={count} cols={cols}")
        con.close()
    except sqlite3.Error as error:
        print("   error:", error)
