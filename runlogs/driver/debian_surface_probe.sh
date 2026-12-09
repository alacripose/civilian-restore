#!/bin/bash
# Runs on the Debian machine. Evidence of the visible surface on :0, nothing assumed.
set -u
export DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority
mkdir -p /home/alacrity/shots
echo "== geometry"; xdotool getdisplaygeometry 2>&1
echo "== xdpyinfo"; xdpyinfo 2>&1 | grep -E "dimensions|depth of root" | head -3
echo "== windows (xdotool)"
xdotool search --name "." 2>/dev/null | while read -r id; do
  name=$(xdotool getwindowname "$id" 2>/dev/null)
  geo=$(xdotool getwindowgeometry --shell "$id" 2>/dev/null | tr '\n' ' ')
  echo "$id | $name | $geo"
done | head -25
echo "== xwininfo tree"
xwininfo -root -children 2>&1 | sed -n '1,25p'
echo "== java/electron/python gui processes"
ps -eo pid,user,comm,args --sort=-%cpu 2>/dev/null | grep -Ei "java|electron|node|python|toast|freebuff|xvfb" | grep -v grep | head -12
echo "== appimage state"
ls -l /home/alacrity/apps 2>/dev/null | head -5
tail -5 /home/alacrity/shots/run.log 2>/dev/null
echo "== capture"
scrot /home/alacrity/shots/surface-$(date -u +%Y%m%dT%H%M%SZ).png 2>&1
ls -lt /home/alacrity/shots | head -5
