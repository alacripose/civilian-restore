#!/bin/sh
b64=$(base64 -w0 artifacts/session/box-proton-step.sh)
wsl.exe -d Debian -u root -e sh -lc "cd /root && /usr/bin/ssh -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15 'echo $b64 | base64 -d > /tmp/proton.sh && sh /tmp/proton.sh'"
wsl.exe -d Debian -u root -e sh -lc "cd /root && /usr/bin/scp -q -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15:/tmp/proton-dialog.png /mnt/f/Documents/civilian-restore/artifacts/session/proton-dialog.png"
