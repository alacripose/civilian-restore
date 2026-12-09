"""Start a server tree with the proven arguments and leave it running.

    python3 start_simple.py <tree> <port>
"""
import os
import subprocess
import sys
from pathlib import Path

RUN = Path("/home/alacrity/civilian-restore/runlogs/nocomeback")
STORE = "/srv/deadlock-classic/state/deadlock-classic"
PROTON = "/opt/ge/GE-Proton11-14-x86_64/proton"


def main() -> int:
    tree, port = sys.argv[1], sys.argv[2]
    env = {
        "HOME": "/home/alacrity",
        "DISPLAY": ":0",
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "SteamAppId": "1422450",
        "SteamGameId": "1422450",
        "SteamAppUser": "alacriprime",
        "STEAM_COMPAT_CLIENT_INSTALL_PATH": "/home/alacrity/.steam/debian-installation",
        "STEAM_COMPAT_DATA_PATH": "/home/alacrity/.proton/deadlock-classic",
        "PROTON_USE_XALIA": "0",
        "WINEDEBUG": "-all",
        "DOTNET_ROOT": "Z:/home/alacrity/.dotnet-win",
        "DEADLOCK_CLASSIC_STORE": STORE,
    }
    Path(STORE, "nocomeback.log").unlink(missing_ok=True)
    argv = [PROTON, "run", "./game/bin/win64/deadworks.exe", "-dedicated", "-insecure",
            "-game", "citadel", "+map", "dl_midtown", "+sv_cheats", "1", "-port", port]
    sink = (RUN / "server-match.log").open("wb")
    proc = subprocess.Popen(argv, cwd=tree, env=env, stdout=sink, stderr=subprocess.STDOUT,
                            stdin=subprocess.DEVNULL, start_new_session=True)
    print("pid", proc.pid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
