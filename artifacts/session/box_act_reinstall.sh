set -e
base64 -d /tmp/ca2.b64 > /tmp/cua_act2.py
python3 -m py_compile /tmp/cua_act2.py
sudo -n install -o root -g root -m 755 /tmp/cua_act2.py /opt/cua-driver/tools/cua_act.py
python3 -c "import sys; sys.path.insert(0, '/opt/cua-driver/tools'); import cua_act; print('import-ok', len(cua_act.ENGINE_ARGS))"
sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
