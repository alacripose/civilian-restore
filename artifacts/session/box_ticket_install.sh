set -e
python3 -m py_compile /tmp/cua_ticket.py
echo COMPILE-OK
python3 /tmp/cua_ticket.py | head -12
sudo -n install -o root -g root -m 755 /tmp/cua_ticket.py /opt/cua-driver/tools/cua_ticket.py
sudo -n mkdir -p /var/lib/agent/work
sudo -n chown -R alacrity:alacrity /var/lib/agent/work
echo INSTALLED
ls -l /opt/cua-driver/tools/cua_ticket.py
sudo -n -u alacrity python3 /opt/cua-driver/tools/cua_ticket.py state | head -14
