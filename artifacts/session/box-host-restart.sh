pkill -u alacrity -f "classic.cli session host" || true
sleep 2
pkill -u alacrity -f "cloudflared tunnel --url http://127.0.0.1:8797" || true
pkill -u alacrity -f "cloudflared tunnel --url http://127.0.0.1:8798" || true
sleep 3
ss -ltn | grep -E "8797|8798" || echo "host ports free"
R=/srv/deadlock-classic/project/deadlock-classic
G=/srv/packages/steam-library/steamapps/common/Deadlock
S=/srv/deadlock-classic/state/deadlock-classic
OUT=/srv/deadlock-classic/session
rm -f "$OUT/host.json"
cd "$R" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity \
  /srv/deadlock-classic/venv/bin/python -m classic.cli session host --port 8797 --out "$OUT" --store "$S" \
  --localization "$G/game/citadel/resource/localization" --trust "$S/trust.json" --map dl_midtown \
  --server-host 127.0.0.1 --server-port 27115 --tunnel --cloudflared /usr/local/bin/cloudflared --relay-port 8798 \
  >> "$OUT/host.out" 2>&1 &
sleep 40
grep -E '"url"|"port"' "$OUT/host.json" 2>/dev/null | head -6
ss -lun | grep 27115 || echo "server udp gone!"
date -u +%H:%M:%S
