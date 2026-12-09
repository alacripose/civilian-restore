#!/bin/sh
# usage: sh artifacts/session/run_box.sh <box-script> [remote-file-to-pull]
set -e
src="$1"
pull="$2"
b64=$(base64 -w0 "$src")
wsl.exe -d Debian -u root -e sh -lc "cd /root && /usr/bin/ssh -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15 'echo $b64 | base64 -d > /tmp/box-step.sh && sh /tmp/box-step.sh'"
if [ -n "$pull" ]; then
  wsl.exe -d Debian -u root -e sh -lc "cd /root && /usr/bin/scp -q -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15:$pull /mnt/f/Documents/civilian-restore/artifacts/session/$(basename "$pull")"
fi
