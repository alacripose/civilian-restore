"""Record the collision the owner named, the signed TLS driver on the machine, and the local kit.

    python runlogs/driver/record_signed_driver_and_workspace.py
"""
from __future__ import annotations

import json
import pathlib

OURS = pathlib.Path(__file__).resolve().parents[2] / "logs" / "authority"
THEIRS = pathlib.Path("F:/Documents/popit-shell/runlogs/cua-devkit")
SCHEMA = "civilian-restore.authority-row/1"

COLLISION = {
    "schema": SCHEMA,
    "at": "2026-11-30T10:32:00Z",
    "kind": "collision",
    "code": "plain-http-and-bare-process-acts",
    "owner": "owner",
    "verbatim": "again why are you descoping dual signed blake3 and ed over https and tls",
    "observed": ("The kit's local mode ran acts as a bare `subprocess` on the machine, the Axis "
                 "tickets and status reads went over plain `http://127.0.0.1:8787`, and captures "
                 "were reported as carried acts. None of those acts had an Ed25519 envelope, an "
                 "Ed25519 body signature or a blake3 digest, and none rode TLS, so they were not "
                 "the family's carrying surface."),
    "withdrawn": ("every 'held' act result produced by the plain-http/local-subprocess path in this "
                  "session is withdrawn as authoritative; the acts were re-run through the signed "
                  "TLS driver and those results are the evidence"),
    "fix": ("`tools/cua_devkit/debian.py` no longer executes anything itself: `_shell`/`_driver` "
            "call `popit-call`, which posts a `popit.call-envelope/1` envelope, an Ed25519 body "
            "signature and a blake3 call digest over TLS to `secure_loop.py`"),
}

DRIVER = {
    "schema": SCHEMA,
    "at": "2026-11-30T10:32:00Z",
    "kind": "fix",
    "code": "signed-tls-driver-on-the-machine",
    "owner": "owner",
    "now": ("`popit-driver.service` runs `secure_loop.py` on the Debian machine at "
            "`https://127.0.0.1:8790` with the family certificate. A call is admitted only with a "
            "trusted Ed25519 envelope (fresh nonce, `envelope.admit`), an Ed25519 signature over the "
            "canonical call body and a matching blake3 digest, all re-computed by the driver; every "
            "call lands one journal row with caller fingerprint, args digest, call digest and "
            "result digest. `/usr/local/bin/popit-call` is the single client both the desktop and "
            "the machine use."),
    "first_call": {"tool": "tools.list", "task_id": "task-0001", "tls": True,
                   "caller_fingerprint":
                       "blake3:2500e33bf87d84ccc6bf38df7fa428657751d32f8e1bb616afa7819c197416d7",
                   "call_digest": "blake3:72623ef79995b4a1aca78df21a9358b37584fd9c0b24749ac140176edc8060f0"},
    "fixes_made": ["driver roots named by `POPIT_DRIVER_ROOTS` instead of a Windows roster path",
                   "wrapper written as a real script, not a symlink with a relative base",
                   "`PrivateTmp` removed: it hid `/tmp/.X11-unix/X0` and shadowed `/tmp`",
                   "unit restarted on rewrite, not merely enabled",
                   "`runuser` removed from the probe/capture: acts already run as the driver's user"],
    "caveat": ("the machine holds the family certificate and a copy of the trusted caller key, so "
               "the driver's trust registry is unchanged; a machine-side caller is the same caller"),
}

LOCAL = {
    "schema": SCHEMA,
    "at": "2026-11-30T10:32:00Z",
    "kind": "receipt",
    "code": "kit-local-on-the-machine-with-workspace",
    "owner": "owner",
    "verbatim": ("bring the devkit to debain so the debian machine can become local with a home "
                 "workspace folder copied from the civilian restore from windows"),
    "installed": {"kit": "~/cua-devkit (tools/cua_devkit + .venv with blake3)",
                  "driver": "~/popit-driver (secure_loop.py, envelope.py, certs, callers)",
                  "workspace": "~/civilian-restore (128M copy of the Windows project, no .git)",
                  "owner": "the session user alacrity"},
    "machine_run": {"transport": "signed TLS driver over local process", "mode": "local",
                    "hostname": "cua-driver", "virt": "none", "tls": True,
                    "probe": {"state": "held", "display": ":0",
                              "resolution": "dimensions:    1024x768 pixels (321x241 millimeters)",
                              "driver_task": "task-0081"},
                    "capture": {"bytes": 327572,
                                "sha256": "1d9def10bacf516c7d756916264436e7a59d21f46b1673751d2aa6c4f90bb47a",
                                "driver_task": "task-0085", "tls": True},
                    "refusals_kept": {"run": "debian-act-not-ticketed",
                                      "capture": "debian-act-not-ticketed"}},
    "desktop_run": {"transport": "signed TLS driver over Debian via debian_view._ssh",
                    "mode": "carried", "probe_state": "held", "tls": True,
                    "driver_task": "task-0095"},
    "receipt": "secure-shell.axis-receipt/1 for every ticket that carried an act",
    "caveats": ["the workspace copy is a snapshot without `.git`, refreshed by a re-copy",
                "the Axis ticket/act routes stay the Axis's own loopback API; the act that a ticket "
                "authorises is the TLS-signed driver call"],
}


def main() -> int:
    rows = (("2026-11-30-plain-http-and-bare-process-acts.jsonl", COLLISION),
            ("2026-11-30-signed-tls-driver-on-the-machine.jsonl", DRIVER),
            ("2026-11-30-kit-local-on-the-machine-with-workspace.jsonl", LOCAL))
    OURS.mkdir(parents=True, exist_ok=True)
    THEIRS.mkdir(parents=True, exist_ok=True)
    for name, row in rows:
        for folder in (OURS, THEIRS):
            with (folder / name).open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            print("wrote", (folder / name).as_posix())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
