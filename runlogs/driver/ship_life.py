"""Put the civilian-life module on the machine where the desk looks for it, and restart the desk.

The module is the openlock_modern project's own file, copied as-is; the desk's feature module is the
patched copy from popit-shell. A unit restart is a launcher step and rides the carrier.

    python runlogs/driver/ship_life.py
"""
import pathlib
import sys

sys.path.insert(0, "runlogs/driver")

import carrier  # noqa: E402

LIFE = pathlib.Path("C:/Users/ala/Documents/openlock_modern/tools/cua_civilian.py")
REMOTE_LIFE = "/home/alacrity/Documents/openlock_modern/tools/cua_civilian.py"
FEATURES = pathlib.Path("F:/Documents/popit-shell/civilian_features.py")
REMOTE_FEATURES = "/srv/popit-shell/civilian_features.py"


def main() -> int:
    made = carrier.ssh(f"mkdir -p {pathlib.PurePosixPath(REMOTE_LIFE).parent}", timeout=60)
    life = carrier.put(REMOTE_LIFE, LIFE.read_text(encoding="utf-8"), "644")
    features = carrier.put(REMOTE_FEATURES, FEATURES.read_text(encoding="utf-8"), "644")
    print("dir", made["exit"], "life", life["exit"], "features", features["exit"])

    ready = carrier.ssh(
        f"chown -R alacrity:alacrity /home/alacrity/Documents/openlock_modern; "
        f"chown root:root {REMOTE_FEATURES}; "
        f"cd /srv/popit-shell && .venv/bin/python -c "
        f"'import civilian_features as c; print(\"paths\", [str(p) for p in c.FAMILY_LIFE_PATHS])'; "
        f"systemctl restart popit-desk; sleep 6; systemctl is-active popit-desk; "
        f"curl -sS -m 6 -o /dev/null -w 'toast=%{{http_code}}\\n' http://127.0.0.1:5207/api/toast",
        timeout=240)
    print("ready", ready["exit"])
    print(ready["stdout"])
    if ready["stderr"].strip():
        print("-- stderr --")
        print(ready["stderr"][-800:])
    return 0 if ready["exit"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
