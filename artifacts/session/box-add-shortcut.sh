#!/bin/sh
set -e
S=/home/alacrity/.steam/debian-installation
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
runuser -u alacrity -- env HOME=/home/alacrity /usr/games/steam -shutdown || true
sleep 8
pkill -u alacrity -f steamwebhelper || true
sleep 2
cp /tmp/make_shortcut.py /tmp/ms.py
chmod 644 /tmp/ms.py
python3 /tmp/ms.py
chown -R alacrity:alacrity "$S/userdata/1919245706/config/shortcuts.vdf"
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority setsid /usr/games/steam >>/tmp/steam-4.log 2>&1 &
sleep 50
ls -l "$S/userdata/1919245706/config/shortcuts.vdf"
grep -c "Deadworks" /tmp/steam-4.log || true
date -u +%H:%M:%S
