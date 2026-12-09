for p in 8765 8766 8767; do
  printf "%s http: " "$p"; curl -s -o /dev/null -w "%{http_code}" --max-time 4 "http://127.0.0.1:$p/" || true
  printf " https: "; curl -sk -o /dev/null -w "%{http_code}\n" --max-time 4 "https://127.0.0.1:$p/" || echo none
done
echo "=== cua-driver layout ==="
ls /opt/cua-driver | head -10
ls /opt/cua-driver/* 2>/dev/null | head -12
echo "=== ingest ==="
ls /srv/ingest | head -8
date -u +%H:%M:%S
