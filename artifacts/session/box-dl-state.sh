#!/bin/sh
set -e
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
tail -12 /home/alacrity/.steam/debian-installation/logs/content_log.txt 2>/dev/null | cut -c1-200
echo ---
du -sm /srv/packages/steam-library/steamapps/downloading /srv/packages/steam-library/steamapps/common/Deadlock 2>/dev/null
echo ---
ls /srv/packages/steam-library/steamapps/common/Deadlock/game/bin/ 2>/dev/null | head
echo ---
import -window root /tmp/dl-state.png
date -u +%H:%M:%S
