import collections
import json
import pathlib

src = pathlib.Path("artifacts/session/scope.json")
data = json.loads(src.read_text(encoding="utf-8"))["scope"]
groups = data["groups"]

rows = []
for group in groups:
    for item in group["items"]:
        rows.append(item)

counts = collections.Counter(row["status"] for row in rows)
out = [
    "# Civilian scope sweep, 2026-11-29",
    "",
    "Source: the live desk register `GET /api/toast/civilians/scope` (`popit.civilian-scope/1`).",
    f"Counts as served: {json.dumps(data['counts'], sort_keys=True)}.",
    f"Rows read: {len(rows)}.",
    "",
    "| group | id | status | blocker |",
    "|---|---|---|---|",
]
for row in rows:
    blocker = (row.get("blocker") or "").replace("|", "/")[:180]
    out.append(f"| {row.get('group')} | `{row['id']}` | {row['status']} | {blocker} |")

target = pathlib.Path("probes/2026-11-29-civilian-scope-sweep.md")
target.write_text("\n".join(out) + "\n", encoding="utf-8")

print("written", target, len(rows), "rows", dict(counts))
for status in ("blocked", "partial", "designed", "owed"):
    ids = [r["id"] for r in rows if r["status"] == status]
    print(status, len(ids), ids)
