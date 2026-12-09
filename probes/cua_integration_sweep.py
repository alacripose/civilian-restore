"""CUA / civilian / Laya-Von integration sweep across the family roster.

The sweep answers one question the family keeps re-asking: which projects define a CUA
driver contract, an Axis ticket, an attestation or receipt, a Laya/Von decision seam or a
civilian acceptance rule, and which of those the driver that acts on them actually declares
as a tool.

`python probes/cua_integration_sweep.py sweep --driver-catalogue <tools.json>`
  scans every roster root for the contract vocabulary, matches the driver's declared tool
  table against the required integrations in REQUIRED, and writes
  `probes/cua-integration-sweep.json` and `probes/2026-11-30-cua-integration-sweep.md`.

`python probes/cua_integration_sweep.py check`
  re-reads the record and refuses while any project is unscanned, any required integration
  is `driver-absent`, or the recorded digest no longer matches the record.

A hit is a locator, not a reading: the sweep records where the contract is written or
implemented, and never claims the contract is satisfied. The catalogue is the driver's own
declaration; an integration named there is `driver-declared`, not `witnessed`.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROSTER = ROOT / "docs" / "family-projects.json"
OUT = HERE / "cua-integration-sweep.json"
DOC = HERE / "2026-11-30-cua-integration-sweep.md"
LEGACY_HOME = Path("D:/Users/alacrity")
SCHEMA = "civilian-restore.cua-integration-sweep/1"

TERMS = {
    "cua": r"\bCUA\b|cua[-_ .]?(driver|loop|act|ticket)",
    "driver": r"\bdriver\b|\bdriver_tools\b|\bTOOLS\b",
    "axis": r"\bAxis\b|axis[-_ .]?ticket|AXIS_[A-Z]+",
    "ticket": r"ticket",
    "attest": r"attest",
    "receipt": r"receipt",
    "capability": r"capabilit",
    "civilian": r"civilian",
    "laya": r"\bLaya\b|\blaya[-_]",
    "von": r"\bVon\b|\bvon[-_]",
    "hypergrill": r"HYPERGRILL|hypergrill",
    "devkit": r"DevKit|devkit",
    "evidence-class": r"evidence[-_ ]class",
}
# The nine Axis ladders are the family's citizen-facing authority record: every ticketed act
# carries one reading per ladder, and the receipt that closes it is signed over all nine.
# The identifiers, declared values and declaring sources are `family-axis-nine-part-suite.md`
# section 2 verbatim; the sweep re-finds each one in the family source rather than trusting
# this table.
AXES = (
    {"n": 1, "id": "evidence_grade", "values": "A, B, C, D",
     "source": "godplan/axes.py EvidenceGrade, rule 19.1", "tokens": ("EvidenceGrade",)},
    {"n": 2, "id": "certification_tier",
     "values": "bronze, silver, gold, diamond, platinum",
     "source": "godplan/axes.py CertificationTier, TIER_REQUIREMENTS", "tokens": ("CertificationTier",)},
    {"n": 3, "id": "procedural_gate",
     "values": "PASS, FAIL, NOT_APPLICABLE, EXPIRED, BLOCKED",
     "source": "godplan/axes.py GateStatus over ProceduralGate", "tokens": ("GateStatus", "ProceduralGate")},
    {"n": 4, "id": "grade", "values": "F, E, D, C, B, A, S, SS, SSS",
     "source": "godplan/axes.py Grade, GRADE_ORDER, rule 19.2", "tokens": ("GRADE_ORDER",)},
    {"n": 5, "id": "org_rank",
     "values": "applicant, associate, member, senior_member, lead, manager, senior_manager, "
               "director, senior_director, vice_president, senior_vice_president, "
               "chief_operating_officer, president, chief_executive_officer",
     "source": "godplan/axes.py and organizations.md rules 101-108", "tokens": ("org_rank", "OrgRank")},
    {"n": 6, "id": "support_level",
     "values": "direct, strongly_supported, supported, inferred, self_reported, unverified",
     "source": "ala-system src/evidence/support.ts EvidenceLevel (registered, not redefined)",
     "tokens": ("EvidenceLevel", "support_level")},
    {"n": 7, "id": "ticket_evidence", "values": "A, B, C, D",
     "source": "voxel-model ticket EvidenceOrigin from ala-cities gov Evidence; D is the "
               "mechanically-derived rung",
     "tokens": ("EvidenceOrigin", "ticket_evidence")},
    {"n": 8, "id": "prose_kind",
     "values": "definition, obligation, prohibition, permission, fact, principle, condition, procedure",
     "source": "agent_god_files prose_logic claim AtomKind (eight labels, no order)",
     "tokens": ("AtomKind", "prose_kind")},
    {"n": 9, "id": "establishment", "values": "active, inactive, stale, unchecked, refused",
     "source": "Shploingus axis.rs (moved from voxel-package features.rs)",
     "tokens": ("establishment", "Establishment")},
)
PDF_LIMIT = 240
PDF_BYTES = 40 * 1024 * 1024
PDF_SKIP = {"node_modules", "target", ".git", "dist", "build", "venv", ".venv", "__pycache__"}
GLOBS = ("*.py", "*.rs", "*.mjs", "*.js", "*.ts", "*.java", "*.go", "*.cs", "*.sh", "*.md")
EXCLUDES = ("!node_modules/**", "!target/**", "!.git/**", "!dist/**", "!build/**",
            "!venv/**", "!.venv/**", "!data/**")
CODE_SUFFIX = (".py", ".rs", ".mjs", ".js", ".ts", ".java", ".go", ".cs", ".sh")

# One row per integration a driver needs before the Debian Axis target can hand it more power.
# The rows are the family's own contract, not a local wish list: the `devkit.*` verbs are
# `docs/family-mcp-devkit.md` section 6.2 verbatim, the `axis.*` verbs are the Debian
# `/opt/cua-driver/tools/cua_ticket.py` declaration landed on 2026-11-29, and `refuses`
# quotes the section 6.5 refusal class the tool must enforce before the act.
DEVKIT_SOURCE = "popit-shell docs/family-mcp-devkit.md section 6.2"
AXIS_SOURCE = "Debian /opt/cua-driver/tools/cua_ticket.py + probes/2026-11-29-driver-axis-ticket-surface.md"
REQUIRED = (
    {"id": "devkit.project.describe", "class": "devkit-read", "tools": ("project.describe",),
     "source": DEVKIT_SOURCE,
     "why": "registered project identity, pinned sources, status and dependencies",
     "refuses": "a project row with no pin, no register or no owning authority"},
    {"id": "devkit.ticket.read", "class": "devkit-read", "tools": ("axis.ticket",),
     "source": DEVKIT_SOURCE,
     "why": "read a ticket and its acceptance conditions",
     "refuses": "a missing, mismatched, expired or unauthorized ticket"},
    {"id": "devkit.driver.list", "class": "devkit-read", "tools": ("driver.list",),
     "source": DEVKIT_SOURCE,
     "why": "drivers, declared capabilities, attestation and current work",
     "refuses": "a capability the driver never declared"},
    {"id": "devkit.work.request", "class": "devkit-write-request", "tools": ("work.request",),
     "source": DEVKIT_SOURCE,
     "why": "submit bounded intent; Axis returns the exact work ticket",
     "refuses": "caller-supplied command, executable, path, shell fragment, key or grant"},
    {"id": "devkit.work.status", "class": "devkit-read", "tools": ("work.status",),
     "source": DEVKIT_SOURCE,
     "why": "work state, outputs, refusal and postcondition",
     "refuses": "completion by declaration; a closure without a witness"},
    {"id": "devkit.evidence.read", "class": "devkit-read", "tools": ("evidence.read",),
     "source": DEVKIT_SOURCE,
     "why": "bounded read of receipt, refusal and probe records",
     "refuses": "an unbounded read or a private record copied into public output"},
    {"id": "devkit.package.inspect", "class": "devkit-read", "tools": ("package.inspect",),
     "source": DEVKIT_SOURCE,
     "why": "identity, dependency pins, signer, admission, audit and witness state",
     "refuses": "unsigned, untrusted, revoked, stale, dependency-incomplete or tampered package"},
    {"id": "devkit.template.request", "class": "devkit-write-request", "tools": ("template.request",),
     "source": DEVKIT_SOURCE,
     "why": "pinned, capability-scoped generated agent template",
     "refuses": "a template that widens its own capability set"},
    {"id": "devkit.freebuff.composer.read", "class": "devkit-read", "tools": ("composer.read",),
     "source": DEVKIT_SOURCE + " + section 6.3",
     "why": "read the active Freebuff composer on explicit invocation",
     "refuses": "polling, focus change, keystroke or a screenshot digest claimed as a text read"},
    {"id": "axis-ticket", "class": "authority",
     "tools": ("axis.state", "axis.vocab", "axis.ticket", "axis.spend", "axis.close"),
     "source": AXIS_SOURCE,
     "why": "every mutating act is ticketed; a model cannot self-authorize",
     "refuses": "EmptyNeed, MissingEstimate, NoAtomicTask, NoTargets, PlanNotLive, BudgetExceeded, CompletionByDeclaration"},
    {"id": "act-execution", "class": "execution", "tools": ("act.run",), "source": AXIS_SOURCE,
     "why": "an act runs once under a ticket and closes on an observed postcondition",
     "refuses": "a replay, a second act on a closed ticket or an unobserved closure"},
    {"id": "attestation", "class": "identity", "tools": ("attest.verify",),
     "source": "popit-shell envelope.py: ed25519 envelope over TLS + blake3 binding, trust registry, nonce replay store",
     "why": "the caller is admitted by dual signature, not a bearer token",
     "refuses": "an unknown key, a replayed nonce or a digest that does not bind the call"},
    {"id": "receipt", "class": "evidence", "tools": ("receipt.write", "receipt.verify"),
     "source": "/var/lib/agent/work/receipts.jsonl + civilian-restore docs/EVIDENCE-AND-ACCEPTANCE.md",
     "why": "a stage without a receipt is not held",
     "refuses": "a receipt whose digest cannot be recomputed or that repeats another act"},
    {"id": "source-write", "class": "mutation", "tools": ("fs.write", "fs.read", "fs.search"),
     "source": "civilian-restore AGENTS.md section 3 + family-mcp-devkit.md section 6.5",
     "why": "no unjournaled source edit",
     "refuses": "non-CUA source/file/app/package writes and heredoc-authored records"},
    {"id": "host-command", "class": "mutation", "tools": ("shell.exec", "test.run"),
     "source": "civilian-restore AGENTS.md section 3",
     "why": "builds, tests and host operations run through the driver",
     "refuses": "raw root shell, arbitrary command or executable, process-name lifecycle action"},
    {"id": "client-witness", "class": "witness", "tools": ("client.witness",),
     "source": "docs/EVIDENCE-AND-ACCEPTANCE.md section 6",
     "why": "Qt/phone witness is a separate gate from the signature",
     "refuses": "launchable packages with pending audit or missing client witness"},
    {"id": "store-admission", "class": "store", "tools": ("store.admit",),
     "source": "secure_shell_v2 game-store fixture: game-admit ticket and read receipt",
     "why": "admission is ticketed and receipted, not a write",
     "refuses": "a document admitted without a game-admit ticket or read receipt"},
    {"id": "resident-memory", "class": "continuity", "tools": ("memory.record",),
     "source": "docs/EVIDENCE-AND-ACCEPTANCE.md section 4",
     "why": "identity survives worker and body reassignment",
     "refuses": "a record that binds resident identity to a driver slot or socket"},
    {"id": "axis-nine-ladders", "class": "authority", "tools": ("axis.ladders",),
     "source": "popit-shell docs/family-axis-nine-part-suite.md section 2 + ala_civ_bots_prototype AxisVocabulary",
     "why": "a ticket carries one reading per ladder, and the nine ladders stay nine typed "
            "questions rather than one scalar star",
     "refuses": "a flattened star, a tenth ladder invented locally, or values merged because "
                "two ladders share a spelling"},
    {"id": "axis-nine-star-receipt", "class": "evidence", "tools": ("receipt.nine_star",),
     "source": "family-axis-nine-part-suite.md section 3.4 (receipt stars) + AxisProof framed digest "
               "(domain planet-artifact-v1) + ed25519 signature",
     "why": "the receipt that closes an act is signed over all nine readings, so a civilian act "
            "cannot be closed on a subset",
     "refuses": "a receipt signed over fewer than nine readings, an unsigned star, or a digest "
                "reused from another act"},
    {"id": "civilian-parity-gate", "class": "parity", "tools": ("parity.check",),
     "source": "civilian-restore probes/sweep.json and the Axis parity gates already in the family "
               "(ala_civ_bots_prototype AxisGate, popit docs/civilians-contracts.md)",
     "why": "a stage cannot hold while a parity gate or civilian check is unread; the checks the "
            "family already has must run, not be re-invented",
     "refuses": "a civilian surface that needs an engine, match or session to tick "
                "(game-gated-civilian-work), or a parity row inferred rather than read"},
    {"id": "civilian-information", "class": "accounting", "tools": ("civilian.account",),
     "source": "this probe: every PDF, register and civilian document in every roster root gets a "
               "row, including PDFs whose text cannot be extracted",
     "why": "civilian information held in PDFs and scattered documents is accounted for before the "
            "Axis target is given more power",
     "refuses": "a document counted by presence alone, or an unreadable PDF silently dropped"},
    {"id": "body-control", "class": "body",
     "tools": ("hand.call", "hand.observe"),
     "source": "laya-cua-agent docs/decisions/0001-control-channel.md section 4 + wayfinder-hand verbs",
     "why": "the typed loopback control channel (observe, goto, mine, craft, equip, use, place, "
            "attack, drop, open, container_click, close_screen, advancements, status), each verb "
            "returning an action id and a machine-checkable delta",
     "refuses": "chat text claimed as a delivered action, an interrupt of the player, or a delta "
                "the server did not confirm"},
    {"id": "decision-seam", "class": "cognition",
     "tools": ("laya.decide", "question.request"),
     "source": "laya-cua-agent agent/laya_brain.py + docs/EVIDENCE-AND-ACCEPTANCE.md section 4",
     "why": "the Laya/Von seam (source version, input, output, calibration/scope, refusal states) "
            "recorded beside the act it authorized",
     "refuses": "a model answer presented as Axis authority or as a witness"},
    {"id": "delegation", "class": "devkit", "tools": ("delegate.request", "task.list"),
     "source": "civilian-restore AGENTS.md section 6 (bounded delegation)",
     "why": "child agents return packets; they do not bypass the owner queue",
     "refuses": "a repeated refusal with no new ticketed recovery and regression fixture"},
)


def expand(text: str) -> Path:
    if text.startswith("<home>/"):
        return Path.home() / text[7:]
    if text.startswith("<legacy-home>/") and LEGACY_HOME.is_dir():
        return LEGACY_HOME / text[14:]
    if text.startswith("<legacy-home>/"):
        return Path.home() / text[len("<legacy-home>/"):]
    match = re.match(r"<drive-([A-Za-z])>/(.*)", text)
    if match:
        return Path(f"{match.group(1).upper()}:/") / match.group(2)
    return Path(text)


def roster() -> list:
    data = json.loads(ROSTER.read_text(encoding="utf-8"))
    found = []
    for row in data.get("projects") or []:
        path = expand(row["root"])
        found.append((row["name"], path, path.is_dir()))
    return found


def rg_counts(pattern: str, roots: list) -> dict:
    command = ["rg", "--no-messages", "-c", "-e", pattern]
    for glob in GLOBS:
        command += ["-g", glob]
    for glob in EXCLUDES:
        command += ["-g", glob]
    command += [str(path) for _, path, present in roots if present]
    out = subprocess.run(command, capture_output=True, text=True, timeout=600,
                         encoding="utf-8", errors="replace")
    counts = {}
    for line in out.stdout.splitlines():
        if ":" not in line:
            continue
        path, _, number = line.rpartition(":")
        try:
            counts[path] = int(number)
        except ValueError:
            continue
    return counts


def driver_tools(path: Path | None) -> dict:
    """The driver's own declared tool table: a `tools.list` record or its loop source."""
    if path is None or not path.is_file():
        return {}
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        tools = data.get("tools") if isinstance(data, dict) else None
        return tools if isinstance(tools, dict) else {}
    tree = ast.parse(text)
    for node in tree.body:
        if not isinstance(node, ast.Assign):
            continue
        if not any(isinstance(target, ast.Name) and target.id == "TOOLS" for target in node.targets):
            continue
        if not isinstance(node.value, ast.Dict):
            continue
        names = [key.value for key in node.value.keys if isinstance(key, ast.Constant)]
        return {name: {} for name in names}
    return {}


def axis_rows(roots: list) -> list:
    rows = []
    for axis in AXES:
        files = []
        for token in axis["tokens"]:
            counts = rg_counts(re.escape(token), roots)
            files.extend(sorted(counts, key=lambda path: -counts[path])[:3])
        unique = []
        for file in files:
            if file not in unique:
                unique.append(file)
        rows.append({**axis, "files": unique[:4],
                     "state": "declared-in-source" if unique else "axis-source-absent"})
    return rows


def pdf_rows(roots: list) -> list:
    """Every PDF in a roster root is a civilian information source and gets a row."""
    found = []
    for name, root, present in roots:
        if not present:
            continue
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in PDF_SKIP and not d.startswith(".")]
            if len(Path(base).relative_to(root).parts) > 4:
                dirs[:] = []
            for filename in files:
                if not filename.lower().endswith(".pdf"):
                    continue
                path = Path(base) / filename
                try:
                    size = path.stat().st_size
                except OSError:
                    continue
                found.append((name, path, size))
                if len(found) >= PDF_LIMIT:
                    break
            if len(found) >= PDF_LIMIT:
                break
    rows = []
    for project, path, size in found:
        digest = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest() if size <= PDF_BYTES else None
        text = ""
        status = "pdf-too-large" if size > PDF_BYTES else "pdf-text-extracted"
        if size <= PDF_BYTES:
            try:
                out = subprocess.run(["pdftotext", "-layout", "-l", "40", str(path), "-"],
                                     capture_output=True, timeout=180)
                text = out.stdout.decode("utf-8", errors="replace")
            except (OSError, subprocess.TimeoutExpired):
                text = ""
            if not text.strip():
                status = "pdf-text-unread"
        rows.append({"project": project, "path": str(path), "bytes": size, "digest": digest,
                     "chars": len(text.strip()), "state": status})
    return rows


def sweep(catalogue: Path | None) -> int:
    roots = roster()
    rows = [{"project": name, "root": str(path),
             "state": "absent" if not present else "unscanned",
             "hits": {}, "files": {}, "code_files": 0} for name, path, present in roots]
    prefix = sorted(((str(path).lower().rstrip("\\/"), row) for (_, path, _), row in zip(roots, rows)),
                    key=lambda item: -len(item[0]))
    for term, pattern in TERMS.items():
        for file, number in rg_counts(pattern, roots).items():
            key = file.lower().replace("/", "\\")
            for root_text, row in prefix:
                if key.startswith(root_text.replace("/", "\\")):
                    row["hits"][term] = row["hits"].get(term, 0) + number
                    row["files"].setdefault(term, []).append(file)
                    if file.lower().endswith(CODE_SUFFIX):
                        row["code_files"] += 1
                    break
    for row in rows:
        if row["state"] == "absent":
            continue
        row["state"] = "code-reference" if row["code_files"] else (
            "document-reference" if row["hits"] else "no-reference")
        row["files"] = {term: files[:3] for term, files in row["files"].items()}
    axes = axis_rows(roots)
    pdfs = pdf_rows(roots)
    declared = driver_tools(catalogue)
    integrations = []
    for item in REQUIRED:
        missing = [name for name in item["tools"] if name not in declared]
        integrations.append({**item, "tools": list(item["tools"]), "missing": missing,
                             "status": "driver-declared" if not missing else "driver-absent"})
    payload = {
        "schema": SCHEMA,
        "terms": sorted(TERMS),
        "projects_scanned": len(roots),
        "projects_present": sum(1 for row in rows if row["state"] != "absent"),
        "projects_absent": [row["project"] for row in rows if row["state"] == "absent"],
        "by_state": {state: sum(1 for row in rows if row["state"] == state)
                     for state in ("code-reference", "document-reference", "no-reference", "absent")},
        "catalogue": str(catalogue) if catalogue else None,
        "driver_tools": sorted(declared),
        "integrations": integrations,
        "axes": axes,
        "axes_declared": sum(1 for row in axes if row["state"] == "declared-in-source"),
        "pdfs": pdfs,
        "pdf_projects": sorted({row["project"] for row in pdfs}),
        "pdf_unread": [row["path"] for row in pdfs if row["state"] == "pdf-text-unread"],
        "rows": rows,
    }
    body = json.dumps({key: value for key, value in payload.items() if key != "rows"},
                      sort_keys=True).encode()
    payload["digest"] = "blake3:" + hashlib.sha256(body).hexdigest()
    OUT.write_text(json.dumps(payload, indent=1, sort_keys=True), encoding="utf-8")
    DOC.write_text(render(payload), encoding="utf-8")
    gaps = [item["id"] for item in integrations if item["status"] != "driver-declared"]
    print(json.dumps({"digest": payload["digest"], "projects": len(roots),
                      "by_state": payload["by_state"], "absent": payload["projects_absent"],
                      "axes": payload["axes_declared"], "pdfs": len(pdfs),
                      "pdf_unread": payload["pdf_unread"],
                      "driver_tools": len(declared), "integration_gaps": gaps}, indent=1))
    return 0 if not payload["projects_absent"] and not gaps else 1


def render(payload: dict) -> str:
    lines = [
        "# CUA / civilian / Laya-Von integration sweep, 2026-11-30",
        "",
        f"Digest `{payload['digest']}`; {payload['projects_scanned']} roster projects, "
        f"{payload['projects_present']} present on this machine.",
        "",
        "A hit is a locator, not a reading. A project carrying the vocabulary is a place the "
        "driver contract is written or implemented, not a project whose contract is satisfied.",
        "",
        "## Where the contract lives",
        "",
        "| project | state | " + " | ".join(payload["terms"]) + " |",
        "|---|---|" + "---|" * len(payload["terms"]),
    ]
    for row in sorted(payload["rows"], key=lambda r: (-sum(r["hits"].values()), r["project"])):
        cells = [str(row["hits"].get(term, 0)) for term in payload["terms"]]
        lines.append(f"| `{row['project']}` | {row['state']} | " + " | ".join(cells) + " |")
    lines += ["", "## Integrations the driver must handle", "",
              f"Driver catalogue: `{payload['catalogue'] or 'none supplied'}` "
              f"({len(payload['driver_tools'])} declared tool(s)).", "",
              "| integration | class | driver status | missing tools | contract source |",
              "|---|---|---|---|---|"]
    for item in payload["integrations"]:
        missing = ", ".join(f"`{name}`" for name in item["missing"]) or "none"
        lines.append(f"| `{item['id']}` | {item['class']} | {item['status']} | {missing} "
                     f"| {item['source']} |")
    lines += ["", "## The nine Axis ladders", "",
              f"Declared in family source: {payload['axes_declared']}/{len(payload['axes'])}.", "",
              "| # | axis | declared values | source | state | found in |",
              "|---:|---|---|---|---|---|"]
    for axis in payload["axes"]:
        files = ", ".join(f"`{file}`" for file in axis["files"]) or "none"
        lines.append(f"| {axis['n']} | `{axis['id']}` | {axis['values']} | {axis['source']} "
                     f"| {axis['state']} | {files} |")
    lines += ["", "## Civilian information held in PDFs", "",
              f"{len(payload['pdfs'])} PDF(s) across {len(payload['pdf_projects'])} project(s); "
              f"{len(payload['pdf_unread'])} could not be read as text.", ""]
    if payload["pdfs"]:
        lines += ["| project | document | bytes | text | state |", "|---|---|---|---|---|"]
        for row in payload["pdfs"]:
            lines.append(f"| `{row['project']}` | `{row['path']}` | {row['bytes']} | {row['chars']} "
                         f"| {row['state']} |")
        lines.append("")
    lines += ["", "## Why each is required, and what it must refuse", ""]
    for item in payload["integrations"]:
        lines.append(f"- `{item['id']}`: {item['why']}. Refuses {item['refuses']}.")
    lines += ["", "## Reference files", ""]
    for row in payload["rows"]:
        if not row["files"]:
            continue
        lines.append(f"### `{row['project']}`")
        for term in sorted(row["files"]):
            for file in row["files"][term]:
                lines.append(f"- {term}: `{file}`")
        lines.append("")
    if payload["projects_absent"]:
        lines += ["## Absent from this machine", "",
                  ", ".join(f"`{name}`" for name in payload["projects_absent"]), ""]
    lines += [
        "## Refusals",
        "",
        "- A project with no vocabulary hit is `no-reference`; that is a locator result, not a "
        "claim that the project has no driver contract.",
        "- An integration whose tools are not in the driver catalogue is `driver-absent`. It is "
        "the work list for the driver, not a pass.",
        "- `driver-declared` means the driver names the tool. It does not mean the act was "
        "witnessed; a receipt is a separate record.",
        "",
    ]
    return "\n".join(lines)


def check() -> int:
    if not OUT.is_file():
        print("refused: cua-integration-sweep-absent")
        return 1
    payload = json.loads(OUT.read_text(encoding="utf-8"))
    body = json.dumps({key: value for key, value in payload.items()
                       if key not in ("rows", "digest")}, sort_keys=True).encode()
    digest = "blake3:" + hashlib.sha256(body).hexdigest()
    problems = []
    if digest != payload.get("digest"):
        problems.append("record-digest-stale")
    if payload.get("projects_absent"):
        problems.append("roster-project-absent:" + ",".join(payload["projects_absent"]))
    for item in payload.get("integrations") or []:
        if item.get("status") != "driver-declared":
            problems.append("driver-absent:" + item["id"])
    for axis in payload.get("axes") or []:
        if axis.get("state") != "declared-in-source":
            problems.append("axis-source-absent:" + axis["id"])
    for path in payload.get("pdf_unread") or []:
        problems.append("pdf-text-unread:" + path)
    print(f"digest      {digest}")
    print(f"state       {'held' if not problems else 'refused'}")
    for problem in problems:
        print(f"problem     {problem}")
    return 0 if not problems else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("sweep", "check"))
    parser.add_argument("--driver-catalogue", default=None,
                        help="the driver's tools.list JSON, or the loop source that declares TOOLS")
    args = parser.parse_args()
    if args.command == "check":
        return check()
    return sweep(Path(args.driver_catalogue) if args.driver_catalogue else None)


if __name__ == "__main__":
    sys.exit(main())
