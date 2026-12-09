"""Carry one act through the family's signed TLS driver rather than the plain-HTTP wire.

The driver at https://127.0.0.1:8790 is TLS with an ed25519 envelope and a blake3 call digest;
`popit-shell/runlogs/driver/secure_client.py` is its client. This script only makes that client
available to the desk work so every desk act can carry a journal row.

    python signed_act.py read <path>
    python signed_act.py shell "<command>"
    python signed_act.py host <probe|install-axis|run>
    python signed_act.py desk [api/toast]
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "runlogs" / "driver"))

import secure_client  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    kind = sys.argv[1]
    if kind == "read":
        result = secure_client.call("fs.read", {"path": sys.argv[2]})
    elif kind == "shell":
        result = secure_client.call("shell.exec", {"command": sys.argv[2], "cwd": str(ROOT),
                                                  "timeout_ms": 120000})
    elif kind == "host":
        stage = sys.argv[2] if len(sys.argv) > 2 else "probe"
        carrier = pathlib.Path(__file__).resolve().parent / "host_act.py"
        command = f'"{sys.executable}" "{carrier}" {stage}'
        result = secure_client.call("shell.exec", {"command": command,
                                                  "cwd": str(carrier.parent),
                                                  "timeout_ms": 600000})
    elif kind == "desk":
        path = sys.argv[2] if len(sys.argv) > 2 else "/api/toast"
        probe = pathlib.Path(__file__).resolve().parent / "desk_probe.py"
        command = f'"{sys.executable}" "{probe}" {path}'
        result = secure_client.call("shell.exec", {"command": command,
                                                  "cwd": str(probe.parent),
                                                  "timeout_ms": 120000})
    else:
        raise SystemExit(f"unknown act {kind}")
    print(json.dumps(result, indent=2)[:6000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
