#!/bin/bash
# Runs on the physical Debian machine after host_display.py is replaced. Restarts the driver and
# carries one focus act and one capture through the wire surface so each has a journal receipt.
set -u
systemctl restart cua-driver
sleep 3
echo "== service"; systemctl is-active cua-driver
PID=$(systemctl show -p MainPID --value cua-driver)
TOKEN=$(tr "\0" "\n" < "/proc/$PID/environ" | sed -n "s/^CUA_DRIVER_TOKEN=//p")
act() {
  echo "== $1"
  curl -s -m 25 -X POST http://127.0.0.1:8765/v1/tasks \
    -H "authorization: Bearer $TOKEN" -H "content-type: application/json" \
    -d "{\"call_id\":\"$1\",\"tool\":\"$2\",\"task\":$3}" | head -c 900
  echo
}
act "deliverable-focus-3" "window.focus" '{"window":"39845891"}'
act "deliverable-key-1" "input.key" '{"key":"Escape"}'
act "deliverable-capture-4" "screen.capture" '{"output":"deliverable-4.png"}'
ls -l /var/lib/agent/captures/deliverable-4.png 2>/dev/null
