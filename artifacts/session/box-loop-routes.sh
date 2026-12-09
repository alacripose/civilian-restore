sudo -n systemctl show -p ExecStart --value cua-loop.service | head -3
EXEC=$(sudo -n systemctl show -p ExecStart --value cua-loop.service | sed 's/^.*path=//; s/ ;.*$//')
echo "exec=$EXEC"
sudo -n python3 -c 'import re,sys;t=open(sys.argv[1],encoding="utf-8",errors="replace").read();print(sorted(set(re.findall(r"(/[a-z0-9/_.-]{2,40})", t)))[:45])' "$EXEC"
echo "=== env files ==="
sudo -n ls -l /etc/agent/ 2>/dev/null | head -8
date -u +%H:%M:%S
