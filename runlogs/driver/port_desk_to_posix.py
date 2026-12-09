"""Make the desk's WSL transport inert on the Debian host that has no `wsl.exe`.

The desk serves state wherever it runs; the WSL hop is the Windows client's. This script
adds `posix_port.py` and routes every `creationflags=0x08000000` through it, so a POSIX
host imports and starts the desk instead of dying on a Windows-only kwarg.

    python runlogs/driver/port_desk_to_posix.py --root F:/Documents/popit-shell
"""
from __future__ import annotations

import argparse
import pathlib
import re

PORT_MODULE = '''"""Subprocess shapes that only Windows accepts.

`creationflags` raises on POSIX, and `wsl.exe` does not exist there. The desk's WSL hop is
the Windows client's surface; the host that carries the desk answers `unavailable()` with a
named refusal instead of a crash, so one process can serve the fleet from either machine.
"""

from __future__ import annotations

import os
import subprocess

WINDOWLESS = {"creationflags": 0x08000000} if os.name == "nt" else {}
POSIX = os.name != "nt"


def unavailable(module: str, *, binary: bool = False) -> subprocess.CompletedProcess:
    """The shape a caller expects when this host has no WSL transport to offer."""

    return subprocess.CompletedProcess(
        args=[module], returncode=1,
        stdout=b"" if binary else "", stderr=f"{module}: wsl-transport-is-the-windows-client",
    )
'''

FILES = ["axis_bridge.py", "bridge.py", "debian_view.py", "debian_window.py",
         "calls.py", "envelope.py", "watchdog.py", "voice.py"]
IMPORT_AFTER = "from __future__ import annotations"
IMPORT_LINE = "from posix_port import WINDOWLESS  # noqa: E402  (the desk's Win32 kwargs)"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    root = pathlib.Path(parser.parse_args().root)
    (root / "posix_port.py").write_text(PORT_MODULE, encoding="utf-8")
    for name in FILES:
        path = root / name
        text = path.read_text(encoding="utf-8")
        if IMPORT_LINE not in text:
            text = text.replace(IMPORT_AFTER, IMPORT_AFTER + "\n\n" + IMPORT_LINE, 1)
        text = re.sub(r"creationflags=0x08000000", "**WINDOWLESS", text)
        path.write_text(text, encoding="utf-8")
        print(f"{name}: {text.count('**WINDOWLESS')} call(s) routed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
