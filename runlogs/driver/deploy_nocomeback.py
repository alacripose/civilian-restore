"""Install the no-comeback plugin on the machine and prove it applies on that server.

    python runlogs/driver/deploy_nocomeback.py

The install and the engine launch are launcher steps and ride the carrier as root; the file that
reaches the machine was carried by the driver's own fs.write.
"""
import sys
import time

sys.path.insert(0, "runlogs/driver")

import carrier  # noqa: E402

STAGE = "/home/alacrity/civilian-restore/runlogs/nocomeback/plugin.dll"
DEST = "/srv/packages/deadlock-win/Deadlock/game/bin/win64/managed/plugins/DeadlockClassic.NoComeback.dll"
LOG = "/srv/deadlock-classic/state/deadlock-classic/nocomeback.log"
ROOT = "/srv/packages/deadlock-win/Deadlock"
ENV = (
    "HOME=/home/alacrity DISPLAY=:99 SteamAppId=1422450 SteamGameId=1422450 "
    "SteamAppUser=alacriprime STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation "
    "STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic STEAM_COMPAT_MOUNTS=/mnt/d "
    "PROTON_USE_XALIA=0 WINEDEBUG=-all "
    "DEADLOCK_CLASSIC_STORE=/srv/deadlock-classic/state/deadlock-classic"
)
ARGS = (
    "-dedicated -insecure -game citadel -allow-no-lobby-connect +map dl_midtown "
    "+sv_cheats 1 -port 27117"
)


def ssh(command, timeout=180):
    row = carrier.ssh(command, timeout=timeout)
    print("EXIT", row["exit"], "|", command.split("&&")[0][:90])
    if (row.get("stdout") or "").strip():
        print(row["stdout"].strip()[:2000])
    if (row.get("stderr") or "").strip():
        print("-- stderr --")
        print(row["stderr"].strip()[-1200:])
    return row


def main() -> int:
    ssh(f"install -m 644 {STAGE} {DEST} && sha256sum {DEST}")

    launch = (
        f"cd {ROOT} && rm -f {LOG} /tmp/nocomeback.pid && "
        "nohup setsid sh -c 'echo $$ > /tmp/nocomeback.pid; "
        f"exec runuser -u alacrity -- env {ENV} /opt/ge/GE-Proton11-14-x86_64/proton run "
        f"./game/bin/win64/deadworks.exe {ARGS}' > /tmp/nocomeback-server.log 2>&1 & "
        "sleep 3; cat /tmp/nocomeback.pid"
    )
    started = ssh(launch, timeout=120)
    pid = (started.get("stdout") or "").strip().splitlines()[-1] if started.get("stdout") else ""
    if not pid.isdigit():
        print("NO PID")
        return 1

    body = ""
    for _ in range(60):
        row = carrier.ssh(f"test -f {LOG} && cat {LOG} || echo WAITING", timeout=60)
        body = (row.get("stdout") or "").strip()
        if body and not body.endswith("WAITING"):
            break
        time.sleep(5)

    print("PLUGIN LOG")
    print(body[:4000])

    ssh(f"kill -TERM -{pid} 2>/dev/null; sleep 8; ps -eo args | grep -c '[d]eadworks.exe'; tail -6 /tmp/nocomeback-server.log", timeout=120)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
