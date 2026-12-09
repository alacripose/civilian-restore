#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
cd "$G" || exit 1
rm -f game/citadel/console.log
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -condebug +map dl_midtown -port 27132 -netconport 27133 > /tmp/deadworks2.out 2>&1 &
sleep 45
ss -lun | grep -E "27132|27133" || echo "no udp listener"
ss -ltn | grep 27133 || echo "no netcon tcp"
tail -5 /tmp/deadworks2.out
ls -l game/citadel/console.log 2>/dev/null && tail -12 game/citadel/console.log
pgrep -af deadworks | head -2
date -u +%H:%M:%S
