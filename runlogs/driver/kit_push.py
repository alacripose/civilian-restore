"""Carry a local file to the machine and run it there, both as signed driver calls.

    python runlogs/driver/kit_push.py <local-file> <remote-path> [command]

The file is written with `fs.write` and executed with `shell.exec` on the machine's own desk driver;
nothing is executed by the distro and no bare ssh command is used for the act itself.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, "F:/Documents/popit-shell")

from tools.cua_devkit.debian import Debian  # noqa: E402


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    local = pathlib.Path(sys.argv[1])
    remote = sys.argv[2]
    command = sys.argv[3] if len(sys.argv) > 3 else f"python3 {remote}"
    kit = Debian()
    written = kit._driver("fs.write", {"path": remote, "content": local.read_text(encoding="utf-8")})
    print("WRITE", written.get("task_id"), written.get("status"), written.get("code"))
    ran = kit._driver("shell.exec", {"command": command, "timeout_ms": 120000})
    result = ran.get("result") or {}
    print("RUN", ran.get("task_id"), ran.get("status"), "exit", result.get("exit"))
    print(result.get("stdout") or "")
    if (result.get("stderr") or "").strip():
        print("-- stderr --")
        print(result.get("stderr")[-1500:])
    return 0 if ran.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
