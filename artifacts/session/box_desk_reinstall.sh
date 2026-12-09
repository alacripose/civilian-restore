set -e
base64 -d /tmp/cd2.b64 > /tmp/cua_desk2.py
python3 -m py_compile /tmp/cua_desk2.py
sudo -n install -o root -g root -m 755 /tmp/cua_desk2.py /opt/cua-driver/tools/cua_desk.py
sudo -n chown -R alacrity:alacrity /var/lib/agent/work /var/lib/agent/desk
chmod -R g+w /var/lib/agent/work /var/lib/agent/desk 2>/dev/null || true
sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
python3 /opt/cua-driver/tools/cua_desk.py pending
