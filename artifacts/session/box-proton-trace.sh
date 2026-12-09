#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
cd "$G" || exit 1
rm -f /tmp/proton-deadworks.log
timeout 60 runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 PROTON_LOG=1 PROTON_LOG_DIR=/tmp \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -console +map dl_midtown -port 27130 > /tmp/deadworks.out 2>&1
echo "return=$?"
echo "--- stdout/stderr ---"
tail -6 /tmp/deadworks.out
echo "--- proton log ---"
ls -l /tmp/steam-*.log 2>/dev/null | tail -2
LOG=$(ls -t /tmp/steam-*.log 2>/dev/null | head -1)
if [ -n "$LOG" ]; then
  grep -nE "err:module|not found|steamclient|steam_api|Unhandled|Fatal|failed" "$LOG" | head -20
  echo "--- log tail ---"
  tail -15 "$LOG"
fi
echo "--- install logs ---"
ls -l game/citadel/console.log 2>/dev/null || echo "no console.log"
ls -lt game/bin/win64/*.dmp game/*.dmp 2>/dev/null | head -3
date -u +%H:%M:%S
