#!/bin/sh
set -e
S=/home/alacrity/.steam/debian-installation
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority /usr/games/steam -shutdown || true
i=0
while pgrep -u alacrity -f "steam.sh|steamwebhelper|steam$" >/dev/null 2>&1 && [ $i -lt 30 ]; do sleep 2; i=$((i+1)); done
pkill -u alacrity -f steamwebhelper || true
sleep 3
pgrep -af "steam.sh" | head -2 || echo "steam stopped"
python3 /tmp/make_shortcut.py
ls -l "$S/userdata/1919245706/config/shortcuts.vdf"
chown -R alacrity:alacrity "$S/userdata/1919245706/config/shortcuts.vdf"
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority setsid /usr/games/steam >>/tmp/steam-5.log 2>&1 &
sleep 45
ls -l "$S/userdata/1919245706/config/shortcuts.vdf" 2>/dev/null || echo "shortcut file gone after steam start"
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority /usr/games/steam -applaunch 3618857204 >/tmp/applaunch.log 2>&1 || true
sleep 60
ss -lun | grep 27150 || echo "no udp 27150"
ss -ltn | grep 28001 || echo "no netcon 28001"
pgrep -af "deadworks" | head -2
tail -6 /tmp/applaunch.log
date -u +%H:%M:%S
