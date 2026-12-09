#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
cd "$G" || exit 1
ls -l game/citadel/console.log 2>/dev/null
timeout 45 runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -console +map dl_midtown -port 27120 2>&1 | tail -25
echo "exit=$?"
date -u +%H:%M:%S
ls -l game/citadel/console.log 2>/dev/null
