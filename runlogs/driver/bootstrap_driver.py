"""Stage the signed TLS driver on the Debian machine and start it under systemd.

This is the bootstrap path, not an act surface: it uses the repo's ssh carrier directly to install
and start the driver, after which every kit act is carried by that driver over TLS with an Ed25519
envelope, an Ed25519 body signature and a blake3 digest. Paths are resolved on the machine at run
time (`$HOME`), so no absolute machine path is written into this repository.

    python runlogs/driver/bootstrap_driver.py
"""
from __future__ import annotations

import base64
import json
import shlex
import subprocess
import sys

DISTRO = "Debian"
KEY = "/root/m0/id_ed25519"
HOST = "192.168.0.15"
UNIT = "popit-driver.service"
NIL = subprocess.DEVNULL


def ssh(remote: str, payload: bytes | None = None, timeout: int = 300) -> dict:
    # The remote command is quoted once for the WSL shell so its redirects run on the host.
    command = ("cd /root; PATH=/usr/bin:/bin /usr/bin/ssh -o BatchMode=yes "
               f"-o StrictHostKeyChecking=no -o ConnectTimeout=8 -i {KEY} root@{HOST} "
               f"{shlex.quote(remote)}")
    row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c", command],
                         input=payload, capture_output=True, timeout=timeout,
                         creationflags=0x08000000)
    return {"exit": row.returncode, "stdout": row.stdout.decode("utf-8", "replace"),
            "stderr": row.stderr.decode("utf-8", "replace")}


def put(path: str, text: str, mode: str = "644") -> dict:
    """Write a file on the host from base64, so no shell sees the content or its quoting."""
    blob = base64.b64encode(text.encode()).decode()
    return ssh(f"base64 -d > {shlex.quote(path)} && chmod {mode} {shlex.quote(path)}",
               payload=blob.encode())


def main() -> int:
    home = ssh("echo $HOME").get("stdout", "").strip()
    user_home = ssh("getent passwd alacrity | cut -d: -f6").get("stdout", "").strip()
    if not user_home:
        print(json.dumps({"state": "refused", "refusal": "no-session-user"}))
        return 1
    root = f"{user_home}/popit-driver"
    steps: dict = {"home": user_home, "root": root}

    steps["venv"] = ssh(
        f"runuser -u alacrity -- bash -lc 'cd {root} && python3 -m venv .venv && "
        ".venv/bin/pip install -q blake3 && .venv/bin/python -c \"import blake3; print(\\\"blake3 ok\\\")\"'")

    wrapper = ("#!/bin/sh\n"
               f"exec {root}/.venv/bin/python {root}/runlogs/driver/call.py \"$@\"\n")
    steps["wrapper"] = put("/usr/local/bin/popit-call", wrapper, mode="755")
    unit = f"""[Unit]
Description=Popit CUA driver on the family's secure TLS surface (ed25519 + blake3)
After=network.target

[Service]
Type=simple
User=alacrity
WorkingDirectory={root}
Environment=POPIT_DRIVER_ROOTS={user_home}/civilian-restore:{user_home}/cua-devkit:{root}
Environment=POPIT_FAMILY_ROSTER={user_home}/civilian-restore/docs/family-projects.json
ExecStart={root}/.venv/bin/python {root}/runlogs/driver/secure_loop.py --serve --port 8790
Restart=always
RestartSec=3
NoNewPrivileges=yes
# No PrivateTmp: the driver must see the session's /tmp/.X11-unix/X0 and write the same /tmp the
# desktop uses, otherwise a capture lands in a shadow filesystem and reports the wrong screen.

[Install]
WantedBy=multi-user.target
"""
    steps["unit"] = put(f"/etc/systemd/system/{UNIT}", unit)
    # A rewritten unit only takes effect on restart; enabling an active unit changes nothing.
    steps["start"] = ssh(f"systemctl daemon-reload && systemctl enable {UNIT} && "
                         f"systemctl restart {UNIT} && sleep 4 && "
                         f"systemctl is-active {UNIT}; systemctl show -p PrivateTmp {UNIT}; "
                         f"ss -ltn | grep 8790; "
                         f"journalctl -u {UNIT} -n 4 --no-pager | cut -c1-160")

    steps["tools"] = ssh("popit-call tools.list '{}'")
    try:
        tools = json.loads(steps["tools"]["stdout"].strip().splitlines()[-1])
    except (ValueError, IndexError):
        tools = {}
    steps["tls"] = tools.get("tls")
    steps["tools_status"] = tools.get("status")
    steps["journal"] = ssh(f"tail -1 {root}/runlogs/driver/journal.jsonl").get("stdout", "").strip()
    ok = (steps["unit"]["exit"] == 0 and tools.get("status") == "ok"
          and bool(tools.get("tls")))
    print(json.dumps({"state": "held" if ok else "refused",
                      "driver": {"unit": UNIT, "listener": "https://127.0.0.1:8790",
                                 "cert": f"{root}/runlogs/toast/phone-cert.pem"},
                      "steps": {key: {"exit": value.get("exit"),
                                      "stdout": (value.get("stdout") or "")[-400:],
                                      "stderr": (value.get("stderr") or "")[-200:]}
                                for key, value in steps.items() if isinstance(value, dict)},
                      "answer": {"tls": tools.get("tls"), "task_id": tools.get("task_id"),
                                 "caller_fingerprint": tools.get("caller_fingerprint"),
                                 "call_digest": tools.get("call_digest"),
                                 "tools": list((tools.get("result") or {}).get("tools") or {})},
                      "journal_row": steps["journal"][:400]}, indent=2)[:4000])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
