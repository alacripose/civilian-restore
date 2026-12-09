#!/bin/sh
set -e
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
a=$(du -sm /srv/packages/steam-library/steamapps/downloading 2>/dev/null | cut -f1)
sleep 30
b=$(du -sm /srv/packages/steam-library/steamapps/downloading 2>/dev/null | cut -f1)
echo "downloading ${a}M -> ${b}M in 30s"
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority /usr/games/steam steam://install/2805730 >>/tmp/steam-proton.log 2>&1 || true
sleep 12
import -window root /tmp/proton-dialog.png
ls /srv/packages/steam-library/steamapps/ | head -8
date -u +%H:%M:%S
