"""Perform one act on the Debian host through the WSL transport, from Windows.

Every desk act and every Axis act on the host rides this: the signed driver runs this script,
this script runs `wsl.exe -d Debian` and the ssh it carries, and the host does the work. Nothing
is stored in the WSL instance and no listener is opened on Windows.

    python host_act.py probe
    python host_act.py run "<command>"
    python host_act.py install-axis
"""
from __future__ import annotations

import io
import json
import pathlib
import shlex
import subprocess
import sys
import tarfile

DISTRO = "Debian"
HOST = "192.168.0.15"
KEY = "/root/m0/id_ed25519"
SOURCE = pathlib.Path("C:/Users/ala/Documents/secure-shell")
SHIP = ("server", "deploy", "tools", "AGENTS.md")


def ssh(remote: str, payload: bytes | None = None, timeout: int = 300) -> dict:
    """Run one command on the host; `payload` becomes its stdin (the tar stream)."""
    command = ("cd /root; PATH=/usr/local/bin:/usr/bin:/bin /usr/bin/ssh -o BatchMode=yes "
               f"-o StrictHostKeyChecking=no -o ConnectTimeout=8 -i {KEY} root@{HOST} "
               f"{shlex.quote(remote)}")
    row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c", command],
                         input=payload, capture_output=True, timeout=timeout,
                         creationflags=0x08000000)
    return {"exit": row.returncode,
            "stdout": row.stdout.decode("utf-8", "replace")[-3000:],
            "stderr": row.stderr.decode("utf-8", "replace")[-1500:]}


def tarball() -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name in SHIP:
            path = SOURCE / name
            if path.exists():
                archive.add(path, arcname=name)
    return buffer.getvalue()


def install_axis() -> dict:
    """Ship the owning project's checkout, then run that checkout's own Debian installer.

    Two sessions: the first carries the tar on stdin (a shell reading `bash -s` cannot also read
    an archive from the same stream), the second runs the installer and reads the Axis back.
    """
    shipped = ssh("rm -rf /root/secure-shell; mkdir -p /root/secure-shell; "
                  "tar xzf - -C /root/secure-shell; ls /root/secure-shell",
                  tarball(), timeout=300)
    if shipped.get("exit") != 0:
        return {"exit": shipped.get("exit"), "stage": "ship", **shipped}
    installed = ssh(
        "cd /root/secure-shell && sh deploy/install-debian.sh; rc=$?; "
        "systemctl is-active secure-shell-axis.service; "
        "curl -s -m 6 http://127.0.0.1:8787/api/axis/state | head -c 600; exit $rc",
        None, timeout=600)
    return {"exit": installed.get("exit"), "ship": shipped.get("stdout", "")[-400:],
            "install": installed.get("stdout", "")[-3000:],
            "stderr": installed.get("stderr", "")[-1200:]}


POPIT = pathlib.Path("F:/Documents/popit-shell")
POPIT_FILES = ("posix_port.py", "axis_bridge.py", "bridge.py", "debian_view.py",
               "debian_window.py", "calls.py", "envelope.py", "watchdog.py", "voice.py",
               "cua.py")


def popit_tarball() -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name in sorted(POPIT.iterdir()):
            if name.name in {"runlogs", "artifacts", "data", ".git", ".venv", "__pycache__"}:
                continue
            archive.add(name, arcname=name)
    return buffer.getvalue()


def desk_acts() -> dict:
    """Re-perform the desk's installation acts on the host, one stage per call."""
    stage = sys.argv[2] if len(sys.argv) > 2 else "tree"
    if stage == "tree":
        shipped = ssh("mkdir -p /srv/popit-shell && tar xzf - -C /srv/popit-shell && "
                      "chown -R alacrity:alacrity /srv/popit-shell && du -sh /srv/popit-shell",
                      popit_tarball(), timeout=420)
        return {"stage": "tree", **shipped}
    if stage == "deps":
        return {"stage": "deps", **ssh(
            "/srv/popit-shell/.venv/bin/pip install -q blake3 pillow PySide6 2>&1 | tail -2; "
            "/srv/popit-shell/.venv/bin/python -c 'import blake3, PIL, PySide6; "
            "print(\"deps\", blake3.blake3(b\"x\").hexdigest()[:8], PySide6.__version__)'",
            None, timeout=900)}
    if stage == "edits":
        payload = io.BytesIO()
        with tarfile.open(fileobj=payload, mode="w:gz") as archive:
            for name in POPIT_FILES:
                archive.add(POPIT / name, arcname=name)
        shipped = ssh("tar xzf - -C /srv/popit-shell && chown alacrity:alacrity "
                      "/srv/popit-shell/*.py && ls -l /srv/popit-shell/posix_port.py",
                      payload.getvalue(), timeout=240)
        return {"stage": "edits", **shipped}
    if stage == "unit":
        unit = pathlib.Path("F:/Documents/civilian-restore/runlogs/driver/popit-desk.service")
        result = ssh("systemctl stop popit-desk 2>/dev/null; true", None, timeout=120)
        del result
        shipped = ssh("cat > /etc/systemd/system/popit-desk.service && systemctl "
                      "daemon-reload && systemctl enable --now popit-desk && sleep 8 && "
                      "systemctl is-active popit-desk && "
                      "curl -s -m 8 -o /dev/null -w 'http=%{http_code}' "
                      "http://127.0.0.1:5207/api/toast", unit.read_bytes(), timeout=300)
        return {"stage": "unit", **shipped}
    raise SystemExit(f"unknown desk stage {stage}")


def roundtrip() -> dict:
    """One round trip that starts on the Debian machine and reaches Windows through WSL.

    The ssh runs inside the WSL instance and opens a remote forward on the Debian host; the
    command executed on the Debian host then reads its own loopback, which is the Windows
    listener. The bytes leave the Debian machine, cross the WSL channel, and land on Windows.
    """
    remote = ("curl -s -m 8 -w '\n%{http_code}' http://127.0.0.1:15209/phone.html")
    command = ("cd /root; PATH=/usr/bin:/bin /usr/bin/ssh -o BatchMode=yes -o ExitOnForwardFailure=yes "
               f"-R 15209:192.168.0.2:5209 -i {KEY} root@{HOST} {shlex.quote(remote)}")
    row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c", command],
                         capture_output=True, timeout=120, creationflags=0x08000000)
    return {"direction": "debian -> wsl channel -> windows:5209",
            "exit": row.returncode,
            "stdout": row.stdout.decode("utf-8", "replace")[-1200:],
            "stderr": row.stderr.decode("utf-8", "replace")[-600:]}


def main() -> int:
    stage = sys.argv[1] if len(sys.argv) > 1 else "probe"
    if stage == "desk":
        result = desk_acts()
        print(json.dumps({"stage": "desk", **result}))
        return 0 if result.get("exit") == 0 else 1
    if stage == "roundtrip":
        result = roundtrip()
        print(json.dumps(result))
        return 0 if result.get("exit") == 0 else 1
    if stage == "probe":
        result = ssh("hostname; node --version; systemctl is-active secure-shell-axis.service "
                     "2>/dev/null || true; curl -s -m 5 http://127.0.0.1:8787/api/axis/state "
                     "| head -c 300 || true", None, timeout=120)
    elif stage == "run":
        if len(sys.argv) < 3:
            raise SystemExit("run needs one command")
        result = ssh(sys.argv[2] + "\n", None, timeout=300)
    elif stage == "install-axis":
        result = install_axis()
    elif stage == "migrate-axis":
        # The WSL instance holds the Debian machine's own installation: the axis tree, its state
        # directory and the unit. Move it to the machine it belongs on instead of installing a
        # fresh bare copy over there.
        # One shell word list on the remote side: the local sh parses the pipeline, ssh carries the
        # tar on stdin, and the remote argument runs after the archive is on disk.
        pipe = ("tar czf - -C / opt/secure-shell var/lib/secure-shell "
                "etc/systemd/system/secure-shell-axis.service 2>/dev/null | "
                f"/usr/bin/ssh -o BatchMode=yes -o StrictHostKeyChecking=no -i {KEY} root@{HOST} "
                '"systemctl stop secure-shell-axis 2>/dev/null; mkdir -p /opt /var/lib; '
                'tar xzf - -C /; echo migrated; du -sh /opt/secure-shell /var/lib/secure-shell; '
                'ls /opt/secure-shell | head -6"')
        row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c", pipe],
                            capture_output=True, timeout=900, creationflags=0x08000000)
        result = {"exit": row.returncode,
                  "stdout": row.stdout.decode("utf-8", "replace")[-1500:],
                  "stderr": row.stderr.decode("utf-8", "replace")[-800:]}
    elif stage == "axis-on-host":
        node = ssh("command -v node; stat -c %U:%G /opt/secure-shell")["stdout"].splitlines()
        node_bin = node[0].strip() if node else "/usr/bin/node"
        result = ssh(
            "chown -R secure-shell:secure-shell /opt/secure-shell /var/lib/secure-shell; "
            f"sed -i 's|^ExecStart=.*|ExecStart={node_bin} server/axis-server.mjs|' "
            "/etc/systemd/system/secure-shell-axis.service; "
            "systemctl daemon-reload; systemctl enable --now secure-shell-axis; sleep 6; "
            "systemctl is-active secure-shell-axis; "
            "curl -s -m 6 http://127.0.0.1:8787/api/axis/state | head -c 1200",
            None, timeout=300)
    elif stage == "axis-quiet":
        # The WSL copy stops answering so it cannot stand in for the machine's own axis.
        row = subprocess.run(["wsl.exe", "-d", DISTRO, "-u", "root", "--", "sh", "-c",
                              "systemctl disable --now secure-shell-axis 2>&1 | tail -2; "
                              "systemctl is-active secure-shell-axis || true; "
                              "curl -s -m 3 -o /dev/null -w 'wsl-axis=%{http_code}' "
                              "http://127.0.0.1:8787/api/axis/state || true"],
                             capture_output=True, timeout=180, creationflags=0x08000000)
        result = {"exit": row.returncode,
                  "stdout": row.stdout.decode("utf-8", "replace")[-800:],
                  "stderr": row.stderr.decode("utf-8", "replace")[-400:]}
    elif stage == "xauth":
        result = ssh("ls -l /home/*/.Xauthority /root/.Xauthority 2>/dev/null; "
                     "ps -eo pid,user,args | grep -E 'Xorg|Xvfb|Xwayland|startx' | grep -v grep | head -4; "
                     "loginctl list-sessions --no-legend; "
                     "ls -l /run/user/1000/*Xwayland* 2>/dev/null; "
                     "ls /var/lib/lightdm* 2>/dev/null | head -4; "
                     "ps -eo user,args | grep -E 'lxqt-session|lxqt-panel|openbox|xfwm' | grep -v grep | head -3",
                     None, timeout=180)
    elif stage == "screen":
        # :0 is the owner's Xorg session, started by startx with its own auth file; the capture runs
        # as that user with that cookie rather than as root without one.
        result = ssh("hostname; systemd-detect-virt 2>/dev/null; "
                     "runuser -u alacrity -- env DISPLAY=:0 "
                     "XAUTHORITY=/home/alacrity/.Xauthority xdpyinfo 2>/dev/null "
                     "| grep -E 'dimensions' | head -2; "
                     "runuser -u alacrity -- env DISPLAY=:0 "
                     "XAUTHORITY=/home/alacrity/.Xauthority import -window root /tmp/host-screen.png; "
                     "echo import-rc=$?; identify /tmp/host-screen.png 2>&1 | head -2; "
                     "sha256sum /tmp/host-screen.png 2>/dev/null; chmod 644 /tmp/host-screen.png",
                     None, timeout=180)
    elif stage == "desk-read":
        result = ssh("curl -sS -m 8 -w '\\n%{http_code}' http://127.0.0.1:5207/api/toast; "
                     "echo; curl -sS -m 8 http://127.0.0.1:5207/api/toast/apps | head -c 500")
    elif stage == "stop-axis":
        # Withdrawal of an installation this session made: the unit is stopped and disabled, the
        # tree stays where it is so nothing is destroyed, and the listener is proved gone.
        result = ssh("systemctl disable --now secure-shell-axis.service 2>&1 | tail -2; "
                     "sleep 2; systemctl is-active secure-shell-axis.service || true; "
                     "ss -ltn | grep 8787 || echo no-8787-on-host; "
                     "ls -d /opt/secure-shell /var/lib/secure-shell 2>/dev/null")
    elif stage == "axis-state":
        result = ssh("systemctl is-enabled secure-shell-axis.service 2>/dev/null || true; "
                     "systemctl is-active secure-shell-axis.service || true; "
                     "ss -ltn | grep 8787 || echo no-8787-on-host")
    else:
        raise SystemExit(f"unknown stage {stage}")
    print(json.dumps({"stage": stage, **result}))
    return 0 if result.get("exit") == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
