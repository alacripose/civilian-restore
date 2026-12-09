"""Start the server from a tree, wait for the plugin record, print it, stop the group.

    python3 boot_engine.py <tree> <port>
"""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

STORE = "/srv/deadlock-classic/state/deadlock-classic"
LOG = Path(STORE) / "nocomeback.log"
RUN = Path("/home/alacrity/civilian-restore/runlogs/nocomeback")
PROTON = "/opt/ge/GE-Proton11-14-x86_64/proton"


def main() -> int:
    tree = sys.argv[1]
    port = sys.argv[2]
    env = {
        "HOME": "/home/alacrity",
        "DISPLAY": ":0",
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "SteamAppId": "1422450",
        "SteamGameId": "1422450",
        "SteamAppUser": "alacriprime",
        "STEAM_COMPAT_CLIENT_INSTALL_PATH": "/home/alacrity/.steam/debian-installation",
        "STEAM_COMPAT_DATA_PATH": os.environ.get("DEADLOCK_CLASSIC_PREFIX",
                                                 "/home/alacrity/.proton/deadlock-classic"),
        "STEAM_COMPAT_MOUNTS": os.environ.get("DEADLOCK_CLASSIC_MOUNTS", "/mnt/d"),
        "PROTON_USE_XALIA": "0",
        "WINEDEBUG": "-all",
        "DOTNET_ROOT": "Z:/home/alacrity/.dotnet-win",
        "DEADLOCK_CLASSIC_STORE": STORE,
    }
    LOG.unlink(missing_ok=True)
    logfile = RUN / "engine.log"
    args = [PROTON, "run", "./game/bin/win64/deadworks.exe", "-dedicated", "-insecure",
            "-game", "citadel", "+map", "dl_midtown", "+sv_cheats", "1", "-port", port]
    with logfile.open("wb") as sink:
        proc = subprocess.Popen(args, cwd=tree, env=env, stdout=sink, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True)
    print("pid", proc.pid)

    body = ""
    for _ in range(20):
        time.sleep(10)
        if LOG.is_file():
            body = LOG.read_text(encoding="utf-8", errors="replace").strip()
            break
        if proc.poll() is not None:
            print("exited", proc.returncode)
            break

    if body:
        record = json.loads(body)
        print("when", record["when"], "applied", record["applied"], "of", record["targets"],
              "missing", record["missing"])
        for row in record["rows"]:
            print(row["name"], row["default"], row["before"], row["after"])
    else:
        print("no-record")
    print("alive", proc.poll() is None)
    print("log-lines", sum(1 for _ in logfile.open("rb")))

    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        pass
    time.sleep(3)
    print("stopped", proc.poll() is not None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
