import json
import pathlib
import sys

sys.path.insert(0, "/opt/cua-driver/tools")
import cua_ticket

receipts = pathlib.Path("/var/lib/agent/work/receipts.jsonl")
rows = []
if receipts.is_file():
    rows = [json.loads(line) for line in receipts.read_text(encoding="utf-8").splitlines() if line.strip()]

bad = []
for row in rows:
    recomputed = "sha256:" + cua_ticket.artifact_digest(row["artifact"].encode("utf-8"))
    row["recomputed"] = recomputed
    row["matches"] = recomputed == row["digest"]
    if not row["matches"]:
        bad.append(row["ticket"])

print(json.dumps({
    "rows": len(rows),
    "states": {row["ticket"]: row["state"] for row in rows},
    "digests": {row["ticket"]: row["digest"] for row in rows},
    "mismatches": bad,
    "duplicates": sorted({t for t in [r["ticket"] for r in rows] if [r["ticket"] for r in rows].count(t) > 1}),
}, indent=1))
