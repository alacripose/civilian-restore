"""Carry one act through the Debian host's own CUA driver wire, then read its journal row.

Runs on the Debian machine (the wire is its loopback). Usage:

    python3 driver_act.py tools
    python3 driver_act.py act <tool> '<args json>' [call_id]

The token is read from the driver process's own environment, never from a command line.
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8765"
JOURNAL = pathlib.Path("/var/lib/agent/journal/calls.jsonl")


def token() -> str:
    pid = subprocess.run(["systemctl", "show", "-p", "MainPID", "--value", "cua-driver"],
                         capture_output=True, text=True).stdout.strip()
    raw = pathlib.Path(f"/proc/{pid}/environ").read_bytes()
    for item in raw.split(b"\0"):
        if item.startswith(b"CUA_DRIVER_TOKEN="):
            return item.split(b"=", 1)[1].decode()
    raise SystemExit("no CUA_DRIVER_TOKEN in the driver's environment")


def call(path: str, body: dict | None = None) -> dict:
    request = urllib.request.Request(
        BASE + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"authorization": f"Bearer {token()}", "content-type": "application/json"},
        method="POST" if body is not None else "GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return {"status": response.status, "body": json.loads(response.read().decode())}
    except urllib.error.HTTPError as error:
        return {"status": error.code, "body": error.read().decode()[:800]}


def journal_rows(call_id: str) -> list[dict]:
    rows = []
    if JOURNAL.exists():
        for line in JOURNAL.read_text(encoding="utf-8", errors="replace").splitlines():
            if call_id in line:
                rows.append(json.loads(line))
    return rows


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "tools":
        print(json.dumps(call("/v1/tools"), indent=2))
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "file":
        acts = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
        report = []
        for act in acts:
            body = {"call_id": act["call_id"], "tool": act["tool"],
                    "task": act["task"], "world": act.get("world") or {}}
            result = call("/v1/tasks", body)
            body_row = result.get("body")
            if isinstance(body_row, str):
                try:
                    body_row = json.loads(body_row)
                except json.JSONDecodeError:
                    body_row = {"raw": body_row[:200]}
            body_row = body_row if isinstance(body_row, dict) else {}
            report.append({"call_id": act["call_id"], "tool": act["tool"],
                           "http": result.get("status"),
                           "status": body_row.get("status"), "code": body_row.get("code"),
                           "task_id": body_row.get("task_id"),
                           "result": body_row.get("result"),
                           "journal_rows": len(journal_rows(act["call_id"]))})
        print(json.dumps(report, indent=2)[:12000])
        return 0
    if len(sys.argv) >= 4 and sys.argv[1] == "act":
        tool, args = sys.argv[2], json.loads(sys.argv[3])
        call_id = sys.argv[4] if len(sys.argv) > 4 else f"desk-{tool.replace('.', '-')}-0001"
        body = {"call_id": call_id, "tool": tool, "task": args, "world": {}}
        result = call("/v1/tasks", body)
        print(json.dumps({"request": body, "result": result}, indent=2)[:4000])
        print(json.dumps({"journal": journal_rows(call_id)}, indent=2)[:4000])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
