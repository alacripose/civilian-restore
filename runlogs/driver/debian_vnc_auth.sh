#!/bin/bash
# Runs on the physical Debian machine. The running x11vnc had `-nopw`: loopback-only, but any local
# process could attach to the owner's desktop with no credential at all. This restarts it with a VNC
# password file and keeps `-localhost`, so the only way in is an authenticated ssh tunnel.
set -u
export DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority
mkdir -p /root/.vnc
chmod 700 /root/.vnc
if [ ! -s /root/.vnc/view.pass ]; then
  PW=$(openssl rand -hex 12)
  x11vnc -storepasswd "$PW" /root/.vnc/view.pass >/dev/null 2>&1
  printf '%s' "$PW" > /root/.vnc/view.txt
  chmod 600 /root/.vnc/view.pass /root/.vnc/view.txt
  unset PW
fi
echo "== auth file"; ls -l /root/.vnc/view.pass /root/.vnc/view.txt
echo "== old process"; ps -o pid,args -p "$(pgrep -x x11vnc)" 2>/dev/null | tail -1
pkill -x x11vnc 2>/dev/null
sleep 1
setsid x11vnc -display :0 -auth /home/alacrity/.Xauthority -rfbport 5900 -localhost \
  -forever -shared -rfbauth /root/.vnc/view.pass -noxdamage -quiet \
  -o /var/log/cua-vnc.log >/dev/null 2>&1 < /dev/null &
sleep 2
echo "== new process"; ps -o pid,user,args -p "$(pgrep -x x11vnc)" 2>/dev/null | tail -1
echo "== listeners"; ss -ltnp 2>/dev/null | grep 5900 || echo no-listener
echo "== log tail"; tail -3 /var/log/cua-vnc.log 2>/dev/null
