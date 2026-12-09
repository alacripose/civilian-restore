"""Stop every Proton, steam and deadworks process this user owns.

    python3 stop_all.py
"""
import os
import signal
import time
from pathlib import Path

ME = os.getuid()
NEEDLES = ("deadworks.exe", "GE-Proton11-14", "steam.exe")


def matches():
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            cmdline = (entry / "cmdline").read_bytes().decode("utf-8", "replace")
            if not any(needle in cmdline for needle in NEEDLES):
                continue
            if (entry / "status").stat().st_uid != ME:
                continue
            if (entry / "stat").read_text().split()[2] == "Z":
                continue
            found.append(int(entry.name))
        except OSError:
            continue
    return found


def main() -> int:
    pids = matches()
    for pid in pids:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
    time.sleep(5)
    left = matches()
    print("killed", pids)
    print("left", left)
    return 0 if not left else 1


if __name__ == "__main__":
    raise SystemExit(main())
