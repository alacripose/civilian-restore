echo "=== units ==="
systemctl list-units --type=service --state=running 2>/dev/null | grep -iE "popit|secure|toast|axis|shell" | head -8
echo "=== listeners ==="
ss -ltn | awk 'NR==1 || /:52[0-9][0-9]|:87[0-9][0-9]|:44[0-9]/' | head -12
echo "=== toast.py / popit on disk ==="
ls -d /srv/* /opt/* 2>/dev/null | head -12
find /srv /opt /root /home -maxdepth 3 -name "toast.py" -o -maxdepth 3 -name "server.py" 2>/dev/null | head -8
echo "=== secure shell v2 ==="
find /srv /opt /home -maxdepth 3 -iname "*secure*shell*" 2>/dev/null | head -8
date -u +%H:%M:%S
