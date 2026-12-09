
ps -o pid,user,args -p $(pgrep -x x11vnc) 2>/dev/null | tail -1
echo "== listen"; ss -ltnp 2>/dev/null | grep 5900 || echo no-listener
echo "== authfile"; ls -l /root/.vnc/view.pass 2>/dev/null || echo no-authfile
echo "== log"; tail -20 /var/log/cua-vnc.log 2>/dev/null | grep -iE "auth|password|listening|port" | tail -4
