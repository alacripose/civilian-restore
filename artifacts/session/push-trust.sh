#!/bin/sh
set -e
cd /f/Documents/deadlock-classic
wsl.exe -d Debian -u root -e sh -lc "cd /root && mkdir -p /tmp/keys && for f in publisher.pem stream.pem trust.json; do /usr/bin/scp -q -o BatchMode=yes -i m0/id_ed25519 /mnt/f/Documents/deadlock-classic/artifacts/session/keys/\$f root@192.168.0.15:/srv/deadlock-classic/state/deadlock-classic/\$f; done && /usr/bin/ssh -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15 'ls -l /srv/deadlock-classic/state/deadlock-classic/trust.json /srv/deadlock-classic/state/deadlock-classic/publisher.pem /srv/deadlock-classic/state/deadlock-classic/stream.pem'"
