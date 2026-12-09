"""Copy the small boot configuration files from the working tree into the live tree.

    python3 copy_boot_files.py
"""
import shutil
from pathlib import Path

A = Path("/srv/packages/steam-library/steamapps/common/Deadlock/game")
B = Path("/srv/packages/deadlock-win/Deadlock/game")
NAMES = [
    "core/cfg/boot.vcfg",
    "citadel/cfg/boot.vcfg",
    "citadel/cfg/citadel_hero_settings.lst",
    "citadel/citadel_hero_settings.lst",
    "steam_appid.txt",
]


def main() -> int:
    for name in NAMES:
        src = B / name
        dst = A / name
        if not src.is_file():
            print("absent-in-source", name)
            continue
        if dst.is_file() and dst.stat().st_size == src.stat().st_size:
            print("same", name)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print("copied", name, src.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
