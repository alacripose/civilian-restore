"""The ssh carrier to the Debian machine, as a module: transport only, never an act surface.

Acts are carried by the signed TLS driver (`popit-call` -> `secure_loop.py`). This module exists so
bootstrap and launcher steps can start a process on the machine (staging a file, starting a unit,
running a script that then talks to the driver) without pretending those steps are family acts.

    from carrier import ssh, run_as, put
    ssh("systemctl is-active popit-driver")
    run_as("alacrity", "cd ~/civilian-restore && ./run.sh")
"""
from __future__ import annotations

import base64
import shlex
import subprocess

DISTRO = "Debian"
KEY = "/root/m0/id_ed25519"
HOST = "192.168.0.15"


def ssh(remote: str, payload: bytes | None = None, timeout: int = 300) -> dict:
    """Run one command on the machine. The command is quoted once for the WSL shell."""
    script = ("cd /root; PATH=/usr/bin:/bin /usr/bin/ssh -o BatchMode=yes "
              f"-o StrictHostKeyChecking=no -o ConnectTimeout=8 -i {KEY} root@{HOST} "
              f"{shlex.quote(remote)}")
    row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c", script],
                         input=payload, capture_output=True, timeout=timeout,
                         creationflags=0x08000000)
    return {"exit": row.returncode, "stdout": row.stdout.decode("utf-8", "replace"),
            "stderr": row.stderr.decode("utf-8", "replace")}


def put(path: str, text: str, mode: str = "644") -> dict:
    """Write a file on the machine from base64, so no shell sees its content or quoting."""
    blob = base64.b64encode(text.encode()).decode()
    return ssh(f"base64 -d > {shlex.quote(path)} && chmod {mode} {shlex.quote(path)}",
               payload=blob.encode())


def run_as(user: str, command: str, timeout: int = 600) -> dict:
    """Run a launcher command as a session user; acts inside it still go through the driver."""
    return ssh(f"runuser -u {user} -- bash -lc {shlex.quote(command)}", timeout=timeout)
