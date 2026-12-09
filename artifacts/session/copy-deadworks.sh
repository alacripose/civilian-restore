#!/bin/sh
set -e
wsl.exe -d Debian -u root -e sh -lc "cd /root && /usr/bin/scp -q -o BatchMode=yes -i m0/id_ed25519 '/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/bin/win64/deadworks.exe' root@192.168.0.15:/srv/packages/steam-library/steamapps/common/Deadlock/game/bin/win64/deadworks.exe && /usr/bin/ssh -o BatchMode=yes -i m0/id_ed25519 root@192.168.0.15 'ls -l /srv/packages/steam-library/steamapps/common/Deadlock/game/bin/win64/deadworks.exe'"
