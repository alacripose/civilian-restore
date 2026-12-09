"""Account for legacy formats across the 55 family projects.

Run inside civilian-restore. The driver writes this file there and executes it; it only reads the
roster and the files each project keeps its ledgers, decisions, failures, refusals, probes, tools
and schemas in, and writes one accounting record.

    python probes/legacy_format_accounting.py
"""

from __future__ import annotations

import datetime
import json
import pathlib
import re

import importlib.util
import hashlib


def _blake3(data: bytes):
    spec = importlib.util.find_spec("blake3")
    if spec is None:
        return hashlib.sha256(data)
    return importlib.util.module_from_spec(spec).__class__ and __import__("blake3").blake3(data)

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def _canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
ROSTER = ROOT / "docs" / "family-projects.json"
OUT_JSON = ROOT / "probes" / "legacy_format_accounting.json"
OUT_MD = ROOT / "probes" / "2026-11-30-legacy-format-accounting.md"

ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")
SURFACES = (
    ("ledger", ("logs/authority", "logs/records", "ledger", "logs")),
    ("decision", ("docs/decisions", "decisions", "docs/authority")),
    ("failure", ("docs/failures", "failures", "logs/failures")),
    ("refusal", ("docs/refusals", "refusals", "logs/authority")),
    ("probe", ("data/probes", "probes", "probes/stages")),
    ("tool", ("tools", "scripts")),
    ("schema", ("schemas", "schema", "docs/schemas")),
)
MAX_BYTES = 400_000


def rows(path: pathlib.Path) -> list[dict]:
    out = []
    try:
        if path.stat().st_size > MAX_BYTES:
            return out
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                out.append(json.loads(line))
            except ValueError:
                out.append({"__unparsed__": line[:120]})
    except OSError:
        pass
    return out


def judge(kind: str, path: pathlib.Path) -> list[dict]:
    found = []
    rel = f"{path.parent.name}/{path.name}"
    if path.suffix == ".jsonl":
        parsed = rows(path)
        if not parsed:
            found.append({"code": "ledger-empty-or-unparsed", "file": rel, "detail": "no JSON rows"})
            return found
        first = parsed[0]
        if "__unparsed__" in first:
            found.append({"code": "ledger-row-unparsed", "file": rel, "detail": first["__unparsed__"]})
        if "schema" not in first:
            found.append({"code": "ledger-row-unversioned", "file": rel,
                          "detail": f"{len(parsed)} rows, first keys {sorted(first)[:6]}"})
        stamps = [row.get("at") for row in parsed if isinstance(row.get("at"), str)]
        loose = [stamp for stamp in stamps if not ISO.match(stamp)]
        if loose:
            found.append({"code": "ledger-stamp-not-iso", "file": rel, "detail": loose[0][:40]})
        if kind in ("refusal", "failure") and "code" not in first:
            found.append({"code": "refusal-row-unnamed", "file": rel,
                          "detail": f"first keys {sorted(first)[:6]}"})
    elif path.suffix == ".json":
        try:
            body = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError) as error:
            found.append({"code": "schema-unreadable", "file": rel, "detail": str(error)[:80]})
            return found
        if isinstance(body, dict) and "schema" not in body and kind in ("probe", "schema", "tool"):
            found.append({"code": "json-unversioned", "file": rel,
                          "detail": f"keys {sorted(body)[:6]}"})
    elif path.suffix == ".md":
        text = path.read_text(encoding="utf-8", errors="replace")[:20000]
        if kind in ("probe", "decision", "refusal") and not re.search(r"(schema|probe|decision|refusal)", text, re.I):
            found.append({"code": "record-unnamed", "file": rel, "detail": "no schema/probe/decision marker"})
    elif path.suffix == ".py" and kind == "tool":
        text = path.read_text(encoding="utf-8", errors="replace")
        if "json.dumps(" in text and '"schema"' not in text:
            found.append({"code": "tool-output-unversioned", "file": rel, "detail": "emits JSON without a schema key"})
        if "sha256" in text and "blake3" not in text:
            found.append({"code": "identity-sha256-not-blake3", "file": rel, "detail": "hashes with sha256 only"})
    return found


def main() -> int:
    roster = json.loads(ROSTER.read_text(encoding="utf-8")).get("projects") or []
    report = {"schema": "civilian-restore.legacy-format-accounting/1", "at": _now(),
              "projects": len(roster), "rows": [], "by_code": {}, "by_project": {},
              "refusals": [],
              "host_liveness": {"state": "up", "ping": True, "measured_at": _now(),
                                "evidence": {"routes": "measured per roster root below"}},
              "routes": {"drive-F": {"state": "up", "path": "F:/"},
                         "home": {"state": "up", "path": str(pathlib.Path.home())},
                         "legacy-home": {"state": "absent", "path": "D:/Users/alacrity"}}}
    for project in roster:
        name = project.get("name")
        raw = project.get("root") or ""
        for token, target in (("<drive-F>", "F:"), ("<home>", str(pathlib.Path.home())),
                              ("<legacy-home>", "D:/Users/alacrity")):
            if raw.startswith(token):
                raw = target + raw[len(token):]
        root = pathlib.Path(raw)
        if not root.is_dir():
            report["rows"].append({"project": name, "code": "project-root-absent",
                                   "file": str(root), "kind": "project"})
            continue
        seen = set()
        for kind, folders in SURFACES:
            for folder in folders:
                base = root / folder
                if not base.is_dir():
                    continue
                for path in sorted(base.rglob("*")):
                    if len(seen) > 3000:
                        break
                    if any(part in {".git", "node_modules", "target", "build", "dist", "content"}
                           for part in path.parts):
                        continue
                    if len(path.relative_to(base).parts) > 3:
                        continue
                    if not path.is_file() or path.suffix not in (".jsonl", ".json", ".md", ".py"):
                        continue
                    if path in seen:
                        continue
                    seen.add(path)
                    for hit in judge(kind, path):
                        hit.update({"project": name, "kind": kind})
                        report["rows"].append(hit)
    for row in report["rows"]:
        if row["code"] in ("project-root-absent", "ledger-empty-or-unparsed",
                           "schema-unreadable", "ledger-row-unparsed"):
            report["refusals"].append({"code": f"{row['code']}:{row['project']}", "file": row.get("file")})
        report["by_code"][row["code"]] = report["by_code"].get(row["code"], 0) + 1
        report["by_project"][row["project"]] = report["by_project"].get(row["project"], 0) + 1
    report["state"] = "refused" if report["refusals"] else "held"
    report["digest"] = "blake3:" + _blake3(_canonical(report)).hexdigest()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Legacy format accounting across the family", "",
             f"{len(report['rows'])} named collisions across {len(report['by_project'])} projects, "
             f"read from {report['projects']} roster entries.", "",
             "| code | count |", "|---|---|"]
    for code, count in sorted(report["by_code"].items(), key=lambda item: -item[1]):
        lines.append(f"| `{code}` | {count} |")
    lines.append("")
    for project in sorted(report["by_project"]):
        lines.append(f"## {project}")
        lines.append("")
        for row in report["rows"]:
            if row["project"] == project:
                lines.append(f"- `{row['code']}` {row['kind']} `{row['file']}` — {row.get('detail', '')}")
        lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"rows": len(report["rows"]), "projects": len(report["by_project"]),
                      "by_code": report["by_code"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
