#!/bin/bash
# Runs on the physical Debian machine. The first launch had HOME=/root, so Electron had no userData
# path; this one runs as alacrity with alacrity's HOME and XDG dirs, and captures what appears.
set -u
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
echo "== stop any half-started instance"
pkill -u alacrity -f Freebuff.AppImage 2>/dev/null; pkill -u alacrity -f appimage_extracted 2>/dev/null; sleep 2
mkdir -p /home/alacrity/.config /home/alacrity/.cache /home/alacrity/shots
chown -R alacrity:alacrity /home/alacrity/.config /home/alacrity/.cache /home/alacrity/shots
echo "== launch as alacrity with its own HOME"
su alacrity -s /bin/bash -c 'export HOME=/home/alacrity XDG_CONFIG_HOME=/home/alacrity/.config XDG_CACHE_HOME=/home/alacrity/.cache XDG_DATA_HOME=/home/alacrity/.local/share DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority; cd /home/alacrity && nohup ./apps/Freebuff.AppImage --appimage-extract-and-run --no-sandbox > /home/alacrity/shots/freebuff2.log 2>&1 &'
sleep 45
echo "== windows"
xdotool search --name "." 2>/dev/null | while read -r id; do
  name=$(xdotool getwindowname "$id" 2>/dev/null)
  case "$name" in
    Qt*|pcmanfm*|LXQt*|xdg-*) continue ;;
  esac
  [ -n "$name" ] || continue
  geo=$(xdotool getwindowgeometry --shell "$id" 2>/dev/null | tr '\n' ' ')
  echo "$id | $name | $geo"
done | head -12
echo "== electron processes"
pgrep -u alacrity -af freebuff | head -5
echo "== log"
grep -viE "appimage_extracted|resources/" /home/alacrity/shots/freebuff2.log 2>/dev/null | tail -20
echo "== capture"
import -window root /home/alacrity/shots/physical-root2.png 2>&1
ls -l /home/alacrity/shots/physical-root2.png 2>/dev/null
