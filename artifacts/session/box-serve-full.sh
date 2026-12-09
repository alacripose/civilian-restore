#!/bin/sh
G=/srv/packages/deadlock-win/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
R=/srv/deadlock-classic/project/deadlock-classic
mkdir -p "$G/game/citadel/addons"
cp "$R/dist/deadlock_classic_dir.vpk" "$G/game/citadel/addons/pak03_dir.vpk"
chown -R alacrity:alacrity /srv/packages/deadlock-win
ls -l "$G/game/bin/win64/deadworks.exe" "$G/game/citadel/maps/dl_midtown.vpk"
cd "$G" || exit 1
rm -f game/citadel/console.log
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422450 SteamGameId=1422450 \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated -condebug -netconport 28001 +map dl_midtown -port 27150 -nosound +tv_enable 0 > /tmp/dw-full.out 2>&1 &
sleep 60
echo "--- listener ---"
ss -lun | grep 27150 || echo "no udp 27150"
ss -ltn | grep 28001 || echo "no netcon 28001"
echo "--- proc ---"
pgrep -af deadworks | head -2
echo "--- out tail ---"
tail -8 /tmp/dw-full.out
echo "--- console.log ---"
ls -l game/citadel/console.log 2>/dev/null && tail -15 game/citadel/console.log
date -u +%H:%M:%S
