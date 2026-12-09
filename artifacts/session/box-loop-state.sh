T=$(sudo -n sed -n 's/^CUA_LOOP_TOKEN=//p' /etc/agent/loop.env)
for p in /v1/state /v1/tools; do
  echo "== $p"
  curl -s --max-time 15 -H "Authorization: Bearer $T" "http://127.0.0.1:8766$p" | head -c 900
  echo
done
date -u +%H:%M:%S
