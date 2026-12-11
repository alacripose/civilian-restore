"""Read every declared register and report it current, stale or missing.

Rule 1: the block carries the generator's own header digest.
Rule 2: the block equals the registered block, which is the office register's block.

Every desktop read is a door act with a ticket and a digest, not a local read. The three Debian
registers are read over the family carrier, and one that cannot be read is refused by name.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import family_project_audit as audit

ROOT = HERE.parent
OFFICE = Path("F:/Documents/systems_orchestration_manager")
DOOR = OFFICE / "orchestration-devkit" / "target" / "release" / "devkit-example.exe"
SCOPE = OFFICE / "orchestration-devkit" / "scope" / "projects.json"
TICKET = "FIXTURE-0007"
RECEIPT = HERE / "fixture-check.json"


def parse(stdout):
    text = (stdout or "").strip()
    start = text.find("{")
    if start < 0:
        return {}
    try:
        answer, _ = json.JSONDecoder().raw_decode(text[start:])
        return answer
    except ValueError:
        return {"raw": text[:400]}


def project_of(path, declared):
    measured = path.replace("\\", "/").lower()
    for name, root in declared:
        if measured.startswith(root + "/"):
            return name
    return None


def door_read(path, ticket):
    row = subprocess.run([str(DOOR), "read", "--path", path, "--ticket", ticket],
                         capture_output=True, cwd=str(OFFICE))
    return row.returncode, parse(row.stdout.decode("utf-8", "replace"))


def block_of(text):
    """The block's text, with a CRLF working copy read as the LF block it carries.

    Two registers sit in repositories with `core.autocrlf=true`, so Git writes their working copy
    with CRLF and the block would read stale against the office's LF block after any checkout. A
    CRLF pair is one line ending, so it is read as one; a doubled CR is not, and still differs.
    """
    text = text.replace("\r\n", "\n")
    if audit.FIXTURE_MARK_BEGIN not in text or audit.FIXTURE_MARK_END not in text:
        return ""
    start = text.index(audit.FIXTURE_MARK_BEGIN)
    end = text.index(audit.FIXTURE_MARK_END, start) + len(audit.FIXTURE_MARK_END)
    return text[start:end]


def verdict(text, registered, header_digest):
    block = block_of(text)
    if not block:
        return "missing", None
    stated = re.search(r"\*\*Header digest:\*\* `(blake3:[0-9a-f]+)`", block)
    stated = stated.group(1) if stated else None
    digest_ok = stated == header_digest
    block_ok = block == registered
    if digest_ok and block_ok:
        return "current", stated
    return ("stale" if digest_ok else "stale-digest"), stated


def main():
    report = json.loads((ROOT / "docs" / "family-projects.json").read_text(encoding="utf-8"))
    header, header_digest = audit.fixture_header(report)
    registered = block_of((OFFICE / "AGENTS.md").read_text(encoding="utf-8"))
    scope = json.loads(SCOPE.read_text(encoding="utf-8"))["projects"]
    declared = sorted(((name, entry["root"].replace("\\", "/").rstrip("/").lower())
                       for name, entry in scope.items()), key=lambda row: len(row[1]), reverse=True)
    rows = []
    for row in report["projects"]:
        target = audit.expand(row["root"]) / "AGENTS.md"
        path = target.as_posix()
        name = project_of(path, declared)
        agents = ("blake3:" + audit.blake3.blake3(target.read_bytes()).hexdigest()
                  if target.is_file() else "")
        code, answer = door_read(path, f"{TICKET} agents={agents}@{name or 'systems_orchestration_manager'}")
        if code != 0 or not answer.get("held"):
            rows.append({"project": row["name"], "root": row["root"], "state": "missing",
                         "refusal": answer.get("refusal") or "read-failed", "path": path})
            continue
        state, stated = verdict(answer.get("content") or "", registered, header_digest)
        rows.append({"project": row["name"], "root": row["root"], "state": state,
                     "stated": stated, "digest": answer.get("digest"), "path": path})
    carrier = audit.carrier_module()
    debian = []
    if carrier is None:
        debian = [{"project": row["name"], "state": "refused", "refusal": "carrier-absent"}
                  for row in audit.DEBIAN_PROJECTS]
    else:
        for row, path in zip(audit.DEBIAN_PROJECTS, audit.debian_paths().values()):
            got = carrier.ssh(f"cat {audit.shlex.quote(path)}", timeout=180)
            if got["exit"] != 0:
                debian.append({"project": row["name"], "state": "refused",
                               "refusal": "carrier-failed", "stderr": got["stderr"][-200:],
                               "path": path})
                continue
            state, stated = verdict(got["stdout"], registered, header_digest)
            debian.append({"project": row["name"], "state": state, "stated": stated,
                           "route": "family-carrier", "path": path})
    counts = {}
    for item in rows + debian:
        counts[item["state"]] = counts.get(item["state"], 0) + 1
    stale = [item["project"] for item in rows + debian if item["state"].startswith("stale")]
    missing = [item["project"] for item in rows + debian if item["state"] == "missing"]
    refused = [item["project"] for item in debian if item["state"] == "refused"]
    receipt = {
        "schema": "civilian-restore.fixture-check/1",
        "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
        "header_digest": header_digest,
        "registered_block_bytes": len(registered.encode("utf-8")),
        "registered_block_digest": "blake3:" + audit.blake3.blake3(registered.encode("utf-8")).hexdigest(),
        "rows": len(rows) + len(debian),
        "counts": counts,
        "stale": stale,
        "missing": missing,
        "refused": refused,
        "desktop": rows,
        "debian": debian,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in
                      ("rows", "counts", "stale", "missing", "refused",
                       "header_digest", "registered_block_bytes")}, indent=2))
    return 0 if not stale and not missing else 1


if __name__ == "__main__":
    sys.exit(main())
