"""Push every family repo that is ahead of its upstream, and record what each push answered.

The repo list is the devkit's own declared scope, so a push names real roots and nothing else. A repo
with no upstream, no commits ahead, or no `.git` is stated as it is. Pushing is the family's decision,
recorded in the office ticket; this probe only carries it out and writes down the answer.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import family_project_audit as audit

OFFICE = Path("F:/Documents/systems_orchestration_manager")
SCOPE = OFFICE / "orchestration-devkit" / "scope" / "projects.json"
OUT = HERE / "push-result.json"


def git(root, *args):
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    return done.returncode, (done.stdout + done.stderr).decode("utf-8", "replace").strip()


def main():
    projects = json.loads(SCOPE.read_text(encoding="utf-8"))["projects"]
    rows = []
    for name, entry in sorted(projects.items()):
        root = Path(entry["root"].replace("\\", "/").rstrip("/"))
        if not (root / ".git").exists():
            rows.append({"project": name, "state": "not-a-repo", "root": str(root)})
            continue
        code, upstream = git(root, "rev-parse", "--abbrev-ref", "@{u}")
        if code != 0:
            rows.append({"project": name, "state": "no-upstream", "root": str(root)})
            continue
        code, ahead = git(root, "rev-list", "--count", "@{u}..HEAD")
        if code != 0 or int(ahead or 0) == 0:
            rows.append({"project": name, "state": "current", "root": str(root), "upstream": upstream})
            continue
        _, head = git(root, "rev-parse", "--short", "HEAD")
        _, remote = git(root, "remote", "get-url", "origin")
        code, out = git(root, "push")
        rows.append({"project": name, "state": "pushed" if code == 0 else "refused",
                     "root": str(root), "upstream": upstream, "commits": int(ahead),
                     "head": head, "remote": remote, "output": out[-1500:]})
    counts = {}
    for row in rows:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    receipt = {"at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
               "counts": counts, "rows": rows}
    OUT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(counts, indent=2))
    for row in rows:
        if row["state"] in ("pushed", "refused"):
            print(row["state"], row["project"], row.get("commits"), row.get("upstream"),
                  "|", (row.get("output") or "")[-220:].replace("\n", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main())
