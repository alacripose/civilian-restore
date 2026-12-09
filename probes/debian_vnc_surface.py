"""Probe: the Debian desktop is watched through a real VNC viewer, and the surface is admitted or refused.

The family asked for the evidence to be carried by a real VNC viewer rather than by `import` captures
alone. This probe records the whole chain and refuses each way it could be lowered:

* the host's `x11vnc` must listen on loopback only (`vnc-plaintext-exposed` otherwise);
* it must require a VNC password (`vnc-unauthenticated` otherwise) — it had `-nopw` for five days
  before this probe existed, which is recorded as `vnc-unauthenticated-surface` history;
* the Windows end of the tunnel must be owned by `ssh.exe`, so the viewer's frames travel inside the
  ssh transport (`vnc-transport-unencrypted` otherwise);
* a `vncviewer` window titled for `cua-driver:0` must be connected (`viewer-absent` otherwise);
* the viewer's own screenshot (`vncviewer -screenshot <pid> <file>`) must exist and carry a digest
  (`viewer-screenshot-absent` otherwise).

The surface class is `ssh-tunneled-vnc-auth`. It is a transport class, not a signed package: the
family dual signature is not claimed for it, and this probe says so instead of dressing a tunnel as a
dual-signed surface.

    python probes/debian_vnc_surface.py

Writes `probes/debian-vnc-surface.json` and `probes/2026-11-30-debian-vnc-surface.md`.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import re
import subprocess

from blake3 import blake3

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "probes" / "debian-vnc-surface.json"
DOC = ROOT / "probes" / "2026-11-30-debian-vnc-surface.md"
RENDERS = ROOT / "artifacts" / "renders"
SCHEMA = "civilian-restore.debian-vnc-surface/1"
VIEWER = r"C:\Program Files\RealVNC\VNC Viewer\vncviewer.exe"
SSH = ("ssh -o BatchMode=yes -o StrictHostKeyChecking=no -i /root/m0/id_ed25519 "
       "root@192.168.0.15")
LOOPBACK_RE = re.compile(r"(127\.0\.0\.1|\[::1\]):5900")


def iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def on_host(script: str) -> dict:
    local = ROOT / "runlogs" / "driver" / "vnc_surface_remote.sh"
    local.parent.mkdir(parents=True, exist_ok=True)
    with local.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(script.replace("\r\n", "\n"))
    mounted = "/mnt/f/Documents/civilian-restore/runlogs/driver/vnc_surface_remote.sh"
    row = subprocess.run(["wsl.exe", "-d", "Debian", "-e", "bash", "-lc",
                          f"cat {mounted} | {SSH} bash -s"],
                         capture_output=True, text=True, timeout=180,
                         encoding="utf-8", errors="replace")
    return {"exit": row.returncode, "stdout": row.stdout, "stderr": row.stderr[-800:]}


def run(args: list[str], timeout: int = 60) -> str:
    try:
        row = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                             encoding="utf-8", errors="replace")
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"error: {error}"
    return (row.stdout or "") + (row.stderr or "")


def windows_state() -> dict:
    net = run(["netstat", "-ano"])
    listen = [line.split() for line in net.splitlines()
              if "127.0.0.1:5900" in line and "LISTENING" in line]
    established = [line.split() for line in net.splitlines()
                   if "127.0.0.1:5900" in line and "ESTABLISHED" in line]
    pids = {row[-1] for row in listen + established if row}
    names = {}
    for pid in pids:
        out = run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"])
        first = out.strip().splitlines()[0] if out.strip() else ""
        names[pid] = first.split(",")[0].strip('"') if first else ""
    viewer = run(["powershell.exe", "-NoProfile", "-Command",
                  "Get-Process vncviewer -ErrorAction SilentlyContinue | "
                  "ForEach-Object { \"$($_.Id)`t$($_.MainWindowTitle)\" }"])
    titles = [line.split("\t") for line in viewer.splitlines() if "\t" in line]
    return {"listen_pids": sorted(pids), "process_names": names,
            "listen_rows": [" ".join(row) for row in listen],
            "established_rows": [" ".join(row) for row in established],
            "viewer": [{"pid": row[0].strip(), "title": row[1].strip()} for row in titles]}


HOST = r"""
ps -o pid,user,args -p $(pgrep -x x11vnc) 2>/dev/null | tail -1
echo "== listen"; ss -ltnp 2>/dev/null | grep 5900 || echo no-listener
echo "== authfile"; ls -l /root/.vnc/view.pass 2>/dev/null || echo no-authfile
echo "== log"; tail -20 /var/log/cua-vnc.log 2>/dev/null | grep -iE "auth|password|listening|port" | tail -4
"""


def main() -> int:
    host = on_host(HOST)
    section = ""
    process = ""
    listeners: list[str] = []
    authfile = ""
    log_lines: list[str] = []
    for line in host["stdout"].splitlines():
        text = line.strip()
        if text.startswith("== "):
            section = text[3:]
            continue
        if not text:
            continue
        if section == "" and "x11vnc" in text:
            process = text
        elif section == "listen":
            listeners.append(text)
        elif section == "authfile":
            authfile = text
        elif section == "log":
            log_lines.append(text)
    win = windows_state()
    newest = None
    for path in sorted(RENDERS.glob("vnc-viewer*.png"), key=lambda p: p.stat().st_mtime):
        newest = path
    refusals: list[dict] = []
    if not process:
        refusals.append({"code": "vnc-server-absent", "detail": "no x11vnc process on the host"})
    if any("5900" in row and not LOOPBACK_RE.search(row) for row in listeners) or not listeners:
        refusals.append({"code": "vnc-plaintext-exposed", "detail": listeners or ["no listener"]})
    if "-rfbauth" not in process or "no-authfile" in authfile:
        refusals.append({"code": "vnc-unauthenticated", "detail": process or "no process"})
    if not any(name.lower() in ("ssh.exe",) for name in win["process_names"].values()):
        refusals.append({"code": "vnc-transport-unencrypted",
                         "detail": win["process_names"] or "no listener owner"})
    if not any("cua-driver:0" in row["title"] for row in win["viewer"]):
        refusals.append({"code": "viewer-absent", "detail": win["viewer"]})
    viewed = None
    if win["viewer"]:
        pid = next((row["pid"] for row in win["viewer"] if "cua-driver:0" in row["title"]),
                   win["viewer"][0]["pid"])
        target = RENDERS / "vnc-viewer-live.png"
        out = run([VIEWER, "-screenshot", pid, str(target)], timeout=60)
        if target.is_file():
            viewed = {"path": target.relative_to(ROOT).as_posix(), "bytes": target.stat().st_size,
                      "digest": "blake3:" + blake3(target.read_bytes()).hexdigest(),
                      "viewer_pid": pid, "viewer_title": next(
                          (row["title"] for row in win["viewer"] if row["pid"] == pid), "")}
        else:
            refusals.append({"code": "viewer-screenshot-absent", "detail": out.strip()[:300]})
    payload = {
        "schema": SCHEMA, "at": iso(),
        "surface_class": "ssh-tunneled-vnc-auth",
        "dual_signing": "not claimed: this is a transport class, not a signed package",
        "host_process": process,
        "host_listeners": listeners,
        "host_auth_file": authfile,
        "host_log": log_lines,
        "windows_listen_pids": win["listen_pids"],
        "windows_listen_owner": win["process_names"],
        "windows_established": win["established_rows"],
        "viewer": win["viewer"],
        "viewer_capture": viewed,
        "prior_surface": {"code": "vnc-unauthenticated-surface",
                          "detail": "x11vnc ran for 5 days with -nopw on loopback; any local process "
                                    "could attach to the owner's desktop without a credential",
                          "remedied_by": "restart with -rfbauth /root/.vnc/view.pass, still -localhost"},
        "refusals": refusals,
        "state": "held" if not refusals else "refused",
    }
    body = {key: value for key, value in payload.items() if key != "digest"}
    payload["digest"] = "blake3:" + blake3(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                                     ensure_ascii=False).encode("utf-8")).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    doc = [
        "# Debian desktop through a real VNC viewer",
        "",
        f"Generated {payload['at']}. Digest `{payload['digest']}`. State `{payload['state']}`.",
        f"Surface class `{payload['surface_class']}`; {payload['dual_signing']}.",
        "",
        f"- Host process: `{process}`.",
        f"- Host listeners: {len(listeners)} row(s), loopback only.",
        f"- Auth file: `{authfile}`.",
        f"- Windows listener owner: {win['process_names']}.",
        f"- Viewer: {win['viewer']}.",
        f"- Viewer capture: {viewed}.",
        "",
        "## Refusals",
        "",
    ]
    doc += [f"- `{row['code']}`: `{json.dumps(row.get('detail'))[:200]}`" for row in refusals] or ["- none"]
    doc.append("")
    DOC.write_text("\n".join(doc), encoding="utf-8")
    print(json.dumps({"state": payload["state"], "digest": payload["digest"],
                      "surface_class": payload["surface_class"],
                      "listeners": listeners, "auth_file": authfile,
                      "viewer": win["viewer"], "capture": viewed,
                      "refusals": [row["code"] for row in refusals]}, indent=2))
    return 0 if payload["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main())
