"""Record the kit transport fix, the Mongo restoration, and the host-vs-WSL discrimination.

    python runlogs/driver/record_kit_transport_and_mongo.py
"""
from __future__ import annotations

import json
import pathlib

THEIRS = pathlib.Path("F:/Documents/popit-shell/runlogs/cua-devkit")
OURS = pathlib.Path(__file__).resolve().parents[2] / "logs" / "authority"
SCHEMA = "civilian-restore.authority-row/1"

TRANSPORT = {
    "schema": SCHEMA,
    "at": "2026-11-30T10:09:30Z",
    "kind": "fix",
    "code": "devkit-transport-reaches-the-machine",
    "owner": "owner",
    "verbatim": ("Fix the devkit's transport and then use the devkit itself to probe the Debian "
                 "machine's screen"),
    "was": ("`Debian._exec` ran `wsl.exe -d Debian -e sh -lc <cmd>`, which executes inside the WSL "
            "distro; every probe reported DESKTOP-1PSLSA3 / virt wsl / 1920x1080 Xwayland while the "
            "module docstring claimed the machine"),
    "now": ("`Debian._exec` calls `debian_view._ssh` — the repo's existing carrier (`wsl.exe -d "
            "Debian` holding an `ssh -i <key> root@<host>`), the same path every other popit-shell "
            "tool uses — with the command quoted once for the host's shell"),
    "refusals_added": ["probe-reached-wsl-not-debian (transport() and probe(), on virt wsl/docker/"
                       "lxc/podman or /mnt/wslg present)",
                       "fixture-store-not-active", "host-display-absent", "axis-not-answering"],
    "capture_added": ("`Debian.capture(ticket)` runs `import -window root` as the session user with "
                      "its own cookie, reads the PNG back over the same transport, writes it under "
                      "`runlogs/cua-devkit/kit-screen.png` and returns ticket, bytes and sha256"),
    "gate_kept": ("`run()` and `capture()` still refuse `debian-act-not-ticketed` without a ticket "
                  "id; every act is carried with its ticket and lands as an Axis receipt"),
    "caveat": ("the ssh target is `debian_view.HOST` resolved from the WSL distro `Debian` with the "
               "pinned host key; if the distro or host moves, `transport()` reports "
               "`debian-host-unreachable` and refuses, it does not fall back to the distro"),
}

MONGO = {
    "schema": SCHEMA,
    "at": "2026-11-30T10:09:30Z",
    "kind": "fix",
    "code": "mongo-and-store-restored-on-the-machine",
    "owner": "owner",
    "verbatim": ("the mission planner nor you are authorized to descope essential components of the "
                 "family like mongo for example"),
    "was": ("Mongo and the game store lived only in the WSL instance: no mongod package, no "
            "`/var/lib/mongodb`, no `/opt/secure-shell-game`, no `/opt/drill-venv` and an empty "
            "`/etc/secure-shell` on `cua-driver`. The sealed URIs could not be decrypted there "
            "(`Failed to determine local credential key`), so Mongo was an unreached component."),
    "now": ("mongodb-org-server 8.0.38 installed on the machine from the same repo line the distro "
            "used (repo.mongodb.org/debian bookworm/mongodb-org/8.0), the 373M dbpath and the "
            "`secure_shell` database migrated, `/etc/mongod.conf` kept as the family wrote it "
            "(authorization enabled, bindIp 127.0.0.1), `/opt/secure-shell-game` and "
            "`/opt/drill-venv` migrated, `secure-shell` system user created, "
            "`secure-shell-game-store.service` installed and active"),
    "credential": ("`systemd-creds setup` created the host key, both URIs re-sealed with "
                   "`--with-key=host`; the previous ciphertexts are dead on both sides, so the "
                   "`secure_shell` password was rotated (users kept: `root_admin`, `secure_shell`)"),
    "evidence": {"store": "active, status `held`, 15s cadence",
                 "mongo_block": "counts/database/indexes/ping present in game-store-status.json",
                 "status_rows": 7303,
                 "axis_receipt": "sha256:93a29f139eec17588d2fc8ccb587e80e85fd3941e3fa7746a347fe3002b2e02d"},
    "wsl": "secure-shell-axis, secure-shell-game-store and mongod stopped and disabled in the distro",
}

DISCRIMINATION = {
    "schema": SCHEMA,
    "at": "2026-11-30T10:09:30Z",
    "kind": "receipt",
    "code": "kit-probe-reports-the-machine-not-wsl",
    "owner": "owner",
    "ruling": ("One clean invocation of `runlogs/driver/kit_screen_probe.py` through the kit: "
               "transport `cua-driver` / virt `none`; probe `held` with `:0`, 1024x768, store and "
               "axis active, axis-http 200, no refusals; unticketed `run()` and `capture()` both "
               "refused `debian-act-not-ticketed`; ticket `desktop-cua-node:ticket:20` carried the "
               "capture, which wrote a 393122-byte 1024x768 PNG and returned an Axis receipt in "
               "`secure-shell.axis-receipt/1` shape."),
    "act": {"ticket": "desktop-cua-node:ticket:20", "driver": "desktop-cua-node",
            "action": "command.run", "receipt_schema": "secure-shell.axis-receipt/1"},
    "capture": {"path": "popit-shell/runlogs/cua-devkit/kit-screen.png",
                "copy": "civilian-restore/runlogs/driver/kit-screen.png",
                "bytes": 393122,
                "sha256": "b6e07ad2918451709e469c34b909117440840a8e046af236c11724b26e15de26",
                "identify": "PNG 1024x768 8-bit sRGB"},
    "wsl_path_no_longer_reported": {"hostname": "DESKTOP-1PSLSA3", "virt": "wsl",
                                    "resolution": "1920x1080 Xwayland (X_GetImage BadMatch)"},
}


def main() -> int:
    rows = (("2026-11-30-devkit-transport-reaches-the-machine.jsonl", TRANSPORT),
            ("2026-11-30-mongo-and-store-restored-on-the-machine.jsonl", MONGO),
            ("2026-11-30-kit-probe-reports-the-machine.jsonl", DISCRIMINATION))
    OURS.mkdir(parents=True, exist_ok=True)
    THEIRS.mkdir(parents=True, exist_ok=True)
    for name, row in rows:
        for folder in (OURS, THEIRS):
            path = folder / name
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            print("wrote", path.as_posix())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
