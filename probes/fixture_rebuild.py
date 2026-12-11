"""Rebuild the register's fixture block from the generator and check it against the restore table.

Two measurements, one run:
1. the header the generator composes now, with its digest, written to a staging path so the
   register itself is only ever written through the door;
2. every row of `evidence/2026-12-11-register-loss/restore-table.tsv` resolved against that block
   line by line, with each mismatch named by project and line.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import family_project_audit as audit

ROOT = HERE.parent
OFFICE = Path("F:/Documents/systems_orchestration_manager")
RESTORE = OFFICE / "evidence" / "2026-12-11-register-loss" / "restore-table.tsv"
VARIANT_LINES = HERE / "fixtures" / "register-variant-lines.json"
STAGE = HERE / "build" / "AGENTS.md.next"
RECEIPT = HERE / "fixture-restore-check.json"
REGISTER = ROOT / "AGENTS.md"


def digest(text):
    return "blake3:" + audit.blake3.blake3(text.encode("utf-8")).hexdigest()


def restore_rows():
    """The table's rows, read as fields rather than by column position."""
    lines = RESTORE.read_text(encoding="utf-8").replace("\r\n", "\n").splitlines()
    head = lines[0].split("\t")
    return [dict(zip(head, line.split("\t"))) for line in lines[1:] if line.strip()]


def variants(text):
    """A line as it is, as a register with CRLF endings carries it, and without trailing spaces."""
    return [("plain", text), ("crlf", text + "\r"), ("trailing-space", text.rstrip())]


def pinned_lines():
    """The register's own text per row, keyed by the digest the table states for it."""
    if not VARIANT_LINES.is_file():
        return {}
    data = json.loads(VARIANT_LINES.read_text(encoding="utf-8"))
    return {row["text_digest"]: row for row in data.get("rows", [])}


def classify(row, pinned):
    """A table row the block does not carry, read against the owner's line it restores.

    `punctuation-variant` is a line whose words are the owner's and whose marks between them moved,
    and `home-mark-variant` is a line that names the same home with the family's mark. Both are the
    same rule as the owner's, so they are named apart from a line that is really gone.
    """
    row_text = pinned.get(row["text_digest"])
    owner_line = audit.OWNER_LINES.get((row.get("note_ref") or "").replace("owner-", ""))
    if row_text is None or owner_line is None:
        return {"state": "absent", "at_line": None, "difference": []}
    pairs = audit.punctuation_differences(owner_line, row_text["text"])
    if pairs:
        return {"state": "punctuation-variant", "at_line": None,
                "difference": [list(pair) for pair in pairs]}
    if audit.home_mark_only(owner_line, row_text["text"]):
        return {"state": "home-mark-variant", "at_line": None,
                "difference": [[audit.HOME_SEGMENT.pattern, "<home>/"]]}
    return {"state": "absent", "at_line": None, "difference": []}


def resolve(rows, block):
    """One result per table row: the block line whose digest is the row's text digest, or a reason.

    The row carries a digest and no text, so the block is indexed by digest for each line variant.
    A match names the variant, so a byte difference between a register's ending and this block is
    stated rather than passed over.
    """
    index = {}
    for number, line in enumerate(block, start=1):
        for name, candidate in variants(line):
            index.setdefault(digest(candidate), (number, name))
    digest_line = next((number for number, line in enumerate(block, start=1)
                        if line.startswith("**Header digest:**")), None)
    pinned = pinned_lines()
    results = []
    for row in rows:
        found = index.get(row["text_digest"])
        if found:
            results.append({**row, "state": "matched", "at_line": found[0], "variant": found[1]})
        elif row["note_ref"].startswith("altered-block-line"):
            results.append({**row, "state": "register-variant", "at_line": None})
        elif row["note_ref"] == "owner-L79":
            results.append({**row, "state": "digest-line-replaced", "at_line": digest_line})
        else:
            results.append({**row, **classify(row, pinned)})
    return results


def main():
    report = json.loads((ROOT / "docs" / "family-projects.json").read_text(encoding="utf-8"))
    header, header_digest = audit.fixture_header(report)
    generated = audit.block(report, audit.block_digest(report))
    before = REGISTER.read_text(encoding="utf-8")
    lost = audit.trimmed_lines(before, header)
    dropped = audit.trimmed_roster(before, header)
    superseded = audit.superseded_lines(before, header)
    if lost or dropped:
        receipt = {"schema": "civilian-restore.fixture-restore-check/1",
                   "held": False, "refusal": "agents-authority-trimmed" if lost else "roster-line-trimmed",
                   "lost_lines": lost, "dropped_names": dropped, "superseded": superseded,
                   "header_digest": header_digest, "register": str(REGISTER)}
        RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps(receipt, indent=2))
        return 1
    after = audit.insert_fixture(audit.replace_block(before, generated), header)
    STAGE.parent.mkdir(parents=True, exist_ok=True)
    STAGE.write_text(after, encoding="utf-8")
    block = header.splitlines()
    owner_probe = {key: digest(value) for key, value in audit.OWNER_LINES.items()}
    rows = restore_rows()
    results = resolve(rows, block)
    counts = {}
    for result in results:
        counts[result["state"]] = counts.get(result["state"], 0) + 1
    mismatches = [{"project": result["project"], "old_line": result["old_line"],
                   "restore_at": result["restore_at"], "note_ref": result["note_ref"],
                   "state": result["state"], "bytes": result["bytes"],
                   "difference": result.get("difference", [])}
                  for result in results if result["state"] != "matched"]
    variants_used = {}
    for result in results:
        if result["state"] == "matched":
            variants_used[result["variant"]] = variants_used.get(result["variant"], 0) + 1
    receipt = {
        "schema": "civilian-restore.fixture-restore-check/1",
        "at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
        "header_digest": header_digest,
        "block_lines": len(block),
        "register_before_bytes": len(before.encode("utf-8")),
        "register_after_bytes": len(after.encode("utf-8")),
        "staged": str(STAGE),
        "owner_lines": owner_probe,
        "held": True,
        "superseded": superseded,
        "rows": len(results),
        "projects": len({result["project"] for result in results}),
        "table_digest": "blake3:" + audit.blake3.blake3(RESTORE.read_bytes()).hexdigest(),
        "counts": counts,
        "variants": variants_used,
        "mismatches": mismatches,
        "roster": report.get("roster"),
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in
                      ("header_digest", "block_lines", "register_before_bytes",
                       "register_after_bytes", "rows", "projects", "counts", "variants")}, indent=2))
    print("mismatch projects:", sorted({item["project"] for item in mismatches}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
