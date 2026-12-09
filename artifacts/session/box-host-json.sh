OUT=/srv/deadlock-classic/session
sleep 20
cat "$OUT/host.json" 2>/dev/null || echo "no host.json"
echo "--- host.out tail ---"
tail -12 "$OUT/host.out" 2>/dev/null
date -u +%H:%M:%S
