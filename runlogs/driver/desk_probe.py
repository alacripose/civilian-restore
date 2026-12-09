"""Read the Debian desk's own loopback API through the WSL transport, and print one JSON row.

Runs on Windows. Used as the body of a signed driver act, so the digest and journal row belong
to the driver while the bytes come from the desk on the Debian host.

    python desk_probe.py /api/toast
"""
from __future__ import annotations

import json
import subprocess
import sys

DISTRO = "Debian"
HOST = "192.168.0.15"
KEY = "/root/m0/id_ed25519"


def main() -> int:
    raw = sys.argv[1] if len(sys.argv) > 1 else "api/toast"
    # A leading slash is rewritten by the Windows shell's path conversion, so the path is
    # passed without one and rebuilt here.
    path = "/" + raw.lstrip("/")
    remote = (f"curl -sS -m 8 -w '\\n%{{http_code}}' http://127.0.0.1:5207{path}")
    script = ("cd /root; PATH=/usr/bin:/bin /usr/bin/ssh -o BatchMode=yes "
              f"-o ConnectTimeout=5 -i {KEY} root@{HOST} \"{remote}\"")
    row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c", script],
                         capture_output=True, text=True, timeout=60,
                         encoding="utf-8", errors="replace", creationflags=0x08000000)
    text = (row.stdout or "").rstrip()
    body, _, status = text.rpartition("\n")
    print(json.dumps({"transport": f"wsl -d {DISTRO} -> ssh {HOST}",
                      "path": path, "exit": row.returncode,
                      "http": int(status) if status.strip().isdigit() else 0,
                      "body": body[:2000] if body else text[:2000],
                      "stderr": (row.stderr or "")[:400]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
