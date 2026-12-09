
PID=$(systemctl show -p MainPID --value cua-driver)
TOKEN=$(tr "\0" "\n" < /proc/$PID/environ | sed -n "s/^CUA_DRIVER_TOKEN=//p")
echo "== state"; systemctl is-active cua-driver
echo "== session"
for path in api/account api/health; do
  printf "%s %s\n" "$path" "$(curl -s -m 8 -o /dev/null -w '%{http_code}' http://127.0.0.1:40959/$path)"
done
ls -a /home/alacrity/.config/freebuff-desktop/ | grep -Ei 'auth|token|session' || echo "auth-files: none"
echo "== windows"
curl -s -m 20 -X POST http://127.0.0.1:8765/v1/tasks -H "authorization: Bearer $TOKEN" \
  -H "content-type: application/json" \
  -d '{"call_id":"handoff-window-list","tool":"window.list","task":{"filter":"Freebuff"}}'
echo
echo "== journal"
grep -h '"call_id":"handoff-' /var/lib/agent/journal/calls.jsonl 2>/dev/null | grep call_finished | tail -4
