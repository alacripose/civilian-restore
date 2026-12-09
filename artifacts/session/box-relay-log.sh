echo "=== relay-server ==="
tail -4 /srv/deadlock-classic/session/relay-server.jsonl 2>/dev/null | cut -c1-260
echo "=== receipts ==="
tail -2 /srv/deadlock-classic/session/receipts.jsonl 2>/dev/null | cut -c1-200
echo "=== engine ==="
ss -lun | grep 27115 || echo "no 27115"
pgrep -af "deadlock.exe" | wc -l
echo "=== server log tail ==="
tail -4 /srv/deadlock-classic/session/server-27115.log 2>/dev/null | cut -c1-160
date -u +%H:%M:%S
