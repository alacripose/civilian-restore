sudo -n true && echo SUDO_OK || echo SUDO_NEEDS_PASSWORD
sudo -n sh -c '
T=$(sed -n "s/^CUA_LOOP_TOKEN=//p" /etc/agent/loop.env)
for p in / /v1/status /v1/tasks /v1/opportunities /v1/wishes /v1/civilian /v1/mind; do
  printf "== %s " "$p"
  curl -s -o /tmp/l.out -w "code=%{http_code}\n" --max-time 6 -H "Authorization: Bearer $T" "http://127.0.0.1:8766$p"
  head -c 200 /tmp/l.out; echo
done
'
date -u +%H:%M:%S
