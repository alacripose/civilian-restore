"""Read the Debian desk's unit state and its last journal lines, as root over the carrier.

    python runlogs/driver/desk_status.py
"""
import sys

sys.path.insert(0, "runlogs/driver")

import carrier  # noqa: E402

REMOTE = ("systemctl is-active popit-desk; systemctl is-enabled popit-desk; "
          "ss -ltn | grep -E '5207|5209' || echo no-desk-listeners; "
          "journalctl -u popit-desk -n 25 --no-pager | tail -25")


def main() -> int:
    row = carrier.ssh(REMOTE, timeout=120)
    print(row["stdout"])
    if row["stderr"].strip():
        print("-- stderr --")
        print(row["stderr"][-400:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
