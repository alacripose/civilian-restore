#!/bin/bash
# Runs on the physical Debian machine. Driver-mediated walk: project row menu, then the row itself.
set -u
PID=$(systemctl show -p MainPID --value cua-driver)
TOKEN=$(tr "\0" "\n" < "/proc/$PID/environ" | sed -n "s/^CUA_DRIVER_TOKEN=//p")
act() {
  printf '%s ' "$1"
  curl -s -m 25 -X POST http://127.0.0.1:8765/v1/tasks \
    -H "authorization: Bearer $TOKEN" -H "content-type: application/json" \
    -d "{\"call_id\":\"$1\",\"tool\":\"$2\",\"task\":$3}" |
    sed -n "s/.*\"status\": \"\([a-z]*\)\".*/\1/p" | head -1
}
act "inv-02-projmenu" "input.pointer" '{"x":246,"y":282}'
act "inv-02-capture" "screen.capture" '{"output":"inv-02.png"}'
act "inv-03-escape" "input.key" '{"key":"Escape"}'
act "inv-04-projrow" "input.pointer" '{"x":150,"y":282}'
act "inv-04-capture" "screen.capture" '{"output":"inv-04.png"}'
ls -l /var/lib/agent/captures/inv-02.png /var/lib/agent/captures/inv-04.png 2>/dev/null
