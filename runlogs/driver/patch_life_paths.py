"""Let the desk find the civilian-life module on the host it runs on.

`FAMILY_LIFE_PATHS` named only desktop drives, so the Debian desk refused every spoken line with
`civilian-life-absent`. The home-relative entry is added beside them; the existing order is kept.

    python runlogs/driver/patch_life_paths.py
"""
import pathlib

from blake3 import blake3

TARGET = pathlib.Path("F:/Documents/popit-shell/civilian_features.py")
OLD = ('FAMILY_LIFE_PATHS = (\n'
       '    pathlib.Path("C:/Users/ala/Documents/openlock_modern/tools/cua_civilian.py"),\n'
       '    pathlib.Path("F:/Documents/openlock_modern/tools/cua_civilian.py"),\n')
NEW = (OLD +
       '    pathlib.Path.home() / "Documents" / "openlock_modern" / "tools" / "cua_civilian.py",\n')


def main() -> int:
    text = TARGET.read_text(encoding="utf-8")
    before = "blake3:" + blake3(text.encode("utf-8")).hexdigest()
    if 'pathlib.Path.home() / "Documents" / "openlock_modern"' in text:
        print("already patched", before)
        return 0
    if OLD not in text:
        print("anchor-absent", before)
        return 1
    updated = text.replace(OLD, NEW, 1)
    TARGET.write_text(updated, encoding="utf-8", newline="\n")
    print("patched", before, "->", "blake3:" + blake3(updated.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
