"""Write the generator's block into every declared register, one door act per file.

Every read and every write is a call to `devkit-example`, so each act carries a ticket, the digest of
the AGENTS.md that rules the target, and two Ed25519 signatures. The guards run before the write: a
register that would lose a carried line, or a roster name, is refused by name and left alone.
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
KEY_A = str(OFFICE / "keys" / "release-a.key")
KEY_B = str(OFFICE / "keys" / "release-b.key")
BUILD = HERE / "build" / "rollout"
RECEIPT = HERE / "fixture-rollout.json"
TABLE = HERE / "fixture-rollout.tsv"


def office_digest():
    """The digest the door asks the ticket to carry, read as the door will read it."""
    return "blake3:" + audit.blake3.blake3((OFFICE / "AGENTS.md").read_bytes()).hexdigest()


def scope():
    """The declared projects, deepest root first so a nested register names itself."""
    data = json.loads(SCOPE.read_text(encoding="utf-8"))["projects"]
    rows = [(name, entry["root"].replace("\\", "/").rstrip("/").lower()) for name, entry in data.items()]
    return sorted(rows, key=lambda row: len(row[1]), reverse=True)


def project_for(path, declared):
    """The deepest declared project that holds this path, or None when nothing declares it."""
    measured = path.replace("\\", "/").lower()
    for name, root in declared:
        if measured.startswith(root + "/"):
            return name
    return None


def ticket_for(project, agents):
    return f"{TICKET} agents={agents}@{project}"


def parse(stdout):
    """The door's first JSON object. Its answers are pretty printed and it prints two on a write."""
    text = (stdout or "").strip()
    start = text.find("{")
    if start < 0:
        return {}
    try:
        answer, _ = json.JSONDecoder().raw_decode(text[start:])
        return answer
    except ValueError:
        return {"raw": text[:400]}


def door(*args):
    """One door call. The exit code and the parsed answer, never a guess about either.

    Bytes in, bytes out: a text-mode pipe translates `\n` to `\r\n` on Windows, so a register that
    already carries `\r\n` would gain a second `\r` on every line it was written with.
    """
    row = subprocess.run([str(DOOR), *args], capture_output=True, cwd=str(OFFICE))
    out = row.stdout.decode("utf-8", errors="replace")
    return row.returncode, parse(out), row.stderr.decode("utf-8", errors="replace").strip()


def read(path, ticket):
    code, answer, stderr = door("read", "--path", path, "--ticket", ticket)
    return code, answer, stderr


def write(path, ticket, content):
    row = subprocess.run([str(DOOR), "prove-write", "--path", path, "--ticket", ticket,
                          "--key-a", KEY_A, "--key-b", KEY_B],
                         input=content.encode("utf-8"), capture_output=True, cwd=str(OFFICE))
    return (row.returncode, parse(row.stdout.decode("utf-8", errors="replace")),
            row.stderr.decode("utf-8", errors="replace").strip())


def main():
    report = json.loads((ROOT / "docs" / "family-projects.json").read_text(encoding="utf-8"))
    header, header_digest = audit.fixture_header(report)
    generated = audit.block(report, audit.block_digest(report))
    office_agents = office_digest()
    declared = scope()
    only = set(sys.argv[1:])
    targets = list(report["projects"])
    if "office" in only:
        targets = [{"name": "systems_orchestration_manager", "root": OFFICE.as_posix()}]
    BUILD.mkdir(parents=True, exist_ok=True)
    rows = []
    lines = ["project\troot\tproject_name\tstate\tbefore\tafter\tnote"]
    for row in targets:
        if only and "office" not in only and row["name"] not in only:
            continue
        target = audit.expand(row["root"]) / "AGENTS.md"
        path = target.as_posix()
        name = project_for(path, declared)
        if not name:
            rows.append({"project": row["name"], "root": row["root"], "state": "refused",
                         "refusal": "project-not-declared", "path": path})
            lines.append(f"{row['name']}\t{row['root']}\t-\trefused\t-\t-\tproject-not-declared")
            continue
        agents = ("blake3:" + audit.blake3.blake3(target.read_bytes()).hexdigest()
                  if target.is_file() else "")
        ticket = ticket_for(name, agents)
        if "create" in only and not target.is_file():
            lead = f"# {row['name']} — family project authority\n\n"
            created = audit.recompute_register_digest(
                audit.insert_fixture(audit.replace_block(lead, generated), header))
            code, answer, stderr = write(path, ticket_for(name, office_agents), created)
            state = "created" if code == 0 and answer.get("held") else "refused"
            rows.append({"project": row["name"], "root": row["root"], "state": state,
                         "refusal": None if state == "created" else (answer.get("refusal") or stderr[:200]),
                         "after": answer.get("digest"), "path": path})
            lines.append(f"{row['name']}\t{row['root']}\t{name}\t{state}\t-\t{answer.get('digest')}\tcreated")
            continue
        code, answer, stderr = read(path, ticket)
        if code != 0 or not answer.get("held"):
            refusal = answer.get("refusal") or stderr[:200] or "read-refused"
            rows.append({"project": row["name"], "root": row["root"], "state": "refused",
                         "refusal": refusal, "path": path})
            lines.append(f"{row['name']}\t{row['root']}\t{name}\trefused\t-\t-\t{refusal}")
            continue
        before = answer.get("digest")
        raw = answer.get("content") or ""
        text = re.sub(r"\r+\n", "\n", raw)
        lost = audit.trimmed_lines(text, header)
        dropped = audit.trimmed_roster(text, header)
        if lost or dropped:
            refusal = "agents-authority-trimmed" if lost else "roster-line-trimmed"
            rows.append({"project": row["name"], "root": row["root"], "state": "refused",
                         "refusal": refusal, "lines": lost, "names": dropped, "before": before,
                         "path": path})
            lines.append(f"{row['name']}\t{row['root']}\t{name}\trefused\t{before}\t-\t{refusal}")
            continue
        updated = audit.recompute_register_digest(
            audit.insert_fixture(audit.replace_block(text, generated), header))
        if updated == raw:
            rows.append({"project": row["name"], "root": row["root"], "state": "current",
                         "before": before, "after": before, "path": path})
            lines.append(f"{row['name']}\t{row['root']}\t{name}\tcurrent\t{before}\t{before}\t-")
            continue
        stage = BUILD / f"{row['name']}.AGENTS.md"
        stage.write_text(updated, encoding="utf-8")
        ticket = ticket_for(name, before or agents)
        code, answer, stderr = write(path, ticket, updated)
        if code != 0 or not answer.get("held"):
            refusal = answer.get("refusal") or stderr[:200] or "write-refused"
            rows.append({"project": row["name"], "root": row["root"], "state": "refused",
                         "refusal": refusal, "before": before, "path": path, "stage": str(stage)})
            lines.append(f"{row['name']}\t{row['root']}\t{name}\trefused\t{before}\t-\t{refusal}")
            continue
        after = answer.get("digest")
        code_b, answer_b, _ = read(path, ticket)
        landed = answer_b.get("digest") if code_b == 0 else None
        rows.append({"project": row["name"], "root": row["root"], "state": "written",
                     "before": before, "after": after, "landed": landed,
                     "signers": (answer.get("receipt") or {}).get("signers"), "path": path})
        lines.append(f"{row['name']}\t{row['root']}\t{name}\twritten\t{before}\t{landed}\t-")
    TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    receipt = {
        "schema": "civilian-restore.fixture-rollout/1",
        "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
        "header_digest": header_digest,
        "block_digest": audit.block_digest(report),
        "office_agents": office_agents,
        "ticket": TICKET,
        "keys": [audit.blake3.blake3(Path(KEY_A).read_bytes()).hexdigest(),
                 audit.blake3.blake3(Path(KEY_B).read_bytes()).hexdigest()],
        "rows": len(rows),
        "written": [row["project"] for row in rows if row["state"] == "written"],
        "current": [row["project"] for row in rows if row["state"] == "current"],
        "refused": [row for row in rows if row["state"] == "refused"],
        "projects": rows,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(rows), "written": len(receipt["written"]),
                      "current": len(receipt["current"]), "refused": len(receipt["refused"]),
                      "header_digest": header_digest}, indent=2))
    for row in receipt["refused"]:
        print("REFUSED", row["project"], row["refusal"])
    return 0 if not receipt["refused"] else 1


if __name__ == "__main__":
    sys.exit(main())
