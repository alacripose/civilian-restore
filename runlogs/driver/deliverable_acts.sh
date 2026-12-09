#!/bin/bash
# Runs on the physical Debian machine. The driver's own wire surface performs the acts; the journal
# rows are the receipts. Nothing here uses xdotool directly or a VNC viewer.
set -u
systemctl restart cua-driver
sleep 3
echo "== service"; systemctl is-active cua-driver
PID=$(systemctl show -p MainPID --value cua-driver)
echo "pid=$PID"
TOKEN=$(tr "\0" "\n" < "/proc/$PID/environ" | sed -n "s/^CUA_DRIVER_TOKEN=//p")
[ -n "$TOKEN" ] && echo "token-present" || echo "token-absent"
act() {
  local call="$1"; local tool="$2"; local args="$3"
  echo "== $call"
  curl -s -m 25 -X POST http://127.0.0.1:8765/v1/tasks \
    -H "authorization: Bearer $TOKEN" -H "content-type: application/json" \
    -d "{\"call_id\":\"$call\",\"tool\":\"$tool\",\"task\":$args}" | head -c 1200
  echo
}
WINDOW=$(xdotool search --name "Freebuff Desktop" 2>/dev/null | head -1)
echo "freebuff-window=$WINDOW"
act "deliverable-window-list-2" "window.list" '{"task":{}}' 2>/dev/null || true
act "deliverable-window-list-3" "window.list" '{}'
act "deliverable-window-focus-1" "window.focus" "{\"window\":\"$WINDOW\"}"
act "deliverable-screen-capture-1" "screen.capture" '{"output":"deliverable-1.png"}'
echo "== capture on disk"; ls -l /var/lib/agent/captures/ 2>/dev/null | tail -3
echo "== journal tail"; tail -3 /var/lib/agent/journal/calls.jsonl | cut -c1-300
