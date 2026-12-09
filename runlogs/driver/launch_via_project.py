"""Start the live tree through the project's own launch_server and report.

    python3 launch_via_project.py
"""
import json
import os
import sys
from pathlib import Path

PROJECT = "/srv/deadlock-classic/project/deadlock-classic"
TREE = "/srv/packages/steam-library/steamapps/common/Deadlock"
STORE = "/srv/deadlock-classic/state/deadlock-classic"
RUN = Path("/home/alacrity/civilian-restore/runlogs/nocomeback")
PORT = 27117

os.environ["DOTNET_ROOT"] = "Z:/home/alacrity/.dotnet-win"
os.environ["DEADLOCK_CLASSIC_STORE"] = STORE
sys.path.insert(0, PROJECT)

import classic.session as session  # noqa: E402


def main() -> int:
    print("module", session.__file__)
    print("proton", session._proton())
    Path(STORE, "nocomeback.log").unlink(missing_ok=True)
    try:
        started = session.launch_server(TREE, PORT, "dl_midtown", RUN / "project.log", timeout_s=90)
    except Exception as caught:  # noqa: BLE001
        print("refusal", type(caught).__name__, str(caught)[:1800])
        return 1
    print("started", json.dumps({key: started[key] for key in ("pid", "port", "udp")}, default=str))
    print("command", " ".join(started["command"])[:400])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
