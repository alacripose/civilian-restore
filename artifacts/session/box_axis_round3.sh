set -e
base64 -d /tmp/al.b64 > /tmp/al.py
base64 -d /tmp/v3.b64 > /tmp/v3.py
sudo -n python3 /tmp/al.py
sudo -n python3 -m py_compile /opt/cua-driver/tools/cua_loop.py
echo COMPILE-OK
sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
python3 /tmp/v3.py
