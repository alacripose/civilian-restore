G=/srv/packages/steam-library/steamapps/common/Deadlock
R=/srv/deadlock-classic/project/deadlock-classic
S=/srv/deadlock-classic/state/deadlock-classic
OUT=/srv/deadlock-classic/session
echo "--- server console ---"
tail -12 "$G/game/citadel/console.log" 2>/dev/null
echo "--- host ---"
mkdir -p "$OUT"
chown -R alacrity:alacrity "$OUT" "$S" "$R"
cd "$R" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity \
  /srv/deadlock-classic/venv/bin/python -m classic.cli session host --port 8797 --out "$OUT" --store "$S" \
  --localization "$R/payload/resource/localization" --trust "$S/trust.json" --map dl_midtown \
  --server-host 127.0.0.1 --server-port 27115 --tunnel --cloudflared /usr/local/bin/cloudflared --relay-port 8798 \
  >> "$OUT/host.out" 2>&1 &
sleep 45
cat "$OUT/host.json" 2>/dev/null
echo "--- host.out ---"
tail -6 "$OUT/host.out" 2>/dev/null
ss -ltn | grep -E "8797|8798" || echo "no host tcp"
date -u +%H:%M:%S
