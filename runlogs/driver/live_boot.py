"""Boot the live tree with the mod mounted and the plugin installed, read its record, stop it.

    python runlogs/driver/live_boot.py
"""
import json
import sys
import time

sys.path.insert(0, "F:/Documents/popit-shell")

from tools.cua_devkit.debian import Debian  # noqa: E402

A = "/srv/packages/steam-library/steamapps/common/Deadlock"
RUN = "/home/alacrity/civilian-restore/runlogs/nocomeback"
STORE = "/srv/deadlock-classic/state/deadlock-classic"
LOG = f"{STORE}/nocomeback.log"
SERVER_LOG = f"{RUN}/live.log"
PIDFILE = f"{RUN}/live.pid"

STOP = "python3 /home/alacrity/civilian-restore/runlogs/driver/stop_servers.py"

ENV = (
    "HOME=/home/alacrity DISPLAY=:0 SteamAppId=1422450 SteamGameId=1422450 SteamAppUser=alacriprime "
    "STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation "
    "STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic PROTON_USE_XALIA=0 WINEDEBUG=-all "
    f"DOTNET_ROOT=Z:/home/alacrity/.dotnet-win DEADLOCK_CLASSIC_STORE={STORE}"
)


def call(kit, command, timeout=90000, show=False):
    answer = kit._driver("shell.exec", {"command": command, "timeout_ms": timeout})
    result = answer.get("result") or {}
    print(json.dumps({"task": answer.get("task_id"), "status": answer.get("status"),
                      "exit": result.get("exit")}))
    if show:
        print((result.get("stdout") or "").strip()[:800])
    return result


def main() -> int:
    kit = Debian()

    call(kit, STOP, 60000)
    call(kit, f"rm -f {LOG} {PIDFILE} {SERVER_LOG}")
    launch = (
        f"cd {A} && nohup setsid sh -c 'echo $$ > {PIDFILE}; exec env {ENV} "
        "/opt/ge/GE-Proton11-14-x86_64/proton run ./game/bin/win64/deadworks.exe -dedicated -insecure "
        "-game citadel +map dl_midtown +sv_cheats 1 -port 27117' "
        f"> {SERVER_LOG} 2>&1 < /dev/null & sleep 25; "
        "ps -eo pid=,args= | grep deadworks.exe | grep -v grep | wc -l"
    )
    call(kit, launch, 120000, show=True)
    call(kit, "test -f /srv/deadlock-classic/state/deadlock-classic/nocomeback.log && echo have-log || echo no-log")

    body = ""
    for _ in range(12):
        result = call(kit, f"test -f {LOG} && cat {LOG} || echo WAITING", 40000)
        body = (result.get("stdout") or "").strip()
        if body and body != "WAITING":
            break
        body = ""
        time.sleep(12)

    print("PLUGIN LOG")
    print(body[:2600] if body else "absent")
    call(kit, f"echo minidumps=$(grep -a -c minidumps {SERVER_LOG}); echo managed=$(grep -a -c managed {SERVER_LOG}); "
              f"tail -3 {SERVER_LOG} | cut -c1-120", 40000, show=True)
    call(kit, STOP, 60000, show=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
