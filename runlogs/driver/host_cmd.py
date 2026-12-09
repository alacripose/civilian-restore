"""Run one command on the Debian machine through the fixed devkit, and print what it returned.

    python runlogs/driver/host_cmd.py "systemctl is-active mongod"

The point of this helper is quoting: the command arrives as one argv element, is quoted once for
the host's shell, and executes over the kit's transport (`debian_view._ssh`), never in the distro.
"""
from __future__ import annotations

import shlex
import sys
import pathlib

sys.path.insert(0, "F:/Documents/popit-shell")

from tools.cua_devkit.debian import Debian  # noqa: E402


def main() -> int:
    # systemd and mongod emit box-drawing and arrows; the console is cp1252 on Windows.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) < 2:
        print("usage: host_cmd.py <command>", file=sys.stderr)
        return 2
    command = " ".join(sys.argv[1:])
    row = Debian()._exec(f"bash -lc {shlex.quote(command)}", timeout=540)
    print(row["stdout"], end="")
    if row["stderr"].strip():
        print("-- stderr --", file=sys.stderr)
        print(row["stderr"], end="", file=sys.stderr)
    return 0 if row["exit"] == 0 else row["exit"]


if __name__ == "__main__":
    raise SystemExit(main())
