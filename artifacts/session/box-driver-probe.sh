T=$(sed -n 's/^CUA_DRIVER_TOKEN=//p' /etc/agent/driver.env)
for p in / /v1/status /v1/health /v1/wishes /v1/tasks /v1/state /v1/routes; do
  printf "== %s " "$p"
  curl -s -o /tmp/drv.out -w "code=%{http_code} bytes=%{size_download}\n" --max-time 6 -H "Authorization: Bearer $T" "http://127.0.0.1:8765$p"
  head -c 220 /tmp/drv.out; echo
done
date -u +%H:%M:%S
