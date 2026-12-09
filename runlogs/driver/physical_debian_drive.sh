#!/bin/bash
# Runs on the physical Debian machine. Drives the Freebuff Desktop window with real pointer events
# and captures every state it reaches. Nothing here reads a database: the window is the evidence.
set -u
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
SHOTS=/home/alacrity/shots
mkdir -p "$SHOTS"

win=$(xdotool search --name "Freebuff Desktop" 2>/dev/null | head -1)
echo "== window"; echo "id=$win"
xdotool getwindowgeometry --shell "$win" 2>/dev/null | tr '\n' ' '; echo
xdotool windowactivate --sync "$win" 2>/dev/null || xdotool windowfocus "$win" 2>/dev/null
xdotool windowraise "$win" 2>/dev/null
sleep 1
import -window root "$SHOTS/${STAMP}-01-signin.png"

echo "== click Continue in browser"
xdotool mousemove --window "$win" 512 418
xdotool click 1
sleep 6
import -window root "$SHOTS/${STAMP}-02-after-click.png"

echo "== windows after click"
xdotool search --name "." 2>/dev/null | while read -r id; do
  name=$(xdotool getwindowname "$id" 2>/dev/null)
  case "$name" in
    Qt*|pcmanfm*|LXQt*|xdg-*) continue ;;
  esac
  [ -n "$name" ] || continue
  echo "$id | $name | $(xdotool getwindowgeometry --shell "$id" 2>/dev/null | tr '\n' ' ')"
done | head -12

echo "== what the app asks for (log, last lines naming a url or code)"
grep -aioE "https://[a-z0-9./?=_&%-]+|code[: ]+[A-Z0-9-]{4,}" "$SHOTS/freebuff2.log" 2>/dev/null | tail -10

echo "== scroll the surface and capture"
xdotool mousemove --window "$win" 512 400
xdotool click --repeat 5 --delay 120 5
sleep 2
import -window root "$SHOTS/${STAMP}-03-scrolled.png"
ls -l "$SHOTS" | tail -5
