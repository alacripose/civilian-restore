#!/bin/bash
# Runs on the physical Debian machine. Every act below goes through the driver's own wire surface
# (`/v1/tasks` -> call_body -> Policy.authorize -> host_display), and each row lands in the driver
# journal as its own receipt. No xdotool is called from this script and no VNC viewer is involved.
set -u
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
PID=$(systemctl show -p MainPID --value cua-driver)
TOKEN=$(tr "\0" "\n" < "/proc/$PID/environ" | sed -n "s/^CUA_DRIVER_TOKEN=//p")
act() {
  local call="$1"; local tool="$2"; local args="$3"
  echo "== $call"
  curl -s -m 25 -X POST http://127.0.0.1:8765/v1/tasks \
    -H "authorization: Bearer $TOKEN" -H "content-type: application/json" \
    -d "{\"call_id\":\"$call\",\"tool\":\"$tool\",\"task\":$args}" |
    sed -n "s/.*\"status\": \"\([a-z]*\)\".*\"code\": \"\([^\"]*\)\".*/status=\1 code=\2/p" | head -1
}
act "deliverable-focus-2" "window.focus" '{"window":"39845891"}'
act "deliverable-pointer-1" "input.pointer" '{"x":272,"y":246}'
act "deliverable-capture-2" "screen.capture" '{"output":"deliverable-2.png"}'
act "deliverable-capture-3" "screen.capture" '{"output":"deliverable-3.png"}'
echo "== receipts for these calls"
for call in deliverable-focus-2 deliverable-pointer-1 deliverable-capture-2 deliverable-capture-3; do
  grep -h "\"call_id\":\"$call\"" /var/lib/agent/journal/calls.jsonl 2>/dev/null |
    grep '"kind":"call_finished"' | tail -1 | cut -c1-260
  echo
done
ls -l /var/lib/agent/captures/deliverable-2.png /var/lib/agent/captures/deliverable-3.png 2>/dev/null
