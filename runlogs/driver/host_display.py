"""Host display adapter for the CUA driver on the physical Debian machine.

The driver registry declares `window.list`, `window.focus`, `screen.capture`, `input.pointer`,
`input.key` and `input.type`, and every one of them answered `{"simulated": true, "note": "no host
adapter is wired for this tool in the offline build"}`. That is the gap this module closes: the driver
itself performs the act on its own `DISPLAY=:0`, and the journal row it writes is the receipt.

Each function takes the registry's exact arguments (no extras) and returns what was observed, not
what was intended: window ids and geometry for `window.list`, the file's own size and sha256 for
`screen.capture`, the pointer position for `input.pointer`, and the shot of the same surface through
`import`. Errors are raised for the caller to translate into a typed refusal; nothing here decides
policy, and nothing here takes a shortcut around `call_body`.
"""
from __future__ import annotations

import hashlib
import os
import pathlib
import subprocess
import time

CAPTURE_DIR = pathlib.Path("/var/lib/agent/captures")


def _run(args: list[str], timeout: float = 8.0) -> str:
    env = dict(os.environ)
    env.setdefault("DISPLAY", ":0")
    try:
        row = subprocess.run(args, capture_output=True, text=True, timeout=timeout, env=env)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError(f"x-tool-unavailable: {error}") from error
    if row.returncode != 0:
        raise RuntimeError(f"x-tool-failed: {(row.stderr or row.stdout).strip()[:180]}")
    return row.stdout


def _geometry(window: str) -> dict:
    out = _run(["xdotool", "getwindowgeometry", "--shell", window])
    values = {}
    for line in out.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return {"x": int(values.get("X", 0)), "y": int(values.get("Y", 0)),
            "width": int(values.get("WIDTH", 0)), "height": int(values.get("HEIGHT", 0))}


def _name(window: str) -> str:
    try:
        return _run(["xdotool", "getwindowname", window]).strip()
    except RuntimeError:
        return ""


def window_list(args: dict) -> dict:
    pattern = str(args.get("filter") or ".") or "."
    ids = [line.strip() for line in _run(["xdotool", "search", "--name", pattern]).splitlines()
           if line.strip()]
    windows = []
    for wid in ids:
        name = _name(wid)
        if not name:
            continue
        windows.append({"id": wid, "name": name, "geometry": _geometry(wid)})
    return {"filter": pattern, "count": len(windows), "windows": windows}


def _active_window() -> str:
    """The window the WM reports as active, as a decimal id, or '' when there is no WM answer."""
    try:
        out = _run(["xprop", "-root", "_NET_ACTIVE_WINDOW"])
    except RuntimeError:
        return ""
    marker = "window id # "
    if marker not in out:
        return ""
    raw = out.split(marker, 1)[1].strip().split()[0]
    try:
        return str(int(raw, 16))
    except ValueError:
        return ""


def _focus_is(target: str) -> dict:
    focused = _run(["xdotool", "getwindowfocus"]).strip()
    active = _active_window()
    return {"focused": focused, "active": active,
            "focus_is_target": focused == target or active == target}


def window_focus(args: dict) -> dict:
    """Activate the window and report the observed activation, never a hopeful command.

    Electron never answers `windowactivate --sync` (the WM round trip blocks), and `windowfocus` on the
    outer Electron window is an X `BadMatch` because that window is not the one taking input. The real
    input window is the one the WM lists in `_NET_ACTIVE_WINDOW`. So: raise, then try activation modes in
    order, checking the observed focus/active window after each, and refuse with what was measured.
    """
    window = str(args["window"])
    if window.isdigit():
        # A numeric window argument is an id, not a name: `xdotool search --name <id>` finds nothing
        # and exits 1, which used to make every id-targeted focus fail before it was attempted.
        target = window
    else:
        ids = [line.strip() for line in _run(["xdotool", "search", "--name", window]).splitlines()
               if line.strip()]
        target = ids[0] if ids else ""
    if not target:
        raise RuntimeError(f"window-absent: {window}")
    attempts: list[str] = []
    try:
        _run(["xdotool", "windowraise", target])
        attempts.append("raise:ok")
    except RuntimeError as error:
        attempts.append(f"raise:{error}")
    observed = _focus_is(target)
    for mode, argv, timeout in (
        ("activate-sync", ["xdotool", "windowactivate", "--sync", target], 2.5),
        ("activate", ["xdotool", "windowactivate", target], 3.0),
        ("focus", ["xdotool", "windowfocus", target], 3.0),
        ("active-window", ["xdotool", "windowactivate", _active_window() or target], 3.0),
    ):
        if observed["focus_is_target"]:
            break
        try:
            _run(argv, timeout=timeout)
            attempts.append(f"{mode}:ok")
        except RuntimeError as error:
            attempts.append(f"{mode}:{error}")
            continue
        observed = _focus_is(target)
    if not observed["focus_is_target"]:
        raise RuntimeError("focus-unverified: " + "; ".join(attempts)[:200])
    return {"window": target, "name": _name(target), "geometry": _geometry(target),
            "activated": attempts[-1].split(":")[0], "attempts": attempts, **observed}


def screen_capture(args: dict) -> dict:
    output = pathlib.Path(str(args["output"]))
    if not output.is_absolute():
        output = CAPTURE_DIR / output
    output.parent.mkdir(parents=True, exist_ok=True)
    _run(["import", "-window", "root", str(output)], timeout=15.0)
    for _ in range(20):
        if output.is_file() and output.stat().st_size:
            break
        time.sleep(0.05)
    if not output.is_file():
        raise RuntimeError(f"capture-absent: {output}")
    geometry = _run(["xdotool", "getdisplaygeometry"]).split()
    data = output.read_bytes()
    return {"path": str(output), "bytes": len(data),
            "sha256": "sha256:" + hashlib.sha256(data).hexdigest(),
            "width": int(geometry[0]) if len(geometry) == 2 else 0,
            "height": int(geometry[1]) if len(geometry) == 2 else 0}


def input_pointer(args: dict) -> dict:
    x, y = int(args["x"]), int(args["y"])
    button = int(args.get("button", 1))
    if button not in (1, 2, 3):
        raise RuntimeError(f"button-unsupported: {button}")
    _run(["xdotool", "mousemove", str(x), str(y)])
    _run(["xdotool", "click", str(button)])
    where = _run(["xdotool", "getmouselocation"]).strip()
    return {"x": x, "y": y, "button": button, "pointer": where}


def input_wheel(args: dict) -> dict:
    """Scroll by whole wheel steps: positive delta scrolls down (button 5), negative scrolls up."""
    delta = int(args["delta"])
    if delta == 0:
        raise RuntimeError("wheel-delta-zero")
    if "x" in args and "y" in args:
        _run(["xdotool", "mousemove", str(int(args["x"])), str(int(args["y"]))])
    button = "5" if delta > 0 else "4"
    _run(["xdotool", "click", "--repeat", str(abs(delta)), "--delay", "60", button])
    where = _run(["xdotool", "getmouselocation"]).strip()
    return {"delta": delta, "button": button, "steps": abs(delta), "pointer": where}


def input_key(args: dict) -> dict:
    key = str(args["key"])
    _run(["xdotool", "key", "--clearmodifiers", key])
    return {"key": key}


def input_type(args: dict) -> dict:
    text = str(args["text"])
    _run(["xdotool", "type", "--delay", "20", "--", text], timeout=20.0)
    return {"chars": len(text)}


TOOLS = {
    "window.list": window_list,
    "window.focus": window_focus,
    "screen.capture": screen_capture,
    "input.pointer": input_pointer,
    "input.wheel": input_wheel,
    "input.key": input_key,
    "input.type": input_type,
}


def execute(tool: str, args: dict) -> dict:
    handler = TOOLS.get(tool)
    if handler is None:
        raise RuntimeError(f"host-display-tool-unknown: {tool}")
    return handler(args or {})
