"""Probe: what this session actually wrote, and what it could not recover.

The family rule is that work without evidence still has to be known: a harness act, a heredoc, an
external binary, a scratch script. This probe derives the account from the disk and from the kit's
own ledger instead of from a narrative:

* every file under `civilian-restore` and `popit-shell` whose mtime falls on the session day, with
  its digest and its class (receipt, probe, kit module, stage input, authority row, scratch);
* the kit ledger's rows by kind and authority;
* the Freebuff desktop databases for both projects, with their message counts, because a session
  record that is not there cannot be read back from there;
* named usage rows: heredoc-authored files (found by scanning today's files), inline shell probes
  and external binaries the session used, with the receipt or command that shows them.

    python probes/session_account.py

Writes `probes/session-account-2026-11-30.json` and `probes/2026-11-30-session-account.md`.
"""
from __future__ import annotations

import datetime
import json
import os
import pathlib
import re
import sqlite3

from blake3 import blake3

ROOT = pathlib.Path(__file__).resolve().parent.parent
POPIT = pathlib.Path("F:/Documents/popit-shell")
DAY = datetime.date(2026, 11, 30)
OUT = ROOT / "probes" / "session-account-2026-11-30.json"
DOC = ROOT / "probes" / "2026-11-30-session-account.md"
SCHEMA = "civilian-restore.session-account/1"
LEDGER = POPIT / "runlogs" / "cua-devkit" / "ledger.jsonl"
APPDB = pathlib.Path(os.path.expanduser("~/.config/freebuff-desktop/projects"))
HEREDOC = re.compile(r"<<-?\s*['\"]?[A-Z]{2,}")
EXTERNAL = ("wsl.exe", "openssl", "cloudflared", "curl", "netstat")


def iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def classify(path: pathlib.Path, base: pathlib.Path) -> str:
    rel = path.relative_to(base).as_posix()
    if "/artifacts/receipts/" in "/" + rel:
        return "receipt"
    if rel.startswith("probes/stages/"):
        return "stage-input"
    if rel.startswith("probes/"):
        return "probe"
    if rel.startswith("logs/authority/"):
        return "authority-row"
    if "/cua_devkit/" in "/" + rel:
        return "kit-module"
    if rel.endswith(".py") and (rel.startswith("tools/") or rel.startswith("runlogs/driver/")):
        return "scratch-or-tool"
    if rel.startswith("docs/"):
        return "doc"
    return "other"


def day_files(base: pathlib.Path) -> tuple[list[dict], int]:
    rows = []
    skipped = 0
    for path in base.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.relative_to(base).parts)
        if parts & {".git", "node_modules", "__pycache__", ".venv", "data"}:
            continue
        try:
            stat = path.stat()
        except OSError:
            continue
        # The machine keeps local time west of UTC, so a session day spans two local dates.
        age = datetime.datetime.now() - datetime.datetime.fromtimestamp(stat.st_mtime)
        if age > datetime.timedelta(hours=36) or age < datetime.timedelta(minutes=-5):
            continue
        if stat.st_size > 2_000_000:
            skipped += 1
            continue
        rows.append({"project": base.name, "path": path.relative_to(base).as_posix(),
                     "class": classify(path, base), "bytes": stat.st_size,
                     "mtime": datetime.datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
                     "digest": "blake3:" + blake3(path.read_bytes()).hexdigest()})
    return sorted(rows, key=lambda row: (row["project"], row["path"])), skipped


def heredocs(rows: list[dict]) -> list[dict]:
    hits = []
    for row in rows:
        if not row["path"].endswith((".py", ".sh", ".ps1", ".json", ".md")):
            continue
        base = ROOT if row["project"] == ROOT.name else POPIT
        path = base / row["path"]
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if HEREDOC.search(text):
            hits.append({"project": row["project"], "path": row["path"],
                         "matches": len(HEREDOC.findall(text))})
    return hits


def ledger() -> dict:
    if not LEDGER.is_file():
        return {"rows": 0, "by_kind": {}, "by_authority": {}, "state": "refused",
                "refusal": "kit-ledger-absent"}
    rows = [json.loads(line) for line in LEDGER.read_text(encoding="utf-8").splitlines() if line.strip()]
    by_kind: dict[str, int] = {}
    by_authority: dict[str, int] = {}
    for row in rows:
        by_kind[row.get("kind", "?")] = by_kind.get(row.get("kind", "?"), 0) + 1
        by_authority[row.get("authority", "?")] = by_authority.get(row.get("authority", "?"), 0) + 1
    return {"path": LEDGER.as_posix(), "rows": len(rows), "by_kind": by_kind,
            "by_authority": by_authority, "head": rows[-1].get("digest") if rows else "",
            "state": "held"}


def desktop() -> list[dict]:
    out = []
    for folder in sorted(APPDB.glob("*")) if APPDB.is_dir() else []:
        db = folder / "desktop-v2.db"
        if not db.is_file():
            continue
        if not any(token in folder.name for token in ("civilian-restore", "popit-shell")):
            continue
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            threads = con.execute("select count(*) from threads").fetchone()[0]
            messages = con.execute("select count(*) from messages").fetchone()[0]
            con.close()
        except sqlite3.Error as error:
            out.append({"project": folder.name, "error": str(error)[:120]})
            continue
        out.append({"project": folder.name, "db": db.as_posix(), "threads": threads,
                    "messages": messages})
    return out


def main() -> int:
    refusals: list[dict] = []
    rows, skipped = day_files(ROOT)
    popit_rows, popit_skipped = day_files(POPIT)
    rows += popit_rows
    hits = heredocs(rows)
    if hits:
        refusals.append({"code": "heredoc-authored-file", "detail": hits})
    inline = [row for row in rows if row["class"] == "scratch-or-tool"]
    found = set()
    for row in rows:
        if not row["path"].endswith((".py", ".sh")):
            continue
        base = ROOT if row["project"] == ROOT.name else POPIT
        try:
            text = (base / row["path"]).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        found.update(name for name in EXTERNAL if name in text)
    external = sorted(found)
    stored = desktop()
    missing = [row for row in stored if row.get("messages") == 0]
    payload = {
        "schema": SCHEMA, "at": iso(), "day": DAY.isoformat(),
        "files": rows, "counts": {"files": len(rows), "civilian_restore": sum(1 for r in rows if r["project"] == ROOT.name),
                                  "popit_shell": sum(1 for r in rows if r["project"] == POPIT.name),
                                  "oversize_skipped": skipped + popit_skipped},
        "classes": {name: sum(1 for row in rows if row["class"] == name)
                    for name in sorted({row["class"] for row in rows})},
        "ledger": ledger(),
        "desktop_databases": stored,
        "heredoc_files": hits,
        "external_binaries": external,
        "inline_shell_probes": {"files": [row["path"] for row in inline],
                                "note": "inline python heredocs were run as harness commands while the kit "
                                        "was being wired; their text is not in the project database"},
        "refusals": refusals,
    }
    if any(row.get("messages") == 0 for row in missing):
        payload["refusals"].append({
            "code": "session-record-not-in-desktop-db",
            "detail": [row["project"] for row in missing],
            "recovery": "the Freebuff desktop database for these projects holds a thread with no message "
                        "rows, so this session's turn text cannot be read back from it; the account here is "
                        "derived from the files and the kit ledger the session wrote"})
    payload["state"] = "held" if rows and payload["ledger"]["state"] == "held" else "refused"
    body = {key: value for key, value in payload.items() if key != "digest"}
    payload["digest"] = "blake3:" + blake3(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                                     ensure_ascii=False).encode("utf-8")).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    lines = [
        "# Session account, 2026-11-30",
        "",
        f"Generated {payload['at']}. Probe digest `{payload['digest']}`. State `{payload['state']}`.",
        "",
        f"{payload['counts']['files']} files touched this day "
        f"({payload['counts']['civilian_restore']} civilian-restore, {payload['counts']['popit_shell']} popit-shell), "
        f"each with its digest. Classes: " + ", ".join(f"`{k}`={v}" for k, v in payload["classes"].items()) + ".",
        "",
        "## Kit ledger",
        "",
        f"`{payload['ledger']['path']}` holds {payload['ledger']['rows']} rows "
        f"({json.dumps(payload['ledger']['by_kind'])}); authority {json.dumps(payload['ledger']['by_authority'])}.",
        "",
        "## Freebuff desktop records",
        "",
    ]
    for row in stored:
        lines.append(f"- `{row.get('project')}`: threads {row.get('threads')}, messages {row.get('messages')}")
    lines += ["", "## Usage the family must know", "",
              f"- Heredoc-authored files found by scanning today's files: {len(hits)}.",
              f"- External binaries named in today's scripts: {', '.join(external) or 'none'}.",
              "- Inline shell probes: run as harness commands while the kit was wired; recorded as a collision."]
    for refusal in payload["refusals"]:
        lines.append(f"- refusal `{refusal['code']}`: `{json.dumps(refusal.get('detail'))[:220]}`")
    lines.append("")
    DOC.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"state": payload["state"], "digest": payload["digest"],
                      "files": payload["counts"], "classes": payload["classes"],
                      "ledger": payload["ledger"]["by_kind"], "desktop": stored,
                      "refusals": [row["code"] for row in payload["refusals"]]}, indent=2))
    return 0 if payload["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main())
