"""Point the desk's income ledger at the host it runs on, in popit-shell's own source.

The shipped default was `F:/Documents/income-engine`, which is why the Debian desk refused to open a
line with `income-absent`; the first version of this patch then failed to import `os`. Both are fixed
here, and the patch is idempotent so it can be re-run after any re-ship.

    python runlogs/driver/patch_calls_income.py
"""
import pathlib

from blake3 import blake3

TARGET = pathlib.Path("F:/Documents/popit-shell/calls.py")

OLD = ('INCOME_ROOT = pathlib.Path("F:/Documents/income-engine")\n'
       'INCOME_CORE = INCOME_ROOT / "income_core.py"\n'
       'INCOME_DB = INCOME_ROOT / "income.db"\n')

NEW = ('# The ledger is the owning project\'s own tree, which sits on a different path on each machine\n'
       '# that runs this desk. One name, resolved per host and overridable, so the desk on the Debian\n'
       '# machine does not look for the ledger on the desktop\'s F: drive.\n'
       'DEFAULT_INCOME_ROOT = (pathlib.Path("F:/Documents/income-engine") if os.name == "nt"\n'
       '                       else pathlib.Path.home() / "Documents" / "income-engine")\n'
       'INCOME_ROOT = pathlib.Path(os.environ.get("POPIT_INCOME_ROOT") or DEFAULT_INCOME_ROOT)\n'
       'INCOME_CORE = INCOME_ROOT / "income_core.py"\n'
       'INCOME_DB = INCOME_ROOT / "income.db"\n')


def main() -> int:
    text = TARGET.read_text(encoding="utf-8")
    before = "blake3:" + blake3(text.encode("utf-8")).hexdigest()
    if OLD in text:
        text = text.replace(OLD, NEW, 1)
    if "\nimport os\n" not in text:
        if "\nimport json\n" not in text:
            print("import-anchor-absent", before)
            return 1
        text = text.replace("\nimport json\n", "\nimport json\nimport os\n", 1)
    if text == TARGET.read_text(encoding="utf-8"):
        print("already patched", before)
        return 0
    TARGET.write_text(text, encoding="utf-8", newline="\n")
    after = "blake3:" + blake3(text.encode("utf-8")).hexdigest()
    print("patched", before, "->", after)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
