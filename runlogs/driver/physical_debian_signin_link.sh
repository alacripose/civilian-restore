#!/bin/bash
# Runs on the physical Debian machine. Clicks "Copy sign-in link" and reads what the app put on the
# clipboard, so the owner can finish the sign-in on any browser.
set -u
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
SHOTS=/home/alacrity/shots
win=$(xdotool search --name "Freebuff Desktop" 2>/dev/null | head -1)
echo "window=$win"
xdotool windowactivate --sync "$win" 2>/dev/null || true
xdotool mousemove --window "$win" 512 418
xdotool click 1
sleep 2
import -window root "$SHOTS/${STAMP}-04-copied.png"
echo "== clipboard"
if command -v xclip >/dev/null; then
  xclip -selection clipboard -o 2>/dev/null
elif command -v xsel >/dev/null; then
  xsel --clipboard --output 2>/dev/null
else
  echo "no-clipboard-reader"
fi
echo
echo "== firefox window"
fid=$(xdotool search --name "firefox" 2>/dev/null | head -1)
echo "firefox=$fid"
if [ -n "$fid" ]; then
  xdotool windowsize "$fid" 1000 700 2>/dev/null
  xdotool windowmove "$fid" 0 0 2>/dev/null
  xdotool windowactivate --sync "$fid" 2>/dev/null || true
  sleep 2
  import -window root "$SHOTS/${STAMP}-05-firefox.png"
fi
echo "== log tail for the sign-in url"
grep -aioE "https://[a-z0-9./?=_&%:-]+" "$SHOTS/freebuff2.log" 2>/dev/null | sort -u | tail -6
ls -lt "$SHOTS" | head -4
