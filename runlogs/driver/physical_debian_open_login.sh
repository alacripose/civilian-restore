#!/bin/bash
# Runs on the physical Debian machine. Opens the sign-in launch link in its own Firefox and captures
# the page, so sign-in happens on the machine's visible surface.
set -u
export DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority
LINK=$(xclip -selection clipboard -o 2>/dev/null)
echo "link=$LINK"
if [ -z "$LINK" ]; then echo "no-link"; exit 1; fi
su alacrity -s /bin/bash -c "export HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority; nohup firefox-esr '$LINK' >/home/alacrity/shots/firefox-login.log 2>&1 &"
sleep 12
fid=$(xdotool search --name "firefox|Firefox|Mozilla" 2>/dev/null | head -1)
echo "firefox=$fid"
if [ -n "$fid" ]; then
  xdotool windowmap "$fid" 2>/dev/null
  xdotool windowsize "$fid" 1024 730 2>/dev/null
  xdotool windowmove "$fid" 0 0 2>/dev/null
  xdotool windowraise "$fid" 2>/dev/null
  xdotool windowactivate --sync "$fid" 2>/dev/null || true
fi
sleep 3
import -window root /home/alacrity/shots/login-page.png 2>&1
echo "== keyboard focus check: type nothing, just report the window under the pointer"
xdotool getmouselocation 2>&1
ls -l /home/alacrity/shots/login-page.png 2>/dev/null
