#!/bin/sh
set -e
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
pkill -u alacrity -f firefox-esr || true
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority /usr/games/steam -shutdown || true
sleep 12
pkill -u alacrity -f steamwebhelper || true
sleep 2
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority setsid /usr/games/steam >>/tmp/steam-3.log 2>&1 &
sleep 45
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority /usr/games/steam steam://install/1422450 >>/tmp/steam-install.log 2>&1 || true
sleep 15
import -window root /tmp/install-dialog2.png
date -u +%H:%M:%S
grep -E '"path"' /home/alacrity/.steam/debian-installation/steamapps/libraryfolders.vdf
