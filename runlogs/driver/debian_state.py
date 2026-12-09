"""Read the machine's server and plugin state through the signed driver.

    python runlogs/driver/debian_state.py
"""
import json
import sys

sys.path.insert(0, "F:/Documents/popit-shell")

from tools.cua_devkit.debian import Debian  # noqa: E402

STORE = "/srv/deadlock-classic/state/deadlock-classic"
RUN = "/home/alacrity/civilian-restore/runlogs/nocomeback"

COMMAND = (
    f"ls -l {STORE}/nocomeback.log 2>&1; "
    f"echo pid=$(cat {RUN}/server.pid 2>/dev/null); "
    f"echo procs=$(ps -eo args | grep -c deadworks); "
    f"grep -a -c 'managed' {RUN}/server_proton.log 2>/dev/null; "
    f"tail -3 {RUN}/server_proton.log 2>/dev/null"
)


def main() -> int:
    kit = Debian()
    answer = kit._driver("shell.exec", {"command": COMMAND, "timeout_ms": 60000})
    print(json.dumps({k: answer.get(k) for k in ("task_id", "status", "code", "tls")}))
    print((answer.get("result") or {}).get("stdout") or "")
    print((answer.get("result") or {}).get("stderr") or "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
