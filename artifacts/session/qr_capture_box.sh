#!/bin/sh
set -u
OUT=/srv/deadlock-classic/qr/steam-live.png
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
while true; do
  if import -window root /tmp/steam-now.png 2>/dev/null; then
    convert /tmp/steam-now.png -crop 200x200+620+270 +repage "$OUT" 2>/dev/null || true
  fi
  sleep 2
done
