#!/bin/sh
set -e
G=/srv/packages/steam-library/steamapps/common/Deadlock
R=/srv/deadlock-classic/project/deadlock-classic
OUT=/srv/deadlock-classic/session
PROTON="/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)/proton"
mkdir -p "$G/game/citadel/addons" "$OUT"
mkdir -p /home/alacrity/.proton/deadlock-classic
chown -R alacrity:alacrity /home/alacrity/.proton
cp "$R/dist/deadlock_classic_dir.vpk" "$G/game/citadel/addons/pak03_dir.vpk"
sha256sum "$G/game/citadel/addons/pak03_dir.vpk"
ls -l "$PROTON"
chown -R alacrity:alacrity /srv/packages/steam-library "$OUT" /srv/deadlock-classic/state /srv/deadlock-classic/project
cd /srv/deadlock-classic/project/deadlock-classic
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority \
  DEADLOCK_CLASSIC_PROTON="$PROTON" \
  /srv/deadlock-classic/venv/bin/python -m classic.cli session serve --game "$G" --map dl_midtown --server-port 27115 --out "$OUT" --timeout 300
date -u +%H:%M:%S
