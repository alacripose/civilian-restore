"""Extend the driver registry: `input.wheel`, and an optional `button` on `input.pointer`.

Owner-approved change to the declared tool contract. Two edits, both idempotent, with the original
kept as `driver_surface.py.pre-input-wheel` before the first patch. If an anchor is absent the script
refuses rather than guessing.

    python3 /opt/cua-driver/tools/patch_driver_registry.py
"""
from __future__ import annotations

import pathlib
import shutil
import sys

TARGET = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/opt/cua-driver/tools/driver_surface.py")
BACKUP = TARGET.with_suffix(".py.pre-input-wheel")

POINTER_ANCHOR = (
    '    _tool("input.pointer", "input", {"x": {"type": "integer"}, "y": {"type": "integer"}},\n'
    '          ["x", "y"], side_effect="reversible"),\n'
)
POINTER_REPLACE = (
    '    _tool("input.pointer", "input", {"x": {"type": "integer"}, "y": {"type": "integer"},\n'
    '                                      "button": {"type": "integer"}},\n'
    '          ["x", "y"], side_effect="reversible"),\n'
    '    _tool("input.wheel", "input", {"delta": {"type": "integer"}, "x": {"type": "integer"},\n'
    '                                    "y": {"type": "integer"}}, ["delta"],\n'
    '          side_effect="reversible"),\n'
)

TOOLS_ANCHOR = (
    'HOST_DISPLAY_TOOLS = ("window.list", "window.focus", "screen.capture", "input.pointer",\n'
    '                      "input.key", "input.type")'
)
TOOLS_REPLACE = (
    'HOST_DISPLAY_TOOLS = ("window.list", "window.focus", "screen.capture", "input.pointer",\n'
    '                      "input.key", "input.type", "input.wheel")'
)


def main() -> int:
    text = TARGET.read_text(encoding="utf-8")
    changed = []
    if 'input.wheel' not in text:
        if POINTER_ANCHOR not in text:
            print("refused: input.pointer anchor absent")
            return 1
        text = text.replace(POINTER_ANCHOR, POINTER_REPLACE, 1)
        changed.append("wheel-tool")
    if TOOLS_ANCHOR in text:
        text = text.replace(TOOLS_ANCHOR, TOOLS_REPLACE, 1)
        changed.append("host-dispatch")
    if not changed:
        print("already-patched")
        return 0
    if not BACKUP.is_file():
        shutil.copy2(TARGET, BACKUP)
    TARGET.write_text(text, encoding="utf-8")
    print("patched:", ", ".join(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
