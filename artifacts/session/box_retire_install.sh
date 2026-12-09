set -e
base64 -d /tmp/ct5.b64 > /tmp/cua_ticket5.py
base64 -d /tmp/lret.b64 > /tmp/retire.py
python3 -m py_compile /tmp/cua_ticket5.py
sudo -n install -o root -g root -m 755 /tmp/cua_ticket5.py /opt/cua-driver/tools/cua_ticket.py
sudo -n systemctl restart cua-loop.service
sleep 3
systemctl is-active cua-loop.service
python3 /tmp/retire.py
