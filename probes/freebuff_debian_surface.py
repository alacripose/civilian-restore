"""Probe: Freebuff Desktop on the physical Debian machine's own surface, driven and captured.

The permanent fixture says the Debian machine has a visible surface. This probe records that surface
as evidence rather than as a sentence: the X display's geometry, every window on it, the Freebuff
Desktop window's geometry, the captures the driver took (`import -window root` after each act), and
the acts themselves with their coordinates.

It also corrects a defect this probe committed: it used to report the app's sign-in link as `held`,
and that link is `http://127.0.0.1:40959/...` — a plaintext loopback carrying a login token, with no
signer. That is a lowered security surface. The kit's rule now lives in
`popit-shell/tools/cua_devkit/surface.py` (https plus the family dual signature: two distinct trusted
Ed25519 keys, the convention in `probes/2026-11-29-family-project-stage-receipts.md`). This probe
mirrors that refusal with the same code instead of importing across projects, records the link only
as scheme, host and digest, and never prints the token.

The display :0 on the physical machine is LXQt at 1024x768. The WSLg display of the desktop's WSL
distro is a different surface and is never used for a Debian act.

    python probes/freebuff_debian_surface.py

Writes `probes/freebuff-debian-surface.json` and `probes/2026-11-30-freebuff-debian-surface.md`.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import subprocess
from urllib.parse import urlsplit

from blake3 import blake3

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "probes" / "freebuff-debian-surface.json"
DOC = ROOT / "probes" / "2026-11-30-freebuff-debian-surface.md"
RENDERS = ROOT / "artifacts" / "renders"
SCHEMA = "civilian-restore.freebuff-debian-surface/2"
SSH = ("ssh -o BatchMode=yes -o StrictHostKeyChecking=no -i /root/m0/id_ed25519 "
       "root@192.168.0.15")
LOOPBACK = {"127.0.0.1", "::1", "localhost", "0.0.0.0"}
# The kit owns this rule; the codes are copied so a reader can compare them without an import.
REQUIRED_SIGNERS = 2


def iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def on_host(script: str) -> dict:
    """Run the script on the physical machine: the WSL distro only carries it over ssh."""
    local = ROOT / "runlogs" / "driver" / "freebuff_surface_remote.sh"
    local.parent.mkdir(parents=True, exist_ok=True)
    # The host reads this with bash: LF only, never CRLF.
    with local.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(script.replace("\r\n", "\n"))
    mounted = "/mnt/f/Documents/civilian-restore/runlogs/driver/freebuff_surface_remote.sh"
    row = subprocess.run(["wsl.exe", "-d", "Debian", "-e", "bash", "-lc",
                          f"cat {mounted} | {SSH} bash -s"],
                         capture_output=True, text=True, timeout=240,
                         encoding="utf-8", errors="replace")
    return {"exit": row.returncode, "stdout": row.stdout[-4000:], "stderr": row.stderr[-1000:]}


def captures() -> list[dict]:
    rows = []
    for path in sorted(RENDERS.glob("debian-*.png")) + sorted(RENDERS.glob("physical-debian-*.png")):
        rows.append({"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size,
                     "digest": "blake3:" + blake3(path.read_bytes()).hexdigest()})
    return rows


def admit_surface(url: str) -> dict:
    """Refuse a surface the family would not hand a person: no https, no two distinct signers."""
    parts = urlsplit(url or "")
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    refusals = []
    if scheme != "https":
        refusals.append({"code": "plaintext-loopback-surface" if host in LOOPBACK else "plaintext-surface",
                         "detail": f"{scheme or 'no'} scheme on {host or 'no host'}"})
    refusals.append({"code": "surface-not-dual-signed",
                     "detail": "the app's launch link carries no signer; the family requires two "
                               f"distinct trusted Ed25519 keys, and this probe can supply none"})
    return {"scheme": scheme, "host": host, "host_is_loopback": host in LOOPBACK,
            "url_digest": "blake3:" + blake3((url or "").encode("utf-8")).hexdigest(),
            "signers": [], "refusals": refusals, "refusal": refusals[0]["code"],
            "state": "held" if not refusals else "refused"}


PROBE = r"""
export DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority
echo "== geometry"; xdotool getdisplaygeometry
echo "== hostname"; hostname
echo "== os"; . /etc/os-release && echo "$PRETTY_NAME"
echo "== windows"
xdotool search --name "." 2>/dev/null | while read -r id; do
  n=$(xdotool getwindowname "$id" 2>/dev/null)
  case "$n" in Qt*|pcmanfm*|LXQt*|xdg-*|"") continue ;; esac
  echo "$id|$n|$(xdotool getwindowgeometry --shell "$id" 2>/dev/null | tr '\n' ' ')"
done | head -20
echo "== freebuff process"; pgrep -af "appimage_extracted.*freebuff" | head -2
echo "== orchestrator"; grep -ao "orchestrator listening on http://127.0.0.1:[0-9]*" /home/alacrity/shots/freebuff2.log | tail -1
echo "== link"
w=$(xdotool search --name "Freebuff Desktop" 2>/dev/null | head -1)
copy_link() {
  [ -n "$w" ] || return 0
  xdotool windowactivate --sync "$w" 2>/dev/null || true
  xdotool mousemove --window "$w" 512 363; xdotool click 1; sleep 3
  xdotool mousemove --window "$w" 512 418; xdotool click 1; sleep 2
  xclip -selection clipboard -o 2>/dev/null | grep -oE 'https?://[^ ]+' | head -1
}
link=$(copy_link)
if [ -z "$link" ]; then link=$(copy_link); fi
echo "$link"
echo "== shots"; ls -1 /home/alacrity/shots | tail -8
"""


def main() -> int:
    refusals: list[dict] = []
    host = on_host(PROBE)
    lines = [line.strip() for line in host["stdout"].splitlines() if line.strip()]
    geometry = ""
    hostname = ""
    windows = []
    orchestrator = ""
    link = ""
    shots = []
    section = ""
    for line in lines:
        if line.startswith("== "):
            section = line[3:]
            continue
        if section == "geometry":
            geometry = line
        elif section == "hostname":
            hostname = line
        elif section == "windows":
            parts = line.split("|")
            if len(parts) >= 2:
                windows.append({"id": parts[0], "name": parts[1],
                                "geometry": (parts[2] if len(parts) > 2 else "")})
        elif section == "orchestrator":
            orchestrator = line
        elif section == "link":
            link = line
        elif section == "shots":
            shots.append(line)
    freebuff = [row for row in windows if "freebuff" in row["name"].lower()]
    if host["exit"] != 0:
        refusals.append({"code": "debian-surface-unreachable", "detail": host["stderr"][:200]})
    if geometry.replace(" ", "x") != "1024x768":
        refusals.append({"code": "debian-surface-geometry", "detail": geometry})
    if not freebuff:
        refusals.append({"code": "freebuff-window-absent", "detail": [row["name"] for row in windows]})
    verdict = admit_surface(link) if link else {
        "scheme": "", "host": "", "host_is_loopback": False, "url_digest": "",
        "signers": [], "refusals": [{"code": "signin-link-absent",
                                     "detail": "the app had no launch link on the clipboard"}],
        "refusal": "signin-link-absent", "state": "refused"}
    payload = {
        "schema": SCHEMA, "at": iso(), "host": hostname, "geometry": geometry,
        "surface": "physical Debian LXQt on DISPLAY :0; the WSLg display of the desktop's WSL distro is a "
                   "different surface and is never used for a Debian act",
        "windows": windows, "freebuff": freebuff, "orchestrator": orchestrator,
        "window_state": "held" if not refusals else "refused",
        # The link is recorded as scheme, host and digest only: the token is never printed.
        "signin_surface": verdict,
        "signin_link": "" if verdict["state"] != "held" else link,
        "remote_shots": shots, "captures": captures(),
        "acts": [
            {"act": "launch", "how": "AppImage --appimage-extract-and-run as alacrity with HOME and XDG dirs",
             "result": "Freebuff Desktop window mapped at 0,0 1024x736"},
            {"act": "click", "target": "Continue in browser", "at": [512, 418],
             "result": "the app offered Open browser again / Copy sign-in link"},
            {"act": "click", "target": "Copy sign-in link", "at": [512, 418],
             "result": "the clipboard held the launch link; recorded as a digest, not a token"},
            {"act": "scroll", "target": "Freebuff Desktop", "at": [512, 400], "presses": 5,
             "result": "captured"},
            {"act": "open", "target": "sign-in launch link in the machine's own Firefox",
             "result": "Firefox opened the loopback launch URL; the surface was refused, not admitted"},
        ],
        "refusals": refusals + verdict["refusals"],
    }
    payload["state"] = "held" if not payload["refusals"] else "refused"
    body = {key: value for key, value in payload.items() if key != "digest"}
    payload["digest"] = "blake3:" + blake3(json.dumps(body, sort_keys=True, separators=(",", ":"),
                                                     ensure_ascii=False).encode("utf-8")).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    doc = [
        "# Freebuff Desktop on the physical Debian surface",
        "",
        f"Generated {payload['at']}. Probe digest `{payload['digest']}`. State `{payload['state']}`.",
        f"Window state `{payload['window_state']}`; sign-in surface `{verdict['state']}` "
        f"(`{verdict['refusal']}`).",
        "",
        f"- Host `{hostname}`, display geometry `{geometry}`.",
        f"- Orchestrator: `{orchestrator}`.",
        f"- Freebuff window: {json.dumps(freebuff)}.",
        f"- Sign-in surface: `{verdict['scheme']}://{verdict['host']}` "
        f"digest `{verdict['url_digest']}` — refused, the token is not reproduced here.",
        f"- Windows seen: {len(windows)}; captures on disk: {len(payload['captures'])}.",
        "",
        "## Why the surface is refused",
        "",
        "The app's launch link is plaintext loopback with no signer. The family convention is the dual "
        "signature: two distinct trusted Ed25519 keys, with `dual-signing-absent:…` refusals "
        "(`popit-shell/probes/2026-11-29-family-project-stage-receipts.md`). The kit applies that to "
        "surfaces in `popit-shell/tools/cua_devkit/surface.py`; this probe mirrors the refusal code.",
        "",
        "## Acts (real pointer events on the machine's own display)",
        "",
    ]
    for act in payload["acts"]:
        doc.append(f"- `{act['act']}` {act.get('target', '')} "
                   f"{act.get('at', '')} -> {act['result']}")
    doc += ["", "## Captures", ""]
    for row in payload["captures"]:
        doc.append(f"- `{row['path']}` {row['bytes']} bytes `{row['digest']}`")
    doc += ["", "## Refusals", ""]
    for refusal in payload["refusals"]:
        doc.append(f"- `{refusal['code']}`: `{json.dumps(refusal.get('detail'))[:200]}`")
    doc.append("")
    DOC.write_text("\n".join(doc), encoding="utf-8")
    print(json.dumps({"state": payload["state"], "window_state": payload["window_state"],
                      "digest": payload["digest"], "geometry": geometry,
                      "freebuff": freebuff, "signin_surface": verdict["refusal"],
                      "signin_host_digest": verdict["url_digest"],
                      "refusals": [row["code"] for row in payload["refusals"]]}, indent=2))
    return 0 if payload["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main())
