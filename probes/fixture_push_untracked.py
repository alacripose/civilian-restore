"""Push the repos that have an origin remote but no tracking branch.

A repo with no upstream is only unpushed because nobody set `branch.<name>.remote`. The remote is
already configured by the family, so the commit goes where the repo's own remote points. A repo with
no remote at all is stated as it is: making one is a different act.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import family_project_audit as audit

OUT = HERE / "push-untracked-result.json"


def git(root, *args):
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    return done.returncode, (done.stdout + done.stderr).decode("utf-8", "replace").strip()


def main():
    previous = json.loads((HERE / "push-result.json").read_text(encoding="utf-8"))
    rows = []
    for row in previous["rows"]:
        if row["state"] != "no-upstream":
            continue
        root = row["root"]
        code, remotes = git(root, "remote")
        if code != 0 or "origin" not in remotes.split():
            rows.append({"project": row["project"], "state": "no-remote", "root": root})
            continue
        _, branch = git(root, "branch", "--show-current")
        _, listing = git(root, "ls-remote", "--heads", "origin")
        heads = {line.split("refs/heads/")[-1] for line in listing.splitlines() if "refs/heads/" in line}
        target = branch if branch in heads else ("main" if "main" in heads else (branch or "HEAD"))
        code, out = git(root, "push", "origin", f"HEAD:refs/heads/{target}")
        rows.append({"project": row["project"], "state": "pushed" if code == 0 else "refused",
                     "root": root, "branch": branch, "target": target,
                     "remote_heads": sorted(heads), "output": out[-1200:]})
    counts = {}
    for row in rows:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    receipt = {"at": audit.datetime.now(audit.timezone.utc).isoformat(timespec="seconds"),
               "counts": counts, "rows": rows}
    OUT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(counts, indent=2))
    for row in rows:
        print(row["state"], row["project"], row.get("branch"), "->", row.get("target"),
              "|", (row.get("output") or "")[-200:].replace("\n", " "))
    return 0


if __name__ == "__main__":
    sys.exit(main())
