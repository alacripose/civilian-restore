#!/bin/bash
# Runs on the physical Debian machine. Gets the sign-in link the app copied, and raises Firefox.
set -u
export DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority
if ! command -v xclip >/dev/null; then
  echo "== installing xclip"
  DEBIAN_FRONTEND=noninteractive apt-get -y -qq install xclip >/tmp/xclip-install.log 2>&1 || tail -3 /tmp/xclip-install.log
fi
echo "== clipboard"
xclip -selection clipboard -o 2>/dev/null || echo "clipboard-unreadable"
echo
echo "== raise firefox"
fid=$(xdotool search --name "firefox|Firefox" 2>/dev/null | head -1)
echo "firefox=$fid"
if [ -n "$fid" ]; then
  xdotool windowmap "$fid" 2>/dev/null
  xdotool windowraise "$fid" 2>/dev/null
  xdotool windowsize "$fid" 1024 700 2>/dev/null
  xdotool windowmove "$fid" 0 0 2>/dev/null
  xdotool windowactivate --sync "$fid" 2>/dev/null || true
  sleep 3
  import -window "$fid" /home/alacrity/shots/firefox-window.png 2>&1 || import -window root /home/alacrity/shots/firefox-window.png 2>&1
fi
echo "== app state"
import -window root /home/alacrity/shots/surface-now.png
ls -lt /home/alacrity/shots | head -4
