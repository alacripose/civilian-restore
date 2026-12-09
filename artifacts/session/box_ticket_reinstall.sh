set -e
base64 -d /tmp/ct3.b64 > /tmp/cua_ticket.py
python3 -m py_compile /tmp/cua_ticket.py
sudo -n install -o root -g root -m 755 /tmp/cua_ticket.py /opt/cua-driver/tools/cua_ticket.py
sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
sudo -n -u alacrity python3 -c "import sys; sys.path.insert(0, '/opt/cua-driver/tools'); import cua_ticket; print('receipts', cua_ticket.RECEIPTS)"
