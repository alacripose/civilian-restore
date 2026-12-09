#!/bin/sh
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority xdotool mousemove 574 451 click 1 || true
sleep 60
ss -lun | grep -E "27122|27115" || echo "no udp server port yet"
pgrep -af "deadlock.exe" | head -2
import -window root /tmp/steam-ded2.png
date -u +%H:%M:%S
