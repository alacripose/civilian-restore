"""Carry one desk act through the Axis: ticket, signed driver act, act receipt.

The Axis on the Debian machine issues the ticket; the signed TLS driver carries the act; the same
Axis records the receipt. Every act therefore has a ticket id, a driver task id, a caller
fingerprint and a journal row, which is what the desk work was missing.

    python axis_act.py desk-read
    python axis_act.py tree|deps|edits|unit|roundtrip|probe|axis-state
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, "F:/Documents/popit-shell")
sys.path.insert(0, "F:/Documents/popit-shell/runlogs/driver")

import axis_client  # noqa: E402
import secure_client  # noqa: E402

DRIVER = "desktop-cua-node"
ACTION = "shell.exec"
SCOPE = "device"
STAGES = {"desk-read", "tree", "deps", "edits", "unit", "roundtrip", "probe", "axis-state",
          "migrate-axis", "axis-on-host"}


def stage_command(stage: str) -> str:
    carrier = HERE / "host_act.py"
    argument = stage if stage not in {"tree", "deps", "edits", "unit"} else f"desk {stage}"
    return f'"{sys.executable}" "{carrier}" {argument}'


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in STAGES:
        print(__doc__)
        return 2
    stage = sys.argv[1]
    report: dict = {"schema": "civilian-restore.axis-act/1", "stage": stage,
                    "driver": DRIVER, "action": ACTION, "scope": SCOPE}

    ticket = axis_client.call("/api/axis/tickets",
                              {"driver": DRIVER, "action": ACTION, "scope": SCOPE})
    report["ticket"] = ticket
    granted = (ticket.get("answer") or {}).get("ticket") or {}
    if not granted.get("id"):
        report["state"] = "refused"
        report["why"] = "the Axis did not issue a ticket"
        print(json.dumps(report, indent=2)[:4000])
        return 1

    answer = secure_client.call(ACTION, {"command": stage_command(stage),
                                        "cwd": str(HERE), "timeout_ms": 900000})
    report["act"] = {"task_id": answer.get("task_id"), "call_id": answer.get("call_id"),
                     "status": answer.get("status"), "tls": answer.get("tls"),
                     "digest": answer.get("call_digest"),
                     "result_digest": answer.get("result_digest"),
                     "stdout": ((answer.get("result") or {}).get("stdout") or "")[-1200:]}

    receipt = axis_client.call("/api/axis/act",
                               {"driver": DRIVER, "ticket": granted["id"], "action": ACTION,
                                "scope": granted.get("scope") or SCOPE,
                                "result": {"tool": ACTION, "stage": stage,
                                           "task_id": answer.get("task_id"),
                                           "answer": answer.get("result")}})
    report["receipt"] = receipt
    report["state"] = "held" if answer.get("status") == "ok" else "refused"
    print(json.dumps(report, indent=2)[:6000])
    return 0 if report["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main())
