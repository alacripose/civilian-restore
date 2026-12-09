#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
CP=/srv/packages/steam-library/steamapps/compatdata/1422450
echo "--- previous stdout ---"
tail -20 /tmp/deadworks5.out 2>/dev/null
rm -f /tmp/proton-seh /tmp/steam-1422450.log
cd "$G" || exit 1
timeout 45 runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH="$CP" SteamAppId=1422450 SteamGameId=1422450 \
  PROTON_LOG=1 PROTON_LOG_DIR=/tmp PROTON_LOG_FILE=/tmp/proton-seh WINEDEBUG=+seh \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated +map dl_midtown -port 27138 > /tmp/deadworks6.out 2>&1
echo "rc=$?"
echo "--- proton log ---"
ls -l /tmp/proton-seh 2>/dev/null && grep -nE "seh:.*exception|Unhandled|err:module|fixme:.*steam" /tmp/proton-seh | tail -12 && tail -18 /tmp/proton-seh
echo "--- stdout ---"
tail -10 /tmp/deadworks6.out
date -u +%H:%M:%S
