set -e
base64 -d /tmp/ca.b64 > /tmp/cua_act.py
base64 -d /tmp/cp.b64 > /tmp/box_act_patch.py
python3 -m py_compile /tmp/cua_act.py
sudo -n install -o root -g root -m 755 /tmp/cua_act.py /opt/cua-driver/tools/cua_act.py
sudo -n python3 /tmp/box_act_patch.py
sudo -n python3 -m py_compile /opt/cua-driver/tools/cua_loop.py
echo COMPILE-OK
sudo -n systemctl restart cua-loop.service
sleep 4
systemctl is-active cua-loop.service
sudo -n -u alacrity python3 /opt/cua-driver/tools/cua_act.py | head -20
