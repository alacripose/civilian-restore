#!/bin/bash
# Runs on the Debian machine: fetch the Linux Desktop build, launch it on :0 as alacrity, capture.
set -u
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
cd /home/alacrity || exit 1
mkdir -p apps shots
if [ ! -s apps/Freebuff.AppImage ]; then
  echo "== download"
  curl -sL -m 600 -o apps/Freebuff.AppImage "https://freebuff.com/api/desktop/download/linux-appimage"
fi
ls -l apps/Freebuff.AppImage
file apps/Freebuff.AppImage | head -1
chmod +x apps/Freebuff.AppImage
chown -R alacrity:alacrity apps shots
echo "== launch"
su alacrity -c 'cd /home/alacrity && DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority nohup ./apps/Freebuff.AppImage --no-sandbox --appimage-extract-and-run > shots/run.log 2>&1 &'
sleep 30
echo "== windows"
xdotool search --onlyvisible --name ".*" 2>/dev/null | while read -r id; do
  echo "$id $(xdotool getwindowname "$id" 2>/dev/null)"
done | head -20
echo "== capture"
scrot /home/alacrity/shots/shot1.png 2>&1 || import -window root /home/alacrity/shots/shot1.png 2>&1
ls -l shots
echo "== log tail"
tail -25 shots/run.log
