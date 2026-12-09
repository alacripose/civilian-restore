"""Speak to the Debian host's Axis (`secure-shell-axis.service`).

On Windows the Axis binds loopback on the machine that owns it, so every call rides `wsl.exe -d
Debian` and the ssh it carries. On the machine itself the same routes are plain loopback HTTP, and
the client says which carrier it used instead of pretending they are the same path. The body goes
on stdin (carried) or in the request body (local), never in a command line.

    python axis_client.py state
    python axis_client.py register <json>
    python axis_client.py attest <json>
    python axis_client.py ticket <json>
    python axis_client.py act <json>
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import urllib.error
import urllib.request

DISTRO = "Debian"
HOST = "192.168.0.15"
KEY = "/root/m0/id_ed25519"
BASE = "http://127.0.0.1:8787"


def local() -> bool:
    """The Axis is loopback on the machine; a process already on it needs no carrier."""
    return os.name != "nt" and os.path.isdir("/run/systemd/system")


def _local_call(path: str, body: dict | None, timeout: int) -> dict:
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(f"{BASE}{path}", data=data, method="POST" if data else "GET",
                                     headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as answer:
            text = answer.read().decode("utf-8", "replace")
            status = answer.status
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", "replace")
        status = error.code
    except (urllib.error.URLError, OSError) as error:
        return {"transport": "local-loopback", "transport_exit": 127,
                "answer": None, "stderr": str(error)[:300]}
    try:
        return {"transport": "local-loopback", "transport_exit": 0, "status": status,
                "answer": json.loads(text) if text.strip() else None}
    except json.JSONDecodeError:
        return {"transport": "local-loopback", "transport_exit": 0, "status": status,
                "answer": text[:1200]}


def call(path: str, body: dict | None = None, timeout: int = 60) -> dict:
    if local():
        return _local_call(path, body, timeout)
    if body is None:
        remote = f"curl -sS -m 10 {BASE}{path}"
        payload = None
    else:
        remote = (f"curl -sS -m 15 -X POST {BASE}{path} "
                  "-H content-type:application/json --data-binary @-")
        payload = json.dumps(body).encode()
    command = ("cd /root; PATH=/usr/bin:/bin /usr/bin/ssh -o BatchMode=yes "
               f"-o StrictHostKeyChecking=no -o ConnectTimeout=8 -i {KEY} root@{HOST} "
               f"{shlex.quote(remote)}")
    row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c", command],
                         input=payload, capture_output=True, timeout=timeout,
                         creationflags=0x08000000)
    text = row.stdout.decode("utf-8", "replace").strip()
    try:
        return {"transport": "wsl-ssh", "transport_exit": row.returncode,
                "answer": json.loads(text) if text else None}
    except json.JSONDecodeError:
        return {"transport": "wsl-ssh", "transport_exit": row.returncode, "answer": text[:1200],
                "stderr": row.stderr.decode("utf-8", "replace")[:400]}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    command = sys.argv[1]
    routes = {"state": "/api/axis/state", "register": "/api/axis/drivers",
              "attest": "/api/axis/attest", "ticket": "/api/axis/tickets",
              "act": "/api/axis/act", "stars": "/api/axis/stars"}
    if command not in routes:
        raise SystemExit(f"unknown command {command}")
    body = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
    print(json.dumps(call(routes[command], body), indent=2)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
