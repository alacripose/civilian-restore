import json
import sys
from pathlib import Path

from blake3 import blake3

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "docs" / "world-model-index.json"
PAGE = ROOT / "docs" / "world-model" / "index.html"
ROSTER = ROOT / "docs" / "family-projects.json"
AGENTS = ROOT / "AGENTS.md"


def fail(code, detail):
    print(f"REFUSED {code}: {detail}")
    return 1


def main():
    problems = []
    agents = AGENTS.read_text(encoding="utf-8", errors="replace")
    for marker in ("**family-permanent-fixture:begin**", "**family-permanent-fixture:end**",
                   "family-project-audit:begin", "family-project-audit:end"):
        if marker not in agents:
            problems.append(f"agents-marker-absent:{marker}")
    if "Header digest" not in agents:
        problems.append("header-digest-absent")

    roster = json.loads(ROSTER.read_text(encoding="utf-8"))
    projects = roster.get("projects") or []
    if len(projects) < 55:
        problems.append(f"roster-short:{len(projects)}")

    index = json.loads(INDEX.read_text(encoding="utf-8"))
    rows = index.get("rows") or []
    totals = index.get("totals") or {}
    if totals.get("artifacts") != len(rows):
        problems.append(f"artifact-total:{totals.get('artifacts')}!={len(rows)}")
    for key in ("by_kind", "by_project", "by_machine"):
        if sum(row.get("artifacts", 0) for row in index.get(key) or []) != len(rows):
            problems.append(f"{key}-sum")
    required = ("path", "project", "machine", "kind", "bytes")
    for row in rows:
        for field in required:
            if field not in row:
                problems.append(f"row-field-absent:{field}")
                break
        if row.get("digest") is None and not row.get("unreadable") and row.get("kind") != "symlink":
            problems.append(f"row-digest-absent:{row.get('path')}")

    body = dict(index)
    stored = body.pop("digest", None)
    body.pop("digest_basis", None)
    # The writer digests the UTF-8 bytes it produced. Escaping non-ASCII would digest different bytes.
    raw = json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    computed = "blake3:" + blake3(raw).hexdigest()
    if stored != computed:
        problems.append(f"index-digest:{stored}!={computed}")

    page = PAGE.read_text(encoding="utf-8", errors="replace")
    for token in ("controls.css", "contour-boot.js", 'data-contour="', "<table>"):
        if token not in page:
            problems.append(f"page-token-absent:{token}")
    if stored and stored not in page:
        problems.append("page-does-not-carry-index-digest")

    if problems:
        for problem in problems:
            print(f"REFUSED {problem}")
        return 1
    print(f"held index={len(rows)} rows projects={len(projects)} digest={stored}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
