#!/bin/sh
set -e
G=/srv/packages/steam-library/steamapps/common/Deadlock
mkdir -p "$G/game/citadel/addons"
chown -R alacrity:alacrity /srv/packages/steam-library
chown -R alacrity:alacrity /srv/deadlock-classic/venv /srv/deadlock-classic/state /srv/deadlock-classic/project
chmod -R a+rX /srv/deadlock-classic/venv
ls -l "$G/game/bin/win64/deadworks.exe"
ls "$G/game/citadel/addons" | head -3
/srv/deadlock-classic/venv/bin/python -c "import blake3, cryptography; print('venv-ok')"
date -u +%H:%M:%S
