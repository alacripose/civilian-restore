"""Record the host driver wire's measured behaviour on desk acts, and a correction row.

    python runlogs/driver/record_driver_measurement.py
"""
from __future__ import annotations

import json
import pathlib

ROWS = pathlib.Path(__file__).resolve().parents[2] / "logs" / "authority"
SCHEMA = "civilian-restore.authority-row/1"

MEASURED = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:33:30Z",
    "kind": "measurement",
    "code": "host-driver-wire-measured",
    "owner": "measured",
    "ruling": (
        "The Debian host's CUA driver answers on 127.0.0.1:8765 and takes tasks with "
        "`{\"call_id\", \"tool\", \"task\", \"world\"}`. It cannot carry a desk act yet: `service.status` "
        "returns `simulated: true` with `no host adapter is wired for this tool in the offline "
        "build`, `shell.exec` refuses `shell-refused`, and `fs.read` refuses `path-outside-root` for "
        "`/srv/popit-shell/toast.py`. So the ticketed re-perform of the desk work is blocked at the "
        "driver's adapters and root, not at the Axis alone."
    ),
    "calls": [
        {"call_id": "desk-status-0003", "tool": "service.status", "task_id": "task-0146",
         "outcome": "simulated", "detail": "no host adapter is wired for this tool in the offline build"},
        {"call_id": "desk-http-0001", "tool": "shell.exec", "task_id": "task-0147",
         "outcome": "refused", "code": "shell-refused"},
        {"call_id": "desk-apps-0001", "tool": "shell.exec", "task_id": "task-0148",
         "outcome": "refused", "code": "shell-refused"},
        {"call_id": "desk-tree-0001", "tool": "shell.exec", "task_id": "task-0149",
         "outcome": "refused", "code": "shell-refused"},
        {"call_id": "desk-fsread-0002", "tool": "fs.read", "task_id": "task-0152",
         "outcome": "refused", "code": "path-outside-root"},
    ],
    "journal": "/var/lib/agent/journal/calls.jsonl",
    "client": {"path": "runlogs/driver/driver_act.py", "shipped_to": "/root/driver_act.py"},
    "blockers": ["host adapters are offline", "shell.exec has no adapter",
                 "the driver root does not contain /srv/popit-shell"],
}

CORRECTION = {
    "schema": SCHEMA,
    "at": "2026-11-30T09:33:30Z",
    "kind": "correction",
    "code": "axis-next-step-corrected",
    "owner": "measured",
    "corrects": "2026-11-30-axis-unavailable.jsonl",
    "ruling": (
        "The earlier row's next step said to start the Axis on the Debian host. That is wrong: the "
        "devkit asks the desktop Axis at 127.0.0.1:8787 for tickets, and the Debian host's own "
        "services are up and irrelevant to that gap. The corrected next steps are: start the "
        "desktop Axis, wire the host driver's service/shell adapters, and put the desk tree inside "
        "the driver's declared root so a ticket can be filled by a real act."
    ),
    "measured": {"desktop_axis_8787": 0, "host_driver_8765": 200, "host_axis_service": "up"},
}


def main() -> int:
    ROWS.mkdir(parents=True, exist_ok=True)
    for name, row in (("2026-11-30-host-driver-wire-measured.jsonl", MEASURED),
                      ("2026-11-30-axis-next-step-corrected.jsonl", CORRECTION)):
        path = ROWS / name
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
