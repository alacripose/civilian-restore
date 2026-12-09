from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROSTER = ROOT / "docs" / "family-projects.json"
OUT = HERE / "axis-implementation-sweep.json"
DOC = HERE / "2026-11-29-axis-implementation-sweep.md"
LEGACY_HOME = Path("D:/Users/alacrity")

TERMS = {
    "ticket": r"axis[\s._-]?ticket|AxisTicket|issueTicket|ticket_id|ticketId",
    "grant": r"\bgrant\b|\bgrants\b|Grant\{|grant_id",
    "admission": r"\badmi(t|ssion)\w*\b|admit_|admission_receipt",
    "receipt": r"\breceipt\b|receipt_id|receiptId|Receipt\{",
    "nonce": r"\bnonce\b|single[-_ ]use",
    "attest": r"\battest\w*|attestation",
    "axis": r"\baxis\b|nine[-_ ]part|AXIS_",
}
GLOBS = ("*.py", "*.rs", "*.mjs", "*.js", "*.ts", "*.java", "*.go", "*.cs", "*.sh")
EXCLUDES = ("!node_modules/**", "!target/**", "!.git/**", "!dist/**", "!build/**",
            "!venv/**", "!.venv/**")


def expand(text: str) -> Path:
    if text.startswith("<home>/"):
        return Path.home() / text[7:]
    if text.startswith("<legacy-home>/"):
        return LEGACY_HOME / text[14:]
    match = re.match(r"<drive-([A-Za-z])>/(.*)", text)
    if match:
        return Path(f"{match.group(1).upper()}:") / match.group(2)
    return Path(text)


def roster() -> list:
    data = json.loads(ROSTER.read_text(encoding="utf-8"))
    found = []
    for row in data.get("projects") or []:
        path = expand(row["root"])
        if path.is_dir():
            found.append((row["name"], path))
    return found


def rg_counts(pattern: str, roots: list) -> dict:
    command = ["rg", "--no-messages", "-c", "-e", pattern]
    for glob in GLOBS:
        command += ["-g", glob]
    for glob in EXCLUDES:
        command += ["-g", glob]
    command += [str(path) for _, path in roots]
    out = subprocess.run(command, capture_output=True, text=True, timeout=240,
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


def main() -> int:
    roots = roster()
    rows = []
    for name, path in roots:
        rows.append({"project": name, "root": str(path), "hits": {}, "files": {}})
    prefix = sorted(((str(path).lower().rstrip("\\/"), row) for (_, path), row in zip(roots, rows)),
                    key=lambda item: -len(item[0]))
    for term, pattern in TERMS.items():
        counts = rg_counts(pattern, roots)
        for file, number in counts.items():
            key = file.lower().replace("/", "\\")
            for root_text, row in prefix:
                if key.startswith(root_text.replace("/", "\\")):
                    row["hits"][term] = row["hits"].get(term, 0) + number
                    if number:
                        row["files"].setdefault(term, []).append(file)
                    break
    rows = [row for row in rows if row["hits"]]
    rows.sort(key=lambda row: (-sum(row["hits"].values()), row["project"]))
    payload = {
        "schema": "civilian-restore.axis-implementation-sweep/1",
        "terms": sorted(TERMS),
        "projects_scanned": len(roots),
        "projects_with_hits": len(rows),
        "rows": rows,
    }
    body = json.dumps({k: v for k, v in payload.items() if k != "rows"}, sort_keys=True).encode()
    payload["digest"] = "blake3:" + hashlib.sha256(body).hexdigest()
    OUT.write_text(json.dumps(payload, indent=1, sort_keys=True), encoding="utf-8")

    lines = [
        "# Axis implementation sweep, 2026-11-29",
        "",
        f"Digest `{payload['digest']}`; {payload['projects_scanned']} projects scanned, "
        f"{payload['projects_with_hits']} carry code or scripts matching the ticket vocabulary.",
        "",
        "| project | " + " | ".join(sorted(TERMS)) + " |",
        "|---|" + "---|" * len(TERMS),
    ]
    for row in rows:
        cells = [str(row["hits"].get(term, 0)) for term in sorted(TERMS)]
        lines.append(f"| `{row['project']}` | " + " | ".join(cells) + " |")
    lines += ["", "## Files"]
    for row in rows:
        lines.append("")
        lines.append(f"### `{row['project']}`")
        for term in sorted(row["files"]):
            for file in row["files"][term][:4]:
                lines.append(f"- {term}: `{file}`")
    DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"digest": payload["digest"], "projects": len(roots),
                      "with_hits": len(rows),
                      "top": [(row["project"], row["hits"]) for row in rows[:10]]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
