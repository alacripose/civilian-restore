"""Build the pinned fixture of the owner block lines the 2026-12-08 edit removed.

Source: the office register at `e6f8b5b^`, which is the block every family project carried
before that edit. Nothing here is retyped: each line is taken from that commit and written to
`probes/fixtures/owner-block-lines.json`, so the generator can carry it byte for byte.
"""

import json
import subprocess
import sys
from pathlib import Path

OFFICE = Path("F:/Documents/systems_orchestration_manager")
COMMIT = "e6f8b5b^"
TARGET = Path(__file__).resolve().parent / "fixtures" / "owner-block-lines.json"
WANTED = {
    "L4": 4, "L12": 12, "L13": 13, "L29": 29, "L30": 30,
    "L31": 31, "L33": 33, "L35": 35, "L37": 37, "L73": 73,
}


def source_lines():
    """The register's lines at the commit before the edit, newline normalised."""
    row = subprocess.run(["git", "-C", str(OFFICE), "show", f"{COMMIT}:AGENTS.md"],
                         capture_output=True, text=True, encoding="utf-8")
    if row.returncode != 0:
        raise SystemExit(f"source-unreadable: {row.stderr.strip()[-200:]}")
    return row.stdout.replace("\r\n", "\n").splitlines()


def build(lines):
    """One entry per wanted line, refusing by name when the commit no longer holds it."""
    owner = {}
    for key, number in WANTED.items():
        if number > len(lines):
            raise SystemExit(f"line-absent: {key} asks for line {number} of {len(lines)}")
        owner[key] = lines[number - 1]
    return owner


def main():
    owner = build(source_lines())
    payload = {
        "schema": "civilian-restore.owner-block-lines/1",
        "source": f"{COMMIT}:AGENTS.md",
        "office_root": str(OFFICE),
        "lines": owner,
    }
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    register = Path("F:/Documents/civilian-restore/AGENTS.md").read_text(encoding="utf-8")
    carried = [line for line in register.replace("\r\n", "\n").splitlines()
               if line.startswith(" Freebuff Chat mode renders")]
    print(json.dumps({
        "wrote": str(TARGET),
        "keys": len(owner),
        "bytes": {key: len(value.encode()) for key, value in owner.items()},
        "work_surface_line_6_inside_owner_line_4": bool(carried) and carried[0] in owner["L4"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
