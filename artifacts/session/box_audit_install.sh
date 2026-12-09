set -e
base64 -d /tmp/ct6.b64 > /tmp/cua_ticket6.py
base64 -d /tmp/mp.b64 > /tmp/manifest-payload.json
python3 -m py_compile /tmp/cua_ticket6.py
sudo -n install -o root -g root -m 755 /tmp/cua_ticket6.py /opt/cua-driver/tools/cua_ticket.py
sudo -n systemctl restart cua-loop.service
sleep 3
systemctl is-active cua-loop.service
python3 /opt/cua-driver/tools/cua_ticket.py audit
echo "=== manifest re-verification"
/srv/deadlock-classic/venv/bin/python /opt/cua-driver/tools/desk_verify_manifest.py /tmp/manifest-payload.json
