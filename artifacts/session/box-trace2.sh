G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
cd "$G" || exit 1
rm -f /tmp/steam-1422450.log /tmp/dw-t2.out
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic SteamAppId=1422450 \
  PROTON_LOG=1 PROTON_LOG_DIR=/tmp WINEDEBUG=+loaddll,+seh \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated +map dl_midtown -port 27162 -nosound > /tmp/dw-t2.out 2>&1 &
sleep 40
LOG=$(ls -t /tmp/steam-*.log 2>/dev/null | head -1)
echo "log=$LOG"
grep "Loaded L" "$LOG" 2>/dev/null | tail -6
echo "--- exit ---"
grep -nE "ExitProcess|RtlExitUserProcess|seh:.*c000" "$LOG" | tail -6
tail -8 "$LOG" 2>/dev/null
ss -lun | grep 27162 || echo "no udp 27162"
date -u +%H:%M:%S
