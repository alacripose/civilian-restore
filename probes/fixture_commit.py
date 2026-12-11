"""Commit the rebuilt block in every repo, through that repo's own pre-commit hook.

No `--no-verify`, no flag that skips a hook, and no second commit for a repo whose hook refuses:
a refusal is reported by name and the tree is left as the hook left it.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OFFICE = Path("F:/Documents/systems_orchestration_manager")
RECEIPT = HERE / "fixture-commit.json"
SUBJECT = "Carry the permanent fixture block rebuilt from the generator"
OFFICE_SUBJECT = "Carry the rebuilt block in the office register and open FIXTURE-0007"
RESTORE_SUBJECT = ("Rebuild the permanent fixture from the generator, and restore the ten owner "
                   "lines the 2026-12-08 edit removed")
RESTORE_FILES = (
    "AGENTS.md", "probes/family_project_audit.py", "probes/fixtures/owner-block-lines.json",
    "probes/fixture_owner_lines.py", "probes/fixture_rebuild.py", "probes/fixture_ticket.py",
    "probes/fixture_rollout.py", "probes/fixture_check.py", "probes/fixture_debian.py",
    "probes/fixture-restore-check.json", "probes/fixture-rollout.json",
    "probes/fixture-rollout.tsv", "probes/fixture-check.json", "probes/fixture-debian.json",
    "probes/fixture_variant_lines.py", "probes/fixtures/register-variant-lines.json",
    "probes/fixture_push.py", "probes/fixture_push_untracked.py",
    "probes/push-result.json", "probes/push-untracked-result.json",
    "probes/voice_unsigned_record.py", "probes/voice_receipt_signing.py",
    "probes/voice-receipt-signing.json",
    "logs/authority/2026-12-11-voice-receipts-unsigned.jsonl",
    ".gitignore",
)
OFFICE_FILES = ("AGENTS.md", "tickets/FIXTURE-0007.md")


def git(root, *args):
    row = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    return row.returncode, row.stdout.strip(), row.stderr.strip()


def commit(root, files, subject):
    code, out, err = git(root, "status", "--porcelain", "--", *files)
    if code != 0:
        return {"state": "refused", "refusal": "git-status", "detail": err[-300:]}
    if not out.strip():
        return {"state": "unchanged", "detail": "these paths carry no change"}
    code, out, err = git(root, "add", *files)
    if code != 0:
        return {"state": "refused", "refusal": "git-add", "detail": err[-300:]}
    code, out, err = git(root, "commit", "-m", subject)
    if code != 0:
        return {"state": "refused", "refusal": "pre-commit-hook" if err else "git-commit",
                "hook": err[-800:], "stdout": out[-400:]}
    code, head, _ = git(root, "rev-parse", "--short", "HEAD")
    return {"state": "committed", "head": head, "hook": err[-400:]}


def main():
    report = json.loads((ROOT / "docs" / "family-projects.json").read_text(encoding="utf-8"))
    rows = []
    rows.append({"project": "civilian-restore", **commit(ROOT, RESTORE_FILES, RESTORE_SUBJECT)})
    for row in report["projects"]:
        if row["name"] == "civilian-restore":
            continue
        target = _expand_root(row["root"])
        if target is None:
            rows.append({"project": row["name"], "state": "refused", "refusal": "root-unresolved",
                         "root": row["root"]})
            continue
        rows.append({"project": row["name"], "root": target.as_posix(),
                     **commit(target, ("AGENTS.md",), SUBJECT)})
    rows.append({"project": "systems_orchestration_manager", "root": OFFICE.as_posix(),
                 **commit(OFFICE, OFFICE_FILES, OFFICE_SUBJECT)})
    counts = {}
    for row in rows:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    receipt = {"schema": "civilian-restore.fixture-commit/1", "counts": counts,
               "rows": rows, "subject": SUBJECT}
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"counts": counts}, indent=2))
    for row in rows:
        if row["state"] == "refused":
            print("REFUSED", row["project"], row.get("refusal"), (row.get("hook") or "")[-200:])
    return 0 if not counts.get("refused") else 1


def _expand_root(placeholder):
    sys.path.insert(0, str(HERE))
    import family_project_audit as audit

    path = audit.expand(placeholder)
    return path if path.is_dir() else None


if __name__ == "__main__":
    sys.exit(main())
