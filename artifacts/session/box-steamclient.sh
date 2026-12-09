#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
echo "--- prior proton logs mentioning steamclient ---"
for f in /tmp/steam-*.log /tmp/proton-*.log; do [ -f "$f" ] || continue; echo "== $f"; grep -nE "steamclient|steam_api|SteamAPI|SteamClient" "$f" | head -8; done
ls -la /home/alacrity/.steam/debian-installation/ | grep -i "pipe\|registry" || true
echo "--- run with SteamClientLaunch=1 ---"
cd "$G" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 SteamClientLaunch=1 SteamEnv=1 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -condebug +map dl_midtown -port 27134 > /tmp/deadworks3.out 2>&1 &
sleep 45
ss -lun | grep -E "27134" || echo "no udp listener"
tail -6 /tmp/deadworks3.out
ls -l game/citadel/console.log 2>/dev/null && tail -10 game/citadel/console.log
pgrep -af deadworks | head -2
date -u +%H:%M:%S
