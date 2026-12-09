"""Read every file in civilian-restore and record what reading it means.

Each text file is decoded, its bytes hashed, its line count taken, and its structure recorded —
headings for Markdown, top-level keys for JSON, the first line for JSONL, the declared schema for
both. Binaries are hashed and named with their format; they are not decoded and say so.

    python probes/civilian_restore_read.py
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "probes" / "civilian_restore_read.json"
SKIP = {".git", ".cloud-attachments"}
TEXT = {".md", ".txt", ".py", ".sh", ".ps1", ".json", ".jsonl", ".yaml", ".yml", ".toml",
        ".gitignore", ".cfg", ".ini"}
BINARY = {".png", ".pdf", ".zip", ".gguf", ".mp3", ".jpg", ".jpeg", ".gif", ".webm"}
CAP = 8_000_000


def hasher(data: bytes):
    if importlib.util.find_spec("blake3") is None:
        return hashlib.sha256(data)
    import blake3  # noqa: PLC0415

    return blake3.blake3(data)


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def structure(path: pathlib.Path, text: str) -> dict:
    suffix = path.suffix.lower()
    if suffix == ".md":
        heads = [line.strip("# ").strip() for line in text.splitlines() if line.startswith("#")]
        return {"headings": heads[:12], "heading_count": len(heads)}
    if suffix == ".json":
        try:
            body = json.loads(text)
        except ValueError:
            return {"parse": "unparsed"}
        if isinstance(body, dict):
            return {"keys": sorted(body)[:12], "schema": body.get("schema")}
        return {"items": len(body) if hasattr(body, "__len__") else None}
    if suffix == ".jsonl":
        first = next((line for line in text.splitlines() if line.strip().startswith("{")), "{}")
        try:
            row = json.loads(first)
        except ValueError:
            return {"parse": "unparsed"}
        return {"first_row_keys": sorted(row)[:10], "schema": row.get("schema")}
    if suffix in (".py", ".sh", ".ps1"):
        defs = [line.split("(")[0].split()[-1] for line in text.splitlines()
                if line.startswith(("def ", "class ", "function "))]
        return {"definitions": defs[:12], "definition_count": len(defs)}
    return {}


def main() -> int:
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or any(part in SKIP for part in path.parts):
            continue
        rel = "/".join(path.relative_to(ROOT).parts)
        data = path.read_bytes()
        entry = {"file": rel, "bytes": len(data), "digest": hasher(data).hexdigest()}
        suffix = path.suffix.lower()
        if suffix in TEXT or path.name in TEXT:
            entry["kind"] = "text"
            text = data.decode("utf-8", "replace") if len(data) <= CAP else ""
            entry["lines"] = text.count("\n") + (1 if text else 0)
            entry["read"] = "whole" if len(data) <= CAP else "over-cap"
            entry.update(structure(path, text))
        elif suffix in BINARY:
            entry.update({"kind": "binary", "read": "hashed-not-decoded", "format": suffix.lstrip(".")})
        else:
            entry.update({"kind": "other", "read": "hashed-not-decoded", "format": suffix or path.name})
        files.append(entry)
    counts = {}
    for entry in files:
        key = (entry["kind"], entry.get("read"))
        counts[f"{key[0]}:{key[1]}"] = counts.get(f"{key[0]}:{key[1]}", 0) + 1
    report = {"schema": "civilian-restore.repository-read/1", "files": files,
              "count": len(files), "bytes": sum(entry["bytes"] for entry in files),
              "counts": counts}
    report["digest"] = "blake3:" + hasher(canonical(report)).hexdigest()
    OUT.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"count": report["count"], "bytes": report["bytes"], "counts": counts,
                      "digest": report["digest"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
