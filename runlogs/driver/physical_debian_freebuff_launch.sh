#!/bin/bash
# Runs on the physical Debian machine: fetch the Linux Desktop build, launch on :0 as alacrity, capture.
set -u
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
mkdir -p /home/alacrity/apps /home/alacrity/shots
if [ ! -s /home/alacrity/apps/Freebuff.AppImage ]; then
  echo "== downloading"
  curl -sL --retry 3 -m 900 -o /home/alacrity/apps/Freebuff.AppImage \
    "https://freebuff.com/api/desktop/download/linux-appimage"
fi
ls -l /home/alacrity/apps/Freebuff.AppImage
file /home/alacrity/apps/Freebuff.AppImage | head -1
chmod +x /home/alacrity/apps/Freebuff.AppImage
chown -R alacrity:alacrity /home/alacrity/apps /home/alacrity/shots
echo "== launching"
su alacrity -c 'cd /home/alacrity && DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority nohup ./apps/Freebuff.AppImage --appimage-extract-and-run --no-sandbox > /home/alacrity/shots/freebuff.log 2>&1 &'
sleep 40
echo "== windows"
xdotool search --name "." 2>/dev/null | while read -r id; do
  name=$(xdotool getwindowname "$id" 2>/dev/null)
  case "$name" in
    *Freebuff*|*freebuff*|*Popit*|*popit*|*Desk*|*desk*)
      geo=$(xdotool getwindowgeometry --shell "$id" 2>/dev/null | tr '\n' ' ')
      echo "$id | $name | $geo" ;;
  esac
done | head -12
echo "== capture root"
import -window root /home/alacrity/shots/physical-root.png 2>&1
echo "== log"
tail -25 /home/alacrity/shots/freebuff.log 2>/dev/null
ls -l /home/alacrity/shots
