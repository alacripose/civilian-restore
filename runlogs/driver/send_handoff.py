"""Type a handoff brief into the civilian-restore session on the Debian desktop and submit it.

Runs on the Debian host through the driver wire only. The brief is not embedded here: it is read from
`handoff-brief.json`, which `popit-shell/tools/handoff_brief.py --json` renders from the inventory, so this
sender cannot drift from the numbers it claims. The app window is discovered with `window.list` on every
run, so a restarted app does not leave a dead id behind.

    cat runlogs/driver/send_handoff.py | ssh root@<host> python3 - --label correction
"""
from __future__ import annotations

import base64
import json
import pathlib
import subprocess
import sys
import time
import urllib.request

WIRE = "http://127.0.0.1:8765"
BRIEF_PATH = "/var/lib/agent/handoff-brief.json"
COMPOSER = (678, 607)
PANEL = "Freebuff: The free coding agent"


def arg(name: str, default: str | None = None) -> str | None:
    argv = sys.argv[1:]
    return argv[argv.index(name) + 1] if name in argv else default


def label() -> str:
    return arg("--label", "send-handoff") or "send-handoff"


def load_brief() -> dict:
    """The brief arrives base64-encoded in argv (the Windows file system is not mounted here)."""
    encoded = arg("--brief-b64")
    if encoded:
        return json.loads(base64.b64decode(encoded).decode("utf-8"))
    return json.loads(pathlib.Path(BRIEF_PATH).read_text(encoding="utf-8"))


def token() -> str:
    pid = subprocess.run(["systemctl", "show", "-p", "MainPID", "--value", "cua-driver"],
                         capture_output=True, text=True).stdout.strip()
    with open(f"/proc/{pid}/environ", "rb") as handle:
        for chunk in handle.read().split(b"\0"):
            if chunk.startswith(b"CUA_DRIVER_TOKEN="):
                return chunk.split(b"=", 1)[1].decode()
    raise SystemExit("token-absent")


def act(bearer: str, call_id: str, tool: str, task: dict) -> dict:
    body = json.dumps({"call_id": call_id, "tool": tool, "task": task}).encode()
    request = urllib.request.Request(f"{WIRE}/v1/tasks", data=body, method="POST",
                                     headers={"content-type": "application/json",
                                              "authorization": f"Bearer {bearer}"})
    try:
        with urllib.request.urlopen(request, timeout=45) as answer:
            payload = json.loads(answer.read().decode())
    except Exception as error:  # noqa: BLE001 - the refusal is the record
        payload = {"status": "refused", "code": "wire-error", "detail": str(error)[:200]}
    print(json.dumps({"call_id": call_id, "tool": tool, "status": payload.get("status"),
                      "code": payload.get("code"), "task_id": payload.get("task_id")}))
    return payload


def input_window(bearer: str, tag: str) -> str | None:
    listed = act(bearer, f"{tag}-windows", "window.list", {"filter": "Freebuff"})
    for window in (listed.get("result") or {}).get("windows") or []:
        if window.get("name") == PANEL:
            return str(window.get("id"))
    return None


def main() -> int:
    tag = label()
    brief = load_brief()
    bearer = token()
    window = input_window(bearer, tag)
    if window:
        act(bearer, f"{tag}-focus", "window.focus", {"window": window})
    else:
        print(json.dumps({"code": "app-window-absent"}))
    act(bearer, f"{tag}-cap-before", "screen.capture", {"output": f"{tag}-00.png"})
    act(bearer, f"{tag}-click", "input.pointer", {"x": COMPOSER[0], "y": COMPOSER[1]})
    time.sleep(0.5)
    act(bearer, f"{tag}-type", "input.type", {"text": brief["brief"]})
    act(bearer, f"{tag}-cap-typed", "screen.capture", {"output": f"{tag}-01.png"})
    act(bearer, f"{tag}-enter", "input.key", {"key": "Return"})
    time.sleep(1.5)
    act(bearer, f"{tag}-cap-sent", "screen.capture", {"output": f"{tag}-02.png"})
    print(json.dumps({"tag": tag, "window": window, "brief_digest": brief["digest"],
                      "chars": len(brief["brief"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
