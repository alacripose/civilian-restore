echo "=== driver scripts ==="
ls /opt/cua-driver/tools /opt/cua-driver/deploy/m0 2>/dev/null | head -24
echo "=== route literals ==="
grep -rhoE '"/api/[a-z0-9/_-]+"' /opt/cua-driver --include=*.py 2>/dev/null | sort -u | head -20
echo "=== auth key names ==="
cut -d= -f1 /etc/agent/driver.env 2>/dev/null | head -8
echo "=== 8765 headers ==="
curl -s -i --max-time 4 http://127.0.0.1:8765/api/status 2>/dev/null | head -6
date -u +%H:%M:%S
