"""Read the Debian desk's own record: revision, and the tail of the archive it renders.

    python3 desk_tail.py [rows]
"""
import json
import sys
import urllib.request

DESK = "http://127.0.0.1:5207"


def main() -> int:
    rows = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    state = json.loads(urllib.request.urlopen(DESK + "/api/toast", timeout=20)
                       .read().decode("utf-8"))
    print("DESK revision", state.get("revision"), "at", state.get("at"))
    print("DESK lines", len(state.get("calls") or []) if isinstance(state.get("calls"), list)
          else state.get("calls"))
    archive = state.get("archive") or []
    if isinstance(archive, dict):
        archive = archive.get("rows") or []
    for row in archive[-rows:]:
        print("ROW", row.get("id"), row.get("kind"), "role=" + str(row.get("role")),
              "call=" + str(row.get("call")), "|", str(row.get("text"))[:150])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
