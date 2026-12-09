
PY=$(systemctl show -p MainPID --value cua-driver)
TOKEN=$(tr "\0" "\n" < /proc/$PY/environ | sed -n "s/^CUA_DRIVER_TOKEN=//p")
echo "== registry"
grep -c "no host adapter is wired" /opt/cua-driver/tools/driver_surface.py
echo "== adapter"
ls -l /opt/cua-driver/tools/host_display.py /opt/cua-driver/tools/patch_driver_surface.py 2>/dev/null
echo "== captures"
for name in deliverable-1.png deliverable-2.png deliverable-3.png deliverable-4.png; do
  [ -f "/var/lib/agent/captures/$name" ] && echo "$name $(stat -c %s /var/lib/agent/captures/$name) $(sha256sum /var/lib/agent/captures/$name | cut -d' ' -f1)"
done
echo "== receipts"
grep '"kind":"call_finished"' /var/lib/agent/journal/calls.jsonl 2>/dev/null | tail -40
echo "== live"
curl -s -m 20 -X POST http://127.0.0.1:8765/v1/tasks -H "authorization: Bearer $TOKEN" \
  -H "content-type: application/json" \
  -d '{"call_id":"deliverable-window-list-final","tool":"window.list","task":{"filter":"Freebuff"}}'
echo
