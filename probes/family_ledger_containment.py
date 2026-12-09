"""Contain every ledger, autological ledger, audit, probe and tool the family roster names.

Each file is read, not stat-ed: its bytes are hashed, its JSON rows are counted and stamped, the
schema it declares is recorded, and `autological/` surfaces (the self-describing ledgers) are
named as such. A file that cannot be read is a row, not a silence.

    python probes/family_ledger_containment.py
"""

from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
ROSTER = ROOT / "docs" / "family-projects.json"
OUT_JSON = ROOT / "probes" / "family_ledger_containment.json"
OUT_MD = ROOT / "probes" / "2026-11-30-family-ledger-containment.md"

ISO = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2}))?$")
SURFACES = ("logs", "ledger", "ledgers", "audit", "audits", "autological", "probes", "data/probes",
            "tools", "scripts", "decisions", "docs/authority", "refusals", "failures")
SKIP = {".git", "node_modules", "target", "build", "dist", "content", "__pycache__", ".venv"}
TEXT = {".jsonl", ".json", ".md", ".py", ".yaml", ".yml", ".txt", ".toml", ".sh", ".ps1", ".mjs", ".js"}
CAP = 4_000_000


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def blake3(data: bytes):
    import importlib.util  # noqa: PLC0415

    if importlib.util.find_spec("blake3") is None:
        return hashlib.sha256(data)
    import blake3 as module  # noqa: PLC0415

    return module.blake3(data)


def digest(data: bytes) -> str:
    try:
        from blake3 import blake3  # noqa: PLC0415
        return "blake3:" + blake3(data).hexdigest()
    except ImportError:
        return "sha256:" + hashlib.sha256(data).hexdigest()


def resolve(raw: str) -> pathlib.Path:
    for token, target in (("<drive-F>", "F:"), ("<home>", str(pathlib.Path.home())),
                          ("<legacy-home>", str(pathlib.Path.home()))):
        if raw.startswith(token):
            raw = target + raw[len(token):]
    return pathlib.Path(raw)


def read_rows(data: bytes) -> tuple[int, list[dict], int]:
    rows, bad, stamps = [], 0, []
    if len(data) > CAP:
        return 0, [], 0
    for line in data.decode("utf-8", "replace").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            row = json.loads(line)
        except ValueError:
            bad += 1
            continue
        rows.append(row)
        stamp = row.get("at")
        if isinstance(stamp, str) and ISO.match(stamp):
            stamps.append(stamp)
    return len(rows), stamps, bad


def contain(project: str, root: pathlib.Path, path: pathlib.Path) -> dict:
    entry = {"project": project, "file": "/".join(path.relative_to(root).parts),
             "bytes": None, "digest": None, "state": "read"}
    try:
        data = path.read_bytes()
    except OSError as error:
        entry.update({"state": "unreadable", "detail": str(error)[:80]})
        return entry
    entry["bytes"] = len(data)
    entry["digest"] = digest(data)
    entry["autological"] = any(part == "autological" or part == "autological.jsonl"
                               for part in path.parts) or "autological" in path.name
    if path.suffix == ".jsonl":
        count, stamps, bad = read_rows(data)
        entry.update({"kind": "ledger", "rows": count, "stamps": len(stamps),
                      "unparsed": bad,
                      "first": stamps[0] if stamps else None,
                      "last": stamps[-1] if stamps else None,
                      "declares_schema": '"schema"' in data[:400].decode("utf-8", "replace")})
    elif path.suffix == ".json":
        try:
            body = json.loads(data.decode("utf-8", "replace"))
        except ValueError:
            entry.update({"kind": "json", "declares_schema": False, "state": "unparsed-json"})
            return entry
        entry.update({"kind": "audit-or-schema" if isinstance(body, dict) else "json",
                      "declares_schema": isinstance(body, dict) and "schema" in body,
                      "schema": body.get("schema") if isinstance(body, dict) else None})
    elif path.suffix == ".py":
        entry["kind"] = "tool"
        entry["declares_schema"] = b'"schema"' in data
    else:
        entry["kind"] = "record"
        entry["declares_schema"] = b"schema" in data
    return entry


def main() -> int:
    roster = json.loads(ROSTER.read_text(encoding="utf-8")).get("projects") or []
    files = []
    for project in roster:
        name = project.get("name")
        root = resolve(project.get("root") or "")
        if not root.is_dir():
            files.append({"project": name, "file": project.get("root"), "state": "root-unreachable",
                          "kind": "project"})
            continue
        for surface in SURFACES:
            base = root / surface
            if not base.is_dir():
                continue
            for path in sorted(base.rglob("*")):
                if not path.is_file() or path.suffix not in TEXT:
                    continue
                if any(part in SKIP for part in path.parts):
                    continue
                if len(path.relative_to(base).parts) > 4:
                    continue
                files.append(contain(name, root, path))
    by_kind, by_project, unreadable = {}, {}, []
    for entry in files:
        by_kind[entry.get("kind", "unknown")] = by_kind.get(entry.get("kind", "unknown"), 0) + 1
        by_project[entry["project"]] = by_project.get(entry["project"], 0) + 1
        if entry.get("state") != "read":
            unreadable.append(entry)
    report = {"schema": "civilian-restore.family-ledger-containment/1", "at": now(),
              "projects": len(roster), "files": files, "by_kind": by_kind,
              "by_project": by_project, "unreadable": unreadable,
              "refusals": [{"code": f"{entry['state']}:{entry['project']}"} for entry in unreadable],
              "state": "refused" if unreadable else "held"}
    report["digest"] = "blake3:" + blake3(canonical(report)).hexdigest()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = ["# Family ledger containment", "",
             f"{len(files)} files read across {len(by_project)} projects, from {len(roster)} roster entries.",
             f"{len(unreadable)} could not be read and are named with their reason.", "",
             "| kind | files |", "|---|---|"]
    for kind, count in sorted(by_kind.items(), key=lambda item: -item[1]):
        lines.append(f"| {kind} | {count} |")
    lines.append("")
    for project in sorted(by_project):
        lines.append(f"## {project}")
        lines.append("")
        lines.append("| file | kind | bytes | digest | rows | schema | autological |")
        lines.append("|---|---|---|---|---|---|---|")
        for entry in files:
            if entry["project"] != project:
                continue
            lines.append("| `{file}` | {kind} | {bytes} | `{digest}` | {rows} | {schema} | {auto} |".format(
                file=entry.get("file"), kind=entry.get("kind", entry.get("state")),
                bytes=entry.get("bytes"), digest=(entry.get("digest") or "")[:24],
                rows=entry.get("rows", ""), schema=entry.get("declares_schema", ""),
                auto=entry.get("autological", "")))
        lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"files": len(files), "by_kind": by_kind, "unreadable": len(unreadable)},
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
