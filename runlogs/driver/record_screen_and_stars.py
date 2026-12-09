"""Record what the devkit actually measured, the machine's real screen, and the star census.

    python runlogs/driver/record_screen_and_stars.py
"""
from __future__ import annotations

import json
import pathlib

ROWS = pathlib.Path(__file__).resolve().parents[2] / "logs" / "authority"
SCHEMA = "civilian-restore.authority-row/1"

KIT_WSL = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:53:30Z",
    "kind": "collision",
    "code": "kit-debian-transport-runs-in-wsl",
    "owner": "owner",
    "verbatim": "this does not authorize you to descope from the dev kit which will need to run on the debian machine. use the dev kit to probe the debian machines screen",
    "ruling": (
        "`tools/cua_devkit/debian.py` reaches its subject with `wsl.exe -d Debian -e sh -lc`, which "
        "executes inside the WSL distro on the desktop, not on the physical Debian machine. Its "
        "docstring says the opposite. Every `Debian().probe()`/`run()` measurement therefore "
        "measured the WSL instance: hostname DESKTOP-1PSLSA3, `systemd-detect-virt` = wsl, "
        "/mnt/wslg present, 1920x1080 Xwayland, /opt/secure-shell and /var/lib/secure-shell in the "
        "distro's own filesystem. That is `wsl-stands-in-for-debian` inside the kit itself."
    ),
    "evidence": {
        "ticket": "desktop-cua-node:ticket:12",
        "hostname": "DESKTOP-1PSLSA3",
        "virt": "wsl",
        "addresses": ["127.0.0.1", "10.255.255.254", "172.25.68.56"],
        "wslg": "/mnt/wslg",
        "display": "X0 socket inside the distro, 1920x1080, xwd BadMatch on root (Xwayland)",
    },
    "needed_fix": ("`Debian._exec` must ssh to the host the family resolves (the same path every "
                   "other project uses), or the kit must refuse when the distro is not the target"),
    "not_authorized_here": "editing popit-shell's devkit without its own ticket",
}

SCREEN = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:53:30Z",
    "kind": "receipt",
    "code": "debian-screen-probed",
    "owner": "owner",
    "ruling": (
        "The Debian machine's own screen was captured through the signed driver: host `cua-driver`, "
        "`systemd-detect-virt` = none, Xorg :0 at 1024x768 started by `startx` with "
        "`-auth /tmp/serverauth.tt9JFXzKmG`. The capture runs as the session user with its own "
        "cookie (`/home/alacrity/.Xauthority`); root without a cookie is refused by X itself."
    ),
    "act": {"task_id": "task-1494", "tool": "shell.exec", "tls": True,
            "result": "import-rc=0, PNG 1024x768, 391441 B"},
    "artifact": {"path": "runlogs/driver/host-screen.png",
                 "sha256": "3beb27fe8c032126cdf877c57222089e0a60031871cb869bfe6dff5215d5641f"},
    "shows": "the Debian desktop in Freebuff Code mode, 09:53, the civilian star census message",
    "transport_note": ("the bytes were read back over the same ssh transport after the act; the act "
                       "itself is the signed driver call"),
}

STARS = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:53:30Z",
    "kind": "correction",
    "code": "star-census-not-the-axis-contract",
    "owner": "owner",
    "verbatim": "no, we increased the civilian star system earlier in today’s session",
    "ruling": (
        "Two different star surfaces were being conflated. The Axis serves its own contract "
        "(`/api/axis/stars`: secure-shell.axis-stars/1, starCount 6, axisCount 9, six ids: "
        "presence, craft, evidence, standing, conduct, continuity). Today's increased civilian star "
        "system is the census in `civilian-restore/probes/family_project_audit.py` — `star_profile()` "
        "gives one row per star-bearing civilian feature and `star_union()` adds every project's "
        "stars with provenance instead of collapsing them. The machine's own screen carries the "
        "generated section: 8 features across 3 projects, stars by declared count 1:3, 3:1, 6:3."
    ),
    "withdrawn": ("the claim that the migrated Axis carries the star-per-civilians feature; it "
                  "carries its own 6/9 contract, and the census is a civilian-restore instrument"),
}


def main() -> int:
    ROWS.mkdir(parents=True, exist_ok=True)
    for name, row in (("2026-11-30-kit-transport-runs-in-wsl.jsonl", KIT_WSL),
                      ("2026-11-30-debian-screen-probed.jsonl", SCREEN),
                      ("2026-11-30-star-census-not-axis-contract.jsonl", STARS)):
        path = ROWS / name
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
