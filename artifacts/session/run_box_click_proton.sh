#!/bin/sh
b64=$(base64 -w0 artifacts/session/box-click-proton.sh)
wsl.exe -d Debian -u root -e sh -lc "cd /root && /usr/bin/ssh -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15 'echo $b64 | base64 -d > /tmp/clickp.sh && sh /tmp/clickp.sh'"
wsl.exe -d Debian -u root -e sh -lc "cd /root && /usr/bin/scp -q -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15:/tmp/proton-start.png /mnt/f/Documents/civilian-restore/artifacts/session/proton-start.png"
