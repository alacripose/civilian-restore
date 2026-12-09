#!/bin/sh
set -e
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority xdotool mousemove 640 477 click 1
sleep 2
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority xdotool mousemove 577 583 click 1
sleep 8
import -window root /tmp/proton-start.png
sleep 20
ls /srv/packages/steam-library/steamapps/ | head -8
du -sm /srv/packages/steam-library/steamapps 2>/dev/null
date -u +%H:%M:%S
