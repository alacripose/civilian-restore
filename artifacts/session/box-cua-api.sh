for u in cua-driver cua-loop cua-peer cua-observer; do
  echo "=== $u ==="
  systemctl cat "$u.service" 2>/dev/null | grep -E "^ExecStart|^WorkingDirectory|^Environment" | head -4
done
echo "=== listening python ==="
ss -ltnp 2>/dev/null | grep -E "python|nginx|caddy" | head -10
echo "=== 8765-8767 ==="
for p in 8765 8766 8767; do printf "%s: " "$p"; curl -s --max-time 3 -o /dev/null -w "http=%{http_code} " "http://127.0.0.1:$p/" ; curl -sk --max-time 3 -o /dev/null -w "https=%{http_code}\n" "https://127.0.0.1:$p/"; done
echo "=== systemctl status cua-driver ==="
systemctl is-active cua-driver cua-loop cua-peer cua-observer 2>&1 | head -6
date -u +%H:%M:%S
