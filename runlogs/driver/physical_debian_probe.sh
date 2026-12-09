#!/bin/bash
# Runs on the physical Debian machine over ssh. Evidence only, nothing assumed about its surface.
set -u
echo "== host"; hostname; uname -a | head -1; uptime | head -1
echo "== sessions"; loginctl list-sessions --no-legend 2>&1 | head -5
echo "== displays"; ls /tmp/.X11-unix 2>/dev/null; who 2>/dev/null | head -5
for d in :0 :1; do
  echo "== display $d"
  DISPLAY=$d XAUTHORITY=/home/alacrity/.Xauthority xdotool getdisplaygeometry 2>&1
  DISPLAY=$d XAUTHORITY=/home/alacrity/.Xauthority xdotool search --name "." 2>/dev/null | while read -r id; do
    printf '%s | %s | ' "$id" "$(DISPLAY=$d XAUTHORITY=/home/alacrity/.Xauthority xdotool getwindowname "$id" 2>/dev/null)"
    DISPLAY=$d XAUTHORITY=/home/alacrity/.Xauthority xdotool getwindowgeometry --shell "$id" 2>/dev/null | tr '\n' ' '
    echo
  done | head -15
done
echo "== desktop processes"; ps -eo pid,user,comm --sort=-%mem 2>/dev/null | head -12
echo "== freebuff install"; ls -d /home/alacrity/.config/freebuff-desktop /opt/*freebuff* /usr/share/applications/*freebuff* 2>/dev/null
find /home/alacrity -maxdepth 3 -iname "*freebuff*" 2>/dev/null | head -5
echo "== browsers and tools"; for b in xdotool wmctrl scrot import chromium firefox; do command -v $b >/dev/null && echo have:$b; done
echo "== capture"
DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority scrot /tmp/physical-surface.png 2>&1
ls -l /tmp/physical-surface.png 2>/dev/null
