set -e
base64 -d /tmp/ct2.b64 > /tmp/cua_ticket.py
base64 -d /tmp/tr2.b64 > /tmp/tr.py
base64 -d /tmp/v2.b64 > /tmp/verify2.py
python3 -m py_compile /tmp/cua_ticket.py
sudo -n install -o root -g root -m 755 /tmp/cua_ticket.py /opt/cua-driver/tools/cua_ticket.py
sudo -n python3 /tmp/tr.py
sudo -n python3 -m py_compile /opt/cua-driver/tools/cua_loop.py
echo COMPILE-OK
sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
python3 /tmp/verify2.py
