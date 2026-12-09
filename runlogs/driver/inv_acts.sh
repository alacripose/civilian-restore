#!/bin/bash
# Runs on the physical Debian machine. Every act goes through the driver wire (POST /v1/tasks); the
# journal row is the receipt. No xdotool is called here except by the driver's own adapter.
set -u
systemctl restart cua-driver
sleep 3
PID=$(systemctl show -p MainPID --value cua-driver)
TOKEN=$(tr "\0" "\n" < "/proc/$PID/environ" | sed -n "s/^CUA_DRIVER_TOKEN=//p")
act() {
  echo "== $1"
  curl -s -m 25 -X POST http://127.0.0.1:8765/v1/tasks \
    -H "authorization: Bearer $TOKEN" -H "content-type: application/json" \
    -d "{\"call_id\":\"$1\",\"tool\":\"$2\",\"task\":$3}" |
    sed -n "s/.*\"status\": \"\([a-z]*\)\",.*/\1/p" | head -1
}
act "inv-focus-1" "window.focus" '{"window":"39845937"}'
act "inv-focus-2" "window.focus" '{"window":"39845891"}'
act "inv-00-capture" "screen.capture" '{"output":"inv-00.png"}'
act "inv-01-menu" "input.pointer" '{"x":246,"y":320}'
act "inv-01-capture" "screen.capture" '{"output":"inv-01.png"}'
echo "== focus receipt"; grep '"call_id":"inv-focus-1"' /var/lib/agent/journal/calls.jsonl | grep call_finished | tail -1 | cut -c1-700
echo "== focus-2 receipt"; grep '"call_id":"inv-focus-2"' /var/lib/agent/journal/calls.jsonl | grep call_finished | tail -1 | cut -c1-400
ls -l /var/lib/agent/captures/inv-0*.png 2>/dev/null
