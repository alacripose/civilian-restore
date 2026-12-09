"""Carry the no-comeback plugin onto the Debian server through the family devkit driver.

    python runlogs/driver/nocomeback_debian.py

Every act is one signed call: fs.write staged the bytes earlier, shell.exec installs them, starts the
server under GE-Proton, reads the plugin's own record and stops it by the pid it wrote.
"""
import json
import sys

sys.path.insert(0, "F:/Documents/popit-shell")

from tools.cua_devkit.debian import Debian  # noqa: E402

STAGE = "/home/alacrity/civilian-restore/runlogs/nocomeback/plugin.dll"
ROOT = "/srv/packages/steam-library/steamapps/common/Deadlock"
PLUGINS = f"{ROOT}/game/bin/win64/managed/plugins"
STORE = "/srv/deadlock-classic/state/deadlock-classic"
LOG = f"{STORE}/nocomeback.log"
SERVER_LOG = "/home/alacrity/civilian-restore/runlogs/nocomeback/server_proton.log"
PIDFILE = "/home/alacrity/civilian-restore/runlogs/nocomeback/server.pid"

ENV = (
    "HOME=/home/alacrity DISPLAY=:99 SteamAppId=1422450 SteamGameId=1422450 "
    "SteamAppUser=alacriprime "
    "STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation "
    "STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic "
    "PROTON_USE_XALIA=0 WINEDEBUG=-all DOTNET_ROOT=Z:/home/alacrity/.dotnet-win "
    f"DEADLOCK_CLASSIC_STORE={STORE}"
)

ARGS = ("-dedicated -insecure -game citadel -allow-no-lobby-connect "
        "+map dl_midtown +sv_cheats 1 -port 27117")


def call(kit, command, timeout=120000):
    answer = kit._driver("shell.exec", {"command": command, "timeout_ms": timeout})
    result = answer.get("result") or {}
    print(json.dumps({"task": answer.get("task_id"), "status": answer.get("status"),
                      "tls": answer.get("tls"), "exit": result.get("exit")}))
    out = (result.get("stdout") or "").strip()
    if out:
        print(out[-1500:])
    err = (result.get("stderr") or "").strip()
    if err:
        print("-- stderr --")
        print(err[-600:])
    return answer


def main() -> int:
    kit = Debian()

    call(kit, f"install -m 644 {STAGE} {PLUGINS}/DeadlockClassic.NoComeback.dll && "
              f"sha256sum {PLUGINS}/DeadlockClassic.NoComeback.dll")

    call(kit, f"rm -f {LOG} {PIDFILE} {SERVER_LOG}")

    launch = (
        f"cd {ROOT} && nohup setsid sh -c 'echo $$ > {PIDFILE}; exec env {ENV} "
        f"/opt/ge/GE-Proton11-14-x86_64/proton run ./game/bin/win64/deadworks.exe {ARGS}' "
        f"> {SERVER_LOG} 2>&1 < /dev/null & sleep 3; cat {PIDFILE}"
    )
    started = (call(kit, launch).get("result") or {}).get("stdout") or ""
    pid = started.strip().splitlines()[-1] if started.strip() else ""
    if not pid.isdigit():
        print("NO PID")
        return 1

    body = ""
    for _ in range(36):
        answer = kit._driver("shell.exec", {"command": f"test -f {LOG} && cat {LOG} || echo WAITING",
                                           "timeout_ms": 30000})
        body = ((answer.get("result") or {}).get("stdout") or "").strip()
        if body and not body.endswith("WAITING"):
            break
        if "WAITING" not in body:
            break
        import time
        time.sleep(10)

    print("PLUGIN LOG")
    print(body[:4000] if body else "absent")

    call(kit, f"grep -a -c 'managed' {SERVER_LOG}; "
              f"kill -TERM -- -{pid} 2>/dev/null; sleep 8; "
              f"ps -eo args | grep -c '[d]eadworks.exe'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
