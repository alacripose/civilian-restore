#!/bin/sh
set -e
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
export HOME=/root
R=/srv/deadlock-classic/project/deadlock-classic
PY=/srv/deadlock-classic/venv/bin/python
G=/srv/packages/steam-library/steamapps/common/Deadlock
S=/srv/deadlock-classic/state/deadlock-classic
OUT=/srv/deadlock-classic/session
mkdir -p "$OUT" "$S" "$G/game/citadel/addons"
cp "$R/dist/deadlock_classic_dir.vpk" "$G/game/citadel/addons/pak03_dir.vpk"
sha256sum "$G/game/citadel/addons/pak03_dir.vpk"
cd "$R"
if [ ! -f "$S/publisher.key" ]; then "$PY" -m classic.cli match keygen --private "$S/publisher.key" --public "$S/publisher.pem" >/dev/null; fi
if [ ! -f "$S/stream.key" ]; then "$PY" -m classic.cli match keygen --private "$S/stream.key" --public "$S/stream.pem" >/dev/null; fi
if [ ! -f "$S/trust.json" ]; then "$PY" -m classic.cli match trust --out "$S/trust.json" --signer popit-publisher="$S/publisher.pem" --signer restore-stream="$S/stream.pem" >/dev/null; fi
"$PY" -m classic.cli session host --port 8797 --out "$OUT" --store "$S" --localization "$R/payload/resource/localization" --trust "$S/trust.json" --map dl_midtown --server-host 127.0.0.1 --server-port 27115 --tunnel --cloudflared /usr/local/bin/cloudflared --relay-port 8798 >> "$OUT/host.out" 2>&1 &
echo "host-started $!"
sleep 40
cat "$OUT/host.json" 2>/dev/null
echo ---
tail -8 "$OUT/host.out" 2>/dev/null
date -u +%H:%M:%S
