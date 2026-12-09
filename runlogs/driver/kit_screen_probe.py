"""Probe the Debian machine's screen through the devkit, with the kit doing the work.

The kit's `Debian` class reaches the machine over the repo's own transport when it runs on the
desktop, and locally when it runs on the machine itself; either way it refuses when the far side
answers as a WSL guest, and carries a capture as a ticketed act. This script only supplies the
ticket from the Axis and files the receipt.

    python runlogs/driver/kit_screen_probe.py
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
# The kit lives in popit-shell on the desktop and in its own home on the machine.
KIT = os.environ.get("CUA_DEVKIT_ROOT") or (
    "/home/alacrity/cua-devkit" if os.name != "nt" else "F:/Documents/popit-shell")
sys.path.insert(0, str(HERE))
sys.path.insert(0, KIT)

from tools.cua_devkit.debian import Debian  # noqa: E402

import axis_client  # noqa: E402

DRIVER = "desktop-cua-node"
WINDOWS_ACTION = "command.run"
DEVICE_ACTION = "device.interact"
KIT_RUNLOGS = pathlib.Path(KIT) / "runlogs" / "cua-devkit"
LOCAL_COPY = HERE / "kit-screen.png"


def action(axis: Debian) -> str:
    """The aggregator takes no `command.run` scope on the device; the screen act is device.interact."""
    state = (axis_client.call("/api/axis/state").get("answer") or {})
    text = json.dumps(state)
    return WINDOWS_ACTION if WINDOWS_ACTION in text and "device.interact" not in text \
        else DEVICE_ACTION


def main() -> int:
    axis = Debian()
    report: dict = {"schema": "civilian-restore.kit-screen-probe/1", "driver": DRIVER,
                    "kit": KIT, "transport": axis.transport()}
    report["probe"] = {key: axis.probe().get(key) for key in
                       ("state", "virt", "hostname", "display", "resolution", "store_service",
                        "axis_service", "axis_http", "driver_task", "tls", "refusals")}

    # The gate stays intact: an act with no ticket is refused before it reaches the machine.
    report["unticketed"] = {"run": Debian().run("true")["refusal"],
                            "capture": Debian().capture()["refusal"]}

    act = action(axis)
    report["action"] = act
    ticket = axis_client.call("/api/axis/tickets",
                              {"driver": DRIVER, "action": act, "scope": "device"})
    granted = (ticket.get("answer") or {}).get("ticket") or {}
    report["ticket"] = {k: granted.get(k) for k in ("id", "action", "scope")}
    if not granted.get("id"):
        report["state"] = "refused"
        report["ticket_refusal"] = (ticket.get("answer") or {})
        print(json.dumps(report, indent=2)[:4000])
        return 1

    capture = axis.capture(granted["id"])
    report["capture"] = {k: capture.get(k) for k in
                         ("state", "refusal", "path", "bytes", "sha256", "identify",
                          "hostname", "virt", "driver_task", "tls", "call_digest")}
    if capture.get("state") != "held":
        report["capture"]["stdout"] = (capture.get("stdout") or "")[-400:]
        report["capture"]["stderr"] = (capture.get("stderr") or "")[-400:]
    if capture.get("state") == "held":
        LOCAL_COPY.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(capture["path"], LOCAL_COPY)
        report["capture"]["copy"] = LOCAL_COPY.as_posix()

    receipt = axis_client.call("/api/axis/act",
                               {"driver": DRIVER, "ticket": granted["id"], "action": act,
                                "scope": granted.get("scope") or "device",
                                "result": {"tool": act, "act": "screen.capture",
                                           "state": capture.get("state"),
                                           "sha256": capture.get("sha256")}})
    report["receipt"] = (receipt.get("answer") or {}).get("receipt", {})
    report["state"] = capture.get("state", "refused")
    print(json.dumps(report, indent=2)[:5000])
    return 0 if report["state"] == "held" else 1


if __name__ == "__main__":
    raise SystemExit(main())
