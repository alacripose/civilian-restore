"""Record the windowed-form refusal and the Axis outage that blocks ticketed re-performs.

    python runlogs/driver/record_desk_state.py
"""
from __future__ import annotations

import json
import pathlib

ROWS = pathlib.Path(__file__).resolve().parents[2] / "logs" / "authority"
SCHEMA = "civilian-restore.authority-row/1"

WINDOW = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:29:30Z",
    "kind": "refusal",
    "code": "desk-window-form-refused",
    "owner": "measured",
    "ruling": (
        "The desk's windowed form on the Debian host refuses to start: with PySide6 6.12.0 "
        "installed the window's own https origin (192.168.0.15:5211) fails its TLS handshake and "
        "the process exits. The desk is left in the server form that answers (`--no-window`, "
        "127.0.0.1:5207), because a desk that is up beats a window that is not."
    ),
    "collisions": [
        {"code": "desk-window-tls-handshake",
         "what": ("journal: `popit-tls handshake refused · SSLError`, chromium net_error -202 on "
                  "the window page's https origin")},
    ],
    "unrun": ["the windowed desk on DISPLAY :0", "a screenshot of that window"],
    "state": {
        "unit": "popit-desk.service",
        "exec": "/srv/popit-shell/.venv/bin/python /srv/popit-shell/toast.py --no-window",
        "active": True,
        "listener": "127.0.0.1:5207 on cua-driver",
        "measured": "GET /api/toast 200, revision 0, 2026-11-30T09:29:24Z",
    },
}

AXIS = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:29:30Z",
    "kind": "blocker",
    "code": "axis-unavailable",
    "owner": "measured",
    "ruling": (
        "The devkit's Code mode needs the Debian Axis to issue a ticket for each act. The Axis is "
        "not answering (`GET http://127.0.0.1:8787/api/axis/drivers` -> 000) while the TLS driver "
        "on 127.0.0.1:8790 answers 200. With no Axis there is no ticket, so the ticketed re-perform "
        "of the desk mutations is `axis-unavailable`, not skipped: it stays unrun."
    ),
    "measured": {"axis_8787": 0, "driver_8790": 200},
    "next": ["start the Axis on the Debian host", "then re-perform each mutation in Code mode"],
}

# The desk installation itself is the bypass-recorded state; this row names what a ticketed
# re-perform has to cover so nothing is quietly treated as already-evidenced.
COVERAGE = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:29:30Z",
    "kind": "obligation",
    "code": "desk-state-needs-ticketed-reperform",
    "owner": "owner",
    "ruling": (
        "The desk runs, and its state was made outside the devkit. The obligations that re-open "
        "when the Axis returns are exactly: copy-and-install (debian-act-not-ticketed), the "
        "dependency set blake3/pillow/PySide6, the five source edits plus posix_port.py, the unit "
        "file, and the channel. Each gets one ticket and one driver journal row, and each evidence "
        "row has to match the digest of what is actually on the host."
    ),
    "tickets_required": [
        {"act": "install the desk tree at /srv/popit-shell", "ticket": None},
        {"act": "install its dependency set into /srv/popit-shell/.venv", "ticket": None},
        {"act": "apply the POSIX port edits and posix_port.py", "ticket": None},
        {"act": "write and enable popit-desk.service", "ticket": None},
        {"act": "carry one Windows->Debian desk request as a driver act", "ticket": None},
    ],
}


def main() -> int:
    ROWS.mkdir(parents=True, exist_ok=True)
    for name, row in (("2026-11-30-desk-window-form-refused.jsonl", WINDOW),
                      ("2026-11-30-axis-unavailable.jsonl", AXIS),
                      ("2026-11-30-desk-reperform-obligations.jsonl", COVERAGE)):
        path = ROWS / name
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
