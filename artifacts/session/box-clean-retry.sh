#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
CP=/srv/packages/steam-library/steamapps/compatdata/1422450
echo "--- stale processes ---"
pgrep -af "deadworks|wineserver|proton|winedevice" | head -10
pkill -u alacrity -f deadworks || true
pkill -u alacrity -f "Proton 9.0" || true
sleep 2
ls -ld "$CP" "$CP/pfx"
ls "$CP/pfx.lock" 2>/dev/null && echo "pfx.lock present" || echo "no pfx.lock"
echo "--- direct proton run ---"
cd "$G" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH="$CP" SteamAppId=1422450 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated +map dl_midtown -port 27139 > /tmp/dw7.out 2>&1 &
sleep 40
ss -lun | grep 27139 || echo "no udp 27139"
echo "--- out ---"
tail -12 /tmp/dw7.out
date -u +%H:%M:%S
