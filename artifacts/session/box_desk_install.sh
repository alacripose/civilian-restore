set -e
base64 -d /tmp/cd.b64 > /tmp/cua_desk.py
base64 -d /tmp/dv.b64 > /tmp/desk_verify_manifest.py
base64 -d /tmp/ca3.b64 > /tmp/cua_act3.py
python3 -m py_compile /tmp/cua_desk.py /tmp/cua_act3.py
sudo -n install -o root -g root -m 755 /tmp/cua_desk.py /opt/cua-driver/tools/cua_desk.py
sudo -n install -o root -g root -m 755 /tmp/desk_verify_manifest.py /opt/cua-driver/tools/desk_verify_manifest.py
sudo -n install -o root -g root -m 755 /tmp/cua_act3.py /opt/cua-driver/tools/cua_act.py
sudo -n mkdir -p /var/lib/agent/desk
sudo -n chown -R alacrity:alacrity /var/lib/agent/desk
python3 -c "import sys; sys.path.insert(0, '/opt/cua-driver/tools'); import cua_desk, cua_act; print('import-ok', sorted(cua_act.ACTS))"
sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
python3 /opt/cua-driver/tools/cua_desk.py pending
