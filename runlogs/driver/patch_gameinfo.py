"""Put the addon search paths into the live tree's gameinfo, once, with a backup.

    python3 patch_gameinfo.py
"""
import shutil
from pathlib import Path

GAMEINFO = Path("/srv/packages/steam-library/steamapps/common/Deadlock/game/citadel/gameinfo.gi")
BACKUP = GAMEINFO.with_name("gameinfo.gi.before-nocomeback")
TAB = chr(9)
NL = chr(10)
LINES = [
    TAB * 3 + "game" + TAB * 4 + "citadel/addons",
    TAB * 3 + "mod" + TAB * 5 + "citadel",
    TAB * 3 + "write" + TAB * 4 + "citadel",
]
ANCHOR = TAB * 3 + "Game" + TAB * 4 + "citadel"


def main() -> int:
    text = GAMEINFO.read_text(encoding="utf-8")
    if "citadel/addons" in text:
        print("already", GAMEINFO)
        return 0
    if not BACKUP.exists():
        shutil.copy2(GAMEINFO, BACKUP)
    head, anchor, tail = text.partition(ANCHOR)
    if not anchor:
        print("anchor-absent")
        return 1
    patched = head + NL.join(LINES) + NL + anchor + tail
    GAMEINFO.write_text(patched, encoding="utf-8")
    print("patched", len(text), "to", len(patched))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
