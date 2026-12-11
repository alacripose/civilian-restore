"""Render the door ticket for the rebuild, with every declared root in its clause 17 table.

The door derives its window from that table, so a root that is missing here is a register the door
will refuse by name. The roots therefore come from `probes/roster.json`, not from a hand-typed list.
"""

import json
import sys
from pathlib import Path

import blake3

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TICKET = "FIXTURE-0007"
STAGE = HERE / "build" / f"{TICKET}.md"
OFFICE = "F:/Documents/systems_orchestration_manager"


def roots():
    """Every declared desktop root, plus the office, as the door measures them.

    The roster names its roots with `<drive-F>`, `<home>` and `<legacy-home>` placeholders, and the
    door reads only a backticked absolute path, so each one is expanded here. A placeholder that
    reached the ticket would be dropped by the door and the register behind it refused.
    """
    sys.path.insert(0, str(HERE))
    import family_project_audit as audit

    roster = json.loads((HERE / "roster.json").read_text(encoding="utf-8"))
    desktop = [row["root"] for row in roster["rows"] if row.get("host", "desktop") == "desktop"]
    expanded = [audit.expand(root).as_posix() for root in desktop]
    ordered = [OFFICE] + [root for root in expanded if root.rstrip("/") != OFFICE]
    return ordered


def office_digest():
    """The office register's digest now, which the door asks a ticket to carry before it signs."""
    data = (Path(OFFICE) / "AGENTS.md").read_bytes()
    return "blake3:" + blake3.blake3(data).hexdigest()


def root_rows(declared):
    """The roots in four clause 17 rows, so no single cell breaks the sentence budget."""
    rows = []
    for start in range(0, len(declared), 8):
        chunk = declared[start:start + 8]
        rows.append(f"| 5. Authorized roots | " + ", ".join(f"`{root}`" for root in chunk) + " |")
    return "\n".join(rows)


def render(declared, agents):
    basis = root_rows(declared)
    return f"""# {TICKET}: the permanent fixture, rebuilt from the generator and rolled out

Status: running. `agents={agents}@systems_orchestration_manager`.

The generator carries the owner lines that the header edit removed. They sit in a pinned fixture.
Each register takes a signed write through the door.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `{TICKET}`, `{OFFICE}` |
| 2. Owner instruction | the delegated instruction. Rebuild the permanent fixture header from the family generator, then roll it out to every register. Lose no owner line. |
| 3. Governing clause | contract clauses 3, 18, 20 and 45 |
| 4. Exact objective | every register carries the block the generator composes. Every owner line named in `evidence/2026-12-11-register-loss/restore-table.tsv` is present in that block. |
{basis}
| 6. Permitted tools | `prove-write`, `write`, `replace`, `read_file`, `read`, `list`, `hash`, `git` |
| 7. Source material | `F:/Documents/civilian-restore/probes/family_project_audit.py`, `F:/Documents/civilian-restore/probes/fixtures/owner-block-lines.json`, `evidence/2026-12-11-register-loss/restore-table.tsv` |

## Boundary

This window names each declared desktop root.

The family carrier moves the Debian registers. The door cannot reach that machine. This window does
not claim them.

## Done when

`probes/fixture-check.json` reads 0 stale and 0 missing, and every register's block equals the block
this generator composes.
"""


def main():
    declared = roots()
    agents = office_digest()
    STAGE.parent.mkdir(parents=True, exist_ok=True)
    STAGE.write_text(render(declared, agents), encoding="utf-8")
    print(json.dumps({"stage": str(STAGE), "roots": len(declared),
                      "agents": agents, "missing_debian": 3}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
