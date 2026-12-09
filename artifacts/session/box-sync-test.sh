#!/bin/sh
G=/srv/packages/deadlock-win/Deadlock
[ -x "$G/game/bin/win64/deadworks.exe" ] || G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
echo "using $G"
cd "$G" || exit 1
rm -f game/citadel/console.log
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 \
  PROTON_NO_ESYNC=1 PROTON_NO_FSYNC=1 WINEESYNC=0 WINEFSYNC=0 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -condebug +map dl_midtown -port 27156 -nosound > /tmp/dw-sync.out 2>&1 &
sleep 55
ss -lun | grep 27156 || echo "no udp 27156"
tail -6 /tmp/dw-sync.out
ls -l game/citadel/console.log 2>/dev/null && tail -8 game/citadel/console.log
pgrep -af deadworks | head -2
date -u +%H:%M:%S
