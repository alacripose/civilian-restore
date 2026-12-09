"""Start a server tree through the project's launch_server and leave it up.

    python3 start_server.py <tree> <port>
"""
import json
import os
import sys
from pathlib import Path

PROJECT = "/srv/deadlock-classic/project/deadlock-classic"
STORE = "/srv/deadlock-classic/state/deadlock-classic"
RUN = Path("/home/alacrity/civilian-restore/runlogs/nocomeback")

os.environ["DOTNET_ROOT"] = "Z:/home/alacrity/.dotnet-win"
os.environ["DEADLOCK_CLASSIC_STORE"] = STORE
os.environ["DEADLOCK_CLASSIC_DOTNET_ROOT"] = "Z:/home/alacrity/.dotnet-win"
sys.path.insert(0, PROJECT)

import classic.session as session  # noqa: E402


def main() -> int:
    tree, port = sys.argv[1], int(sys.argv[2])
    Path(STORE, "nocomeback.log").unlink(missing_ok=True)
    try:
        started = session.launch_server(tree, port, "dl_midtown", RUN / "server-live.log", timeout_s=120)
    except Exception as caught:  # noqa: BLE001
        print("refusal", type(caught).__name__, str(caught)[:1500])
        return 1
    print("started", json.dumps({key: started[key] for key in ("pid", "port", "udp")}, default=str))
    print("log", started["log"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
