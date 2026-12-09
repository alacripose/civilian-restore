#!/bin/sh
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  /usr/games/steam -applaunch 1422450 -game citadel -insecure -dedicated -console +map dl_midtown -port 27122 -nosound -novid >/tmp/steam-launch-ded.log 2>&1 &
sleep 75
ss -lun | grep -E "27122|27115" || echo "no udp server port"
pgrep -af "deadlock.exe|deadworks" | head -3
import -window root /tmp/steam-ded.png
tail -5 /tmp/steam-launch-ded.log
date -u +%H:%M:%S
