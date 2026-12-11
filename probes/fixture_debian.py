"""Write the three Debian registers over the family carrier.

The door cannot reach that machine, so the carrier is the transport: one plain command per read, one
base64 write per register, and a read back after each write. A register that cannot be read is
refused by name; it is never reported as a skip.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import family_project_audit as audit

ROOT = HERE.parent
RECEIPT = HERE / "fixture-debian.json"


def main():
    carrier = audit.carrier_module()
    if carrier is None:
        print(json.dumps({"state": "refused", "refusal": "carrier-absent"}, indent=2))
        return 1
    report = json.loads((ROOT / "docs" / "family-projects.json").read_text(encoding="utf-8"))
    header, header_digest = audit.fixture_header(report)
    generated = audit.block(report, audit.block_digest(report))
    rows = []
    for project, path in audit.debian_paths().items():
        got = carrier.ssh(f"cat {audit.shlex.quote(path)}", timeout=180)
        if got["exit"] != 0:
            rows.append({"project": project, "state": "refused", "refusal": "carrier-read",
                         "path": path, "stderr": got["stderr"][-200:]})
            continue
        text = got["stdout"]
        before = "blake3:" + audit.blake3.blake3(text.encode("utf-8")).hexdigest()
        lost = audit.trimmed_lines(text, header)
        dropped = audit.trimmed_roster(text, header)
        if lost or dropped:
            rows.append({"project": project, "state": "refused",
                         "refusal": "agents-authority-trimmed" if lost else "roster-line-trimmed",
                         "lines": lost, "names": dropped, "path": path, "before": before})
            continue
        updated = audit.recompute_register_digest(
            audit.insert_fixture(audit.replace_block(text, generated), header))
        if updated == text:
            rows.append({"project": project, "state": "current", "path": path, "before": before})
            continue
        written = audit.debian_write(carrier, path, updated)
        if written.get("state") != "written":
            rows.append({"project": project, "state": "refused", "refusal": "carrier-write",
                         "path": path, "detail": written, "before": before})
            continue
        back = carrier.ssh(f"cat {audit.shlex.quote(path)}", timeout=180)
        landed = ("blake3:" + audit.blake3.blake3(back["stdout"].encode("utf-8")).hexdigest()
                  if back["exit"] == 0 else None)
        rows.append({"project": project, "state": "written", "path": path, "before": before,
                     "after": landed, "owner": written.get("owner"), "route": "family-carrier"})
    counts = {}
    for row in rows:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    receipt = {"schema": "civilian-restore.fixture-debian/1",
               "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
               "header_digest": header_digest, "counts": counts, "rows": rows}
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"header_digest": header_digest, "counts": counts,
                      "rows": [{key: row.get(key) for key in ("project", "state", "before", "after")}
                               for row in rows]}, indent=2))
    return 0 if counts.get("written", 0) + counts.get("current", 0) == len(audit.DEBIAN_PROJECTS) else 1


if __name__ == "__main__":
    sys.exit(main())
