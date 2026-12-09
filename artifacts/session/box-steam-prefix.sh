#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
CP=/srv/packages/steam-library/steamapps/compatdata/1422450
ls -d "$CP" || echo "no steam compatdata yet"
cd "$G" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH="$CP" \
  SteamAppId=1422450 SteamGameId=1422450 SteamClientLaunch=1 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -condebug +map dl_midtown -port 27136 > /tmp/deadworks4.out 2>&1 &
sleep 50
ss -lun | grep -E "27136" || echo "no udp listener"
grep -E "Steam|API" /tmp/deadworks4.out | tail -4
ls -l game/citadel/console.log 2>/dev/null && tail -12 game/citadel/console.log
pgrep -af deadworks | head -2
date -u +%H:%M:%S
