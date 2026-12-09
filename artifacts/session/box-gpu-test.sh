#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
echo "--- gpu ---"
ls /dev/dri 2>/dev/null || echo "no /dev/dri"
command -v vulkaninfo >/dev/null && vulkaninfo --summary 2>/dev/null | head -8 || echo "no vulkaninfo"
echo "--- stale wine ---"
pgrep -af "wineserver|deadworks|services.exe" | head -5 || echo none
pkill -u alacrity -f wineserver || true
pkill -u alacrity -f deadworks || true
sleep 2
cd "$G" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 PROTON_USE_WINED3D=1 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated +map dl_midtown -port 27140 > /tmp/dw8.out 2>&1 &
sleep 45
ss -lun | grep 27140 || echo "no udp 27140"
echo "--- out (tail) ---"
tail -15 /tmp/dw8.out
ls -l game/citadel/console.log 2>/dev/null || echo "no console.log"
date -u +%H:%M:%S
