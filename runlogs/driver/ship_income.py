"""Ship the desk's income ledger and the patched desk module to the machine.

The machine's desk opens a line only when its income ledger is present; the ledger is the
income-engine project's own tree, so it is copied whole (without caches, logs and evidence bulk)
rather than re-created. Both files are placed by the carrier, never by a shell heredoc.

    python runlogs/driver/ship_income.py
"""
import io
import pathlib
import sys
import tarfile

sys.path.insert(0, "runlogs/driver")

import carrier  # noqa: E402

SOURCE = pathlib.Path("F:/Documents/income-engine")
TARGET = "/home/alacrity/Documents/income-engine"
SKIP = {"__pycache__", "evidence", ".git", "node_modules"}
SUFFIX = {".log", ".zip", ".png", ".jpg", ".sqlite-wal", ".sqlite-shm"}


def tree() -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for path in sorted(SOURCE.rglob("*")):
            if any(part in SKIP for part in path.parts):
                continue
            if path.suffix.lower() in SUFFIX:
                continue
            archive.add(path, arcname=path.relative_to(SOURCE).as_posix(),
                        recursive=False)
    return buffer.getvalue()


def main() -> int:
    blob = tree()
    unpacked = carrier.ssh(
        f"rm -rf {TARGET}; mkdir -p {TARGET}; tar xzf - -C {TARGET}; "
        f"chown -R alacrity:alacrity {TARGET}; "
        f"ls {TARGET} | head -8; python3 -c 'import sqlite3;"
        f"c=sqlite3.connect(\"{TARGET}/income.db\");print(\"tables\", len(c.execute("
        f"\"select name from sqlite_master where type=%s\" % \"'table'\").fetchall()))'",
        payload=blob, timeout=600)
    print("income", unpacked["exit"], unpacked["stdout"][-600:], unpacked["stderr"][-300:])

    desk = pathlib.Path("F:/Documents/popit-shell/calls.py").read_text(encoding="utf-8")
    placed = carrier.put("/srv/popit-shell/calls.py", desk, "644")
    owner = carrier.ssh("chown root:root /srv/popit-shell/calls.py; "
                        "grep -c POPIT_INCOME_ROOT /srv/popit-shell/calls.py", timeout=60)
    print("calls.py", placed["exit"], placed["stderr"][-200:], owner["stdout"].strip())
    return 0 if unpacked["exit"] == 0 and placed["exit"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
