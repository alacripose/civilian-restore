G=/srv/packages/steam-library/steamapps/common/Deadlock
GE=/opt/ge/GE-Proton11-14-x86_64/proton
cd "$G" || exit 1
setsid runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422460 SteamGameId=1422460 \
  "$GE" run ./game/bin/win64/deadlock.exe -noassert -insecure -DANGER_MODE_ignore_schema_mismatches \
  -game citadel -allow-no-lobby-connect +tv_enable 0 +citadel_upload_replay_enabled 0 -dedicated \
  -convars_visible_by_default -allow_no_lobby_connect -noassert +map dl_midtown \
  +exec citadel_botmatch_practice_6v6_hard citadel_solo_bot_match true -port 27115 \
  > /tmp/ge-run2.out 2>&1 < /dev/null &
disown 2>/dev/null || true
echo "launched"
sleep 90
ss -lun | grep 27115 || echo NO27115
pgrep -af "deadlock.exe" | head -2 | cut -c1-120
echo "=== out ==="
tail -8 /tmp/ge-run2.out
echo "=== console ==="
tail -6 game/citadel/console.log 2>/dev/null
date -u +%H:%M:%S
