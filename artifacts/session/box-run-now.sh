G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
cd "$G" || exit 1
rm -f game/citadel/console.log
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic SteamAppId=1422450 SteamGameId=1422450 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -condebug +map dl_midtown -port 27160 -nosound > /tmp/dw-now.out 2>&1 &
sleep 55
ss -lun | grep 27160 || echo "no udp 27160"
pgrep -af deadworks | head -2
ls -l game/citadel/console.log 2>/dev/null && tail -12 game/citadel/console.log
date -u +%H:%M:%S
