"""Restart the Debian desk as root and prove which module it is running.

A unit restart is a launcher step, not a family act, so it rides the carrier; the acts that follow
(the line, the turns) still ride the driver.

    python runlogs/driver/restart_desk.py
"""
import sys

sys.path.insert(0, "runlogs/driver")

import carrier  # noqa: E402

REMOTE = ("id -u; grep -c POPIT_INCOME_ROOT /srv/popit-shell/calls.py; "
          "systemctl restart popit-desk; sleep 6; systemctl is-active popit-desk; "
          "ss -ltn | grep 5207; "
          "curl -sS -m 6 -o /dev/null -w 'toast=%{http_code}\\n' http://127.0.0.1:5207/api/toast")


def main() -> int:
    row = carrier.ssh(REMOTE, timeout=180)
    print("exit", row["exit"])
    print(row["stdout"])
    if row["stderr"].strip():
        print("-- stderr --")
        print(row["stderr"][-500:])
    return 0 if row["exit"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
