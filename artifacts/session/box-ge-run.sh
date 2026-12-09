G=/srv/packages/steam-library/steamapps/common/Deadlock
GE=/opt/ge/GE-Proton11-14-x86_64/proton
cd "$G" || exit 1
rm -f game/citadel/console.log
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  STEAM_COMPAT_CLIENT_INSTALL_PATH=/home/alacrity/.steam/debian-installation \
  STEAM_COMPAT_DATA_PATH=/home/alacrity/.proton/deadlock-classic \
  SteamAppId=1422460 SteamGameId=1422460 \
  "$GE" run ./game/bin/win64/deadlock.exe -noassert -insecure -DANGER_MODE_ignore_schema_mismatches -game citadel -allow-no-lobby-connect +tv_citadel_auto_record 0 +spec_replay_enable 0 +tv_enable 0 +citadel_upload_replay_enabled 0 -dedicated -convars_visible_by_default -allow_no_lobby_connect -noassert +map dl_midtown +exec sv_cheats true +exec citadel_botmatch_practice_6v6_hard citadel_solo_bot_match true -port 27115 > /tmp/ge-run.out 2>&1 &
sleep 75
echo "--- listener ---"
ss -lun | grep 27115 || echo "no udp 27115"
pgrep -af "deadlock.exe" | head -2
echo "--- console.log ---"
ls -l game/citadel/console.log 2>/dev/null && tail -25 game/citadel/console.log
echo "--- out ---"
tail -10 /tmp/ge-run.out
date -u +%H:%M:%S
