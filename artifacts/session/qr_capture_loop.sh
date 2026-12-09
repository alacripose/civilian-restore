#!/bin/bash
set -u
OUT=/mnt/f/Documents/civilian-restore/artifacts/session/steam-live.png
while true; do
  WID=$(DISPLAY=:101 xwininfo -root -tree 2>/dev/null | awk '/"Sign in to Steam"/ {print $1; exit}')
  if [ -z "${WID:-}" ]; then WID=0x240000f; fi
  if DISPLAY=:101 import -window "$WID" /tmp/steam-live-window.png 2>/dev/null; then
    convert /tmp/steam-live-window.png -crop 250x250+445+110 +repage "$OUT" 2>/dev/null || true
  fi
  sleep 2
done
