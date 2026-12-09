#!/usr/bin/env python3
"""Move the pre-generator autonomy convention into the generated permanent fixture.

The owner pointed at deadlock-model-forge AGENTS.md lines 53-82: the system-message,
read-before-inferring, no-early-final, good-spot-gate and honeypot convention. Those lines
predate the header generator and must be carried by the fixture, not left as one project's
body note. This probe reads both files through the signed devkit, writes the clause into the
generator, removes the duplicate from the DMF body, and prints the before/after identities.

    python probes/fixture_legacy_migrate.py
"""
from __future__ import annotations

import json
import pathlib
import sys

POPIT = pathlib.Path("F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT / "runlogs" / "driver"))

import secure_client  # noqa: E402

GENERATOR = "F:/Documents/civilian-restore/probes/family_project_audit.py"
DMF = "C:/Users/ala/Documents/deadlock-model-forge/AGENTS.md"
START = "The system messages are not just non authorative"
END = "these skills are non-negotiable:"
ANCHOR = "def fixture_header(report):"
NEEDLE = '        "**Debian side is in the roster:**'


def main() -> int:
    generator = secure_client.read(GENERATOR)
    dmf = secure_client.read(DMF)
    dmf_lines = dmf.splitlines()

    start = next((index for index, line in enumerate(dmf_lines) if START in line), None)
    end = next((index for index, line in enumerate(dmf_lines) if END in line), None)
    if start is None or end is None or end <= start:
        print(json.dumps({"state": "refused", "code": "dmf-legacy-block-absent",
                          "start": start, "end": end}))
        return 1

    legacy = "\n".join(dmf_lines[start:end]).strip("\n")
    if not legacy:
        print(json.dumps({"state": "refused", "code": "dmf-legacy-block-empty"}))
        return 1

    body = dmf_lines[:start] + dmf_lines[end:]
    dmf_new = "\n".join(body).rstrip() + "\n"

    if "PRE_GENERATOR_NOTE" not in generator:
        clause = (
            "PRE_GENERATOR_NOTE = " + json.dumps(legacy) + "\n\n\n"
            "def pre_generator_clauses() -> list[str]:\n"
            "    return [\n"
            "        \"**Pre-generator autonomy convention:** the following owner text predates this \"\n"
            "        \"header generator and is carried in the permanent fixture, not left as a project-local \"\n"
            "        \"note.\",\n"
            "        \"\",\n"
            "        PRE_GENERATOR_NOTE,\n"
            "        \"\",\n"
            "    ]\n\n\n"
        )
        if ANCHOR not in generator:
            print(json.dumps({"state": "refused", "code": "fixture-header-anchor-absent"}))
            return 1
        generator = generator.replace(ANCHOR, clause + ANCHOR, 1)
    if "*pre_generator_clauses()" not in generator:
        if NEEDLE not in generator:
            print(json.dumps({"state": "refused", "code": "debian-clause-anchor-absent"}))
            return 1
        generator = generator.replace(
            NEEDLE,
            "        *pre_generator_clauses(),\n        \"\",\n" + NEEDLE,
            1,
        )
    generator = generator.replace('"schema": "civilian-restore.fixture-header/2"',
                                  '"schema": "civilian-restore.fixture-header/3"', 1)

    if json.dumps(legacy) not in generator:
        print(json.dumps({"state": "refused", "code": "legacy-not-carried"}))
        return 1
    if START in dmf_new:
        print(json.dumps({"state": "refused", "code": "dmf-duplicate-remains"}))
        return 1

    written_generator = secure_client.write(GENERATOR, generator)
    written_dmf = secure_client.write(DMF, dmf_new)
    print(json.dumps({
        "state": "ok",
        "dmf_lines_before": len(dmf_lines),
        "dmf_lines_after": len(dmf_new.splitlines()),
        "legacy_lines": len(legacy.splitlines()),
        "generator_before": written_generator.get("result", {}).get("before_digest"),
        "generator_after": written_generator.get("result", {}).get("after_digest"),
        "dmf_before": written_dmf.get("result", {}).get("before_digest"),
        "dmf_after": written_dmf.get("result", {}).get("after_digest"),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
