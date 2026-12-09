import importlib.util
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path


def load(repo: Path, rev: str, name: str):
    source = subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{name}"],
                            capture_output=True, text=True, check=True).stdout
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as handle:
        handle.write(source)
        path = handle.name
    spec = importlib.util.spec_from_file_location(f"scope_{rev}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, len(source.splitlines())


def summarise(repo: Path, rev: str) -> dict:
    module, lines = load(repo, rev, "civilian_scope.py")
    items = list(module.ITEMS)
    ids = [item["id"] for item in items]
    repeated = [key for key, count in Counter(ids).items() if count > 1]
    statuses = Counter(item["status"] for item in items)
    groups = Counter(item["group"] for item in items)
    unknown = [item["id"] for item in items if item["status"] not in module.STATUSES]
    return {
        "rev": rev, "lines": lines, "rows": len(items),
        "statuses": dict(sorted(statuses.items())),
        "repeated_ids": repeated, "unknown_status": unknown,
        "groups": dict(sorted(groups.items())),
        "ids": ids,
        "by_id": {item["id"]: item for item in items},
        "status_tuple": module.STATUSES,
    }


def main():
    repo = Path(sys.argv[1])
    revs = sys.argv[2:]
    readings = [summarise(repo, rev) for rev in revs]
    for reading in readings:
        print(f"{reading['rev'][:9]} rows={reading['rows']} lines={reading['lines']} "
              f"statuses={reading['statuses']} repeated={reading['repeated_ids']} "
              f"unknown_status={reading['unknown_status']}")
    for old, new in zip(readings, readings[1:]):
        added = [i for i in new["ids"] if i not in old["ids"]]
        removed = [i for i in old["ids"] if i not in new["ids"]]
        moved = [(i, old["by_id"][i]["status"], new["by_id"][i]["status"])
                 for i in new["ids"] if i in old["by_id"] and old["by_id"][i]["status"] != new["by_id"][i]["status"]]
        print(f"{old['rev'][:9]} -> {new['rev'][:9]} added={len(added)} removed={len(removed)} "
              f"status_moved={len(moved)}")
        for item in added:
            print(f"  + {item} [{new['by_id'][item]['status']}]")
        for item in removed:
            print(f"  - {item}")
        for item, was, now in moved:
            print(f"  ~ {item} {was} -> {now}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
