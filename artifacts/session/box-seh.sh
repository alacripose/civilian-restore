#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
CP=/srv/packages/steam-library/steamapps/compatdata/1422450
rm -f /tmp/steam-1422450.log
cd "$G" || exit 1
timeout 40 runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH="$CP" SteamAppId=1422450 SteamGameId=1422450 \
  PROTON_LOG=1 WINEDEBUG=+seh,+module \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated +map dl_midtown -port 27137 > /tmp/deadworks5.out 2>&1
echo "rc=$?"
echo "--- exceptions ---"
grep -nE "seh:.*(exception|Unhandled)|err:module|Unhandled exception" /tmp/steam-1422450.log | tail -15
echo "--- last 25 ---"
tail -25 /tmp/steam-1422450.log
echo "--- dumps ---"
find "$CP/pfx/drive_c" -name "*.dmp" -newermt "-20 min" 2>/dev/null | head -3
date -u +%H:%M:%S
