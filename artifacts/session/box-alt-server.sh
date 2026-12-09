#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
find "$G/game" -maxdepth 3 -iname "*deadwork*" -o -maxdepth 3 -iname "*srv*" 2>/dev/null | head
cd "$G" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 \
  "$PROTON" run "game/bin/win64/deadlock.exe" -game citadel -insecure -dedicated -console +map dl_midtown -port 27121 -nosound -novid > /tmp/alt-server.log 2>&1 &
sleep 40
ss -lun | grep 27121 || echo "udp 27121 closed"
tail -6 /tmp/alt-server.log
pkill -u alacrity -f "deadlock.exe" || true
date -u +%H:%M:%S
