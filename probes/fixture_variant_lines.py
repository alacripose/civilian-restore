"""Pin the register's own text for each restore-table row the evidence recovered.

The restore table carries a digest per row and no text, so a row that does not match the block can
only be classified if the register's own line is written down somewhere. The loss evidence holds
those lines; this probe reads them back, checks each one against the digest the table states, and
writes the ones that pass to `probes/fixtures/register-variant-lines.json`. A recovered line whose
digest does not match the table is dropped, so the fixture can only hold text the table already
names.

The fixture is evidence, not an edit: it is what lets the restore check say "this line differs from
the owner's by a comma" instead of "this line is absent".
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import family_project_audit as audit

ROOT = HERE.parent
OFFICE = Path("F:/Documents/systems_orchestration_manager")
LOSS = OFFICE / "evidence" / "2026-12-11-register-loss"
TABLE = LOSS / "restore-table.tsv"
OUT = HERE / "fixtures" / "register-variant-lines.json"


def digest(text):
    return "blake3:" + audit.blake3.blake3(text.encode("utf-8")).hexdigest()


def rows(path):
    lines = path.read_text(encoding="utf-8").replace("\r\n", "\n").splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, line.split("\t"))) for line in lines[1:] if line.strip()]


def recovered(project):
    """The register's own text per old line, from that project's loss evidence."""
    path = LOSS / f"{project}.missing.tsv"
    if not path.is_file():
        return {}
    text = {}
    for line in path.read_text(encoding="utf-8").replace("\r\n", "\n").splitlines()[1:]:
        if not line.strip():
            continue
        fields = line.split("\t", 2)
        if len(fields) == 3:
            text.setdefault(fields[0], fields[2])
    return text


def main():
    table = rows(TABLE)
    kept, dropped = [], []
    cache = {}
    for row in table:
        project = row["project"]
        if project not in cache:
            cache[project] = recovered(project)
        line = cache[project].get(row["old_line"])
        if line is None:
            continue
        if digest(line) != row["text_digest"]:
            dropped.append({"project": project, "old_line": row["old_line"],
                            "stated": row["text_digest"], "recovered": digest(line)})
            continue
        kept.append({"project": project, "old_line": row["old_line"], "note_ref": row["note_ref"],
                     "text_digest": row["text_digest"], "text": line})
    receipt = {
        "schema": "civilian-restore.register-variant-lines/1",
        "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
        "source": str(TABLE),
        "table_digest": "blake3:" + audit.blake3.blake3(TABLE.read_bytes()).hexdigest(),
        "lines": len(kept),
        "projects": sorted({item["project"] for item in kept}),
        "dropped": dropped,
        "rows": kept,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("lines", "projects", "dropped")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
