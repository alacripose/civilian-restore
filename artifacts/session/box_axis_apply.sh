set -e
base64 -d /tmp/la.b64 > /tmp/box_loop_axis.py
sudo -n python3 /tmp/box_loop_axis.py
sudo -n python3 -m py_compile /opt/cua-driver/tools/cua_loop.py
echo COMPILE-OK
systemctl list-units --type=service --all 2>/dev/null | grep -i "cua\|loop" | head -5
