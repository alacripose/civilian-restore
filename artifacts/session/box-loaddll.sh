G=/srv/packages/steam-library/steamapps/common/Deadlock
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
cd "$G" || exit 1
rm -f /tmp/steam-1422450.log
timeout 45 runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic SteamAppId=1422450 \
  PROTON_LOG=1 PROTON_LOG_DIR=/tmp WINEDEBUG=+loaddll,+seh \
  "$PROTON" run "game/bin/win64/deadworks.exe" -game citadel -insecure -dedicated +map dl_midtown -port 27161 -nosound > /tmp/dw-trace.out 2>&1
echo "rc=$?"
LOG=/tmp/steam-1422450.log
grep -n "Loaded L" "$LOG" 2>/dev/null | tail -8
echo "--- exit-ish lines ---"
grep -nE "ExitProcess|RtlExitUserProcess|seh:.*(c000|exception)" "$LOG" | tail -8
echo "--- tail ---"
tail -12 "$LOG"
date -u +%H:%M:%S
