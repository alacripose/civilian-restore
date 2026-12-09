"""Wire the host display adapter into /opt/cua-driver/tools/driver_surface.py.

Two additive edits, both idempotent: the module-level import of `host_display`, and a branch in
`SandboxExecutor.execute` before the `simulated` fallback. The original file is copied to
`driver_surface.py.pre-host-display` once, before the first patch. The anchors are exact strings; if one
is missing the script refuses instead of guessing.

    python3 /opt/cua-driver/tools/patch_driver_surface.py
"""
from __future__ import annotations

import pathlib
import shutil
import sys

TARGET = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/opt/cua-driver/tools/driver_surface.py")
BACKUP = TARGET.with_suffix(".py.pre-host-display")

IMPORT_ANCHOR = "REPO = Path(__file__).resolve().parent.parent\n"
IMPORT_ADDITION = (
    "REPO = Path(__file__).resolve().parent.parent\n"
    "\n"
    "try:  # the host display adapter: real windows, screen captures and pointer acts on DISPLAY=:0\n"
    "    import host_display  # type: ignore[import-not-found]\n"
    "except Exception:  # noqa: BLE001 - an absent adapter stays an absent adapter\n"
    "    host_display = None  # type: ignore[assignment]\n"
    "HOST_DISPLAY_TOOLS = (\"window.list\", \"window.focus\", \"screen.capture\", \"input.pointer\",\n"
    "                      \"input.key\", \"input.type\")\n"
)

CALL_ANCHOR = (
    "        return {\"simulated\": True, \"tool\": tool, \"args\": args,\n"
    "                \"note\": \"no host adapter is wired for this tool in the offline build\"}\n"
)
CALL_ADDITION = (
    "        if host_display is not None and tool in HOST_DISPLAY_TOOLS:\n"
    "            try:\n"
    "                return host_display.execute(tool, args)\n"
    "            except RuntimeError as error:\n"
    "                raise Refusal(\"display-adapter-refused\", str(error)[:200]) from error\n"
    "        return {\"simulated\": True, \"tool\": tool, \"args\": args,\n"
    "                \"note\": \"no host adapter is wired for this tool in the offline build\"}\n"
)


def main() -> int:
    text = TARGET.read_text(encoding="utf-8")
    changed = []
    if "HOST_DISPLAY_TOOLS" not in text:
        if IMPORT_ANCHOR not in text:
            print("refused: import anchor absent")
            return 1
        text = text.replace(IMPORT_ANCHOR, IMPORT_ADDITION, 1)
        changed.append("import")
    if "host_display.execute(tool, args)" not in text:
        if CALL_ANCHOR not in text:
            print("refused: call anchor absent")
            return 1
        text = text.replace(CALL_ANCHOR, CALL_ADDITION, 1)
        changed.append("dispatch")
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
