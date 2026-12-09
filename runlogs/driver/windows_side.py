"""The Windows side of the dial-in round trip.

The desktop cannot reach the machine's loopback desk directly: a forward inside the distro is not
surfaced on Windows localhost here (measured, `FORWARD-ABSENT 15207`), so the Windows side speaks
through the devkit's own WSL->ssh carrier, which is the family's transport for every act that lands
on the machine. The participant name and the words are composed here, on Windows.

    python runlogs/driver/windows_side.py "<reply text>"
"""
from __future__ import annotations

import json
import os
import pathlib
import shlex
import sys

sys.path.insert(0, "F:/Documents/popit-shell")

from tools.cua_devkit.debian import Debian  # noqa: E402

AGENT = "Dialin Windows"
REMOTE = "/home/alacrity/civilian-restore/runlogs/driver/desk_peer.py"
LOCAL = pathlib.Path(__file__).resolve().parent / "desk_peer.py"
REPLY = ("Dialin Windows acknowledges the Debian wish: the line is heard on the Windows side, and "
         "this is the Windows reply carried back over the WSL channel.")


def main() -> int:
    text = sys.argv[1] if len(sys.argv) > 1 else REPLY
    kit = Debian()
    written = kit._driver("fs.write", {"path": REMOTE,
                                       "content": LOCAL.read_text(encoding="utf-8")})
    print("WRITE", written.get("task_id"), written.get("status"), flush=True)
    plan = {"agent": AGENT, "profile": "buffy", "text": text,
            "wait": int(os.environ.get("DIALIN_WAIT") or 90),
            "read_only": bool(os.environ.get("DIALIN_READ_ONLY")),
            "echo": bool(os.environ.get("DIALIN_ECHO"))}
    command = f"python3 {REMOTE} {shlex.quote(json.dumps(plan))}"
    ran = kit._driver("shell.exec", {"command": command, "timeout_ms": 180000})
    result = ran.get("result") or {}
    print("RUN", ran.get("task_id"), ran.get("status"), "exit", result.get("exit"), flush=True)
    if ran.get("status") != "ok":
        print("REFUSED", json.dumps(ran)[:900], flush=True)
    print(result.get("stdout") or "", flush=True)
    if (result.get("stderr") or "").strip():
        print("-- stderr --", flush=True)
        print((result.get("stderr") or "")[-1200:], flush=True)
    return 0 if ran.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
