"""Record the desk measured through the signed TLS driver, and withdraw the axis-down claim.

    python runlogs/driver/record_signed_desk_acts.py
"""
from __future__ import annotations

import json
import pathlib

ROWS = pathlib.Path(__file__).resolve().parents[2] / "logs" / "authority"
SCHEMA = "civilian-restore.authority-row/1"

SIGNED = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:35:30Z",
    "kind": "receipt",
    "code": "desk-measured-through-signed-driver",
    "owner": "owner",
    "verbatim": "it simulates because you used http again instead of the families dual diving and https snd tls",
    "ruling": (
        "Desk acts go through the family's signed TLS driver, not a bearer-token HTTP wire. The "
        "driver at https://127.0.0.1:8790 reports `tls: true, signature: ed25519, digest: blake3` "
        "and every act carries a call digest, a caller fingerprint and a journal row. The plain "
        "HTTP wire on the Debian host (8765) is an offline build that simulates; it is not used for "
        "desk evidence."
    ),
    "calls": [
        {"task_id": "task-1474", "call_id": "drive-fdec37a2c0a1e55c3c60878b2d66137c-0001",
         "tool": "fs.read", "status": "ok", "tls": True,
         "note": "signed path proven before any desk act"},
        {"task_id": "task-1476", "call_id": "drive-37e5f67ccb02bf9e97434fceaba8348a-0001",
         "tool": "shell.exec", "status": "ok", "tls": True,
         "act": "read http://127.0.0.1:5207/api/toast on the Debian host over wsl.exe -> ssh",
         "observed": "http 200, popit.toast/1 revision 0"},
        {"task_id": "task-1477", "call_id": "drive-<second>-0001", "tool": "shell.exec",
         "status": "ok", "tls": True,
         "act": "read http://127.0.0.1:5207/api/toast/apps on the Debian host",
         "observed": ("http 200, dialin identity app-dialin@1+blake3:32ad0587a639b4f5c885849b2699c162"
                      "8d2a8d58ebe6f53db3adb696f72630e0, verified true, launch /toast.html")},
    ],
    "caller_fingerprint": "blake3:2500e33bf87d84ccc6bf38df7fa428657751d32f8e1bb616afa7819c197416d7",
    "journal": "popit-shell/runlogs/driver/journal.jsonl",
    "transport": "shell.exec on the signed driver -> wsl.exe -d Debian -> ssh -> Debian loopback",
    "client": {"path": "runlogs/driver/signed_act.py", "probe": "runlogs/driver/desk_probe.py"},
    "desk": {"host": "cua-driver", "unit": "popit-desk.service", "tree": "/srv/popit-shell",
             "listener": "127.0.0.1:5207", "form": "toast.py --no-window"},
}

AXIS = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:35:30Z",
    "kind": "correction",
    "code": "axis-endpoint-corrected",
    "owner": "owner",
    "verbatim": "axis is not down",
    "corrects": "2026-11-30-axis-unavailable.jsonl",
    "ruling": (
        "The `axis-unavailable` row is withdrawn. It was written from a probe of "
        "`http(s)://127.0.0.1:8787/api/axis/drivers` on the desktop and on the host, and the owner "
        "ruled that the Axis is not down. Measured since: the signed driver answers on 8790 with "
        "`tls: true, signature: ed25519, digest: blake3` and carries acts with journal rows; 8787 "
        "answers nothing on either machine, so 8787 is not where the Axis listens on this box. The "
        "claim that stood in its place — that ticketed desk acts were blocked by a dead Axis — is "
        "withdrawn with it."
    ),
    "measured": {
        "https_8790": {"http": 200, "tls": True, "signature": "ed25519", "digest": "blake3"},
        "http_8787": 0, "https_8787": 0,
        "host_alive_ports": {"8765": "cua-driver http wire (offline build, simulates)",
                             "8797": "deadlock-classic record server", "8798": "websocket server"},
    },
}


def main() -> int:
    ROWS.mkdir(parents=True, exist_ok=True)
    for name, row in (("2026-11-30-desk-measured-through-signed-driver.jsonl", SIGNED),
                      ("2026-11-30-axis-endpoint-corrected.jsonl", AXIS)):
        path = ROWS / name
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
