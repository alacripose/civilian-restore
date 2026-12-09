import json
import subprocess
import sys
import urllib.error
import urllib.request

act = sys.argv[1]
ticket = sys.argv[2] if len(sys.argv) > 2 else "ticket:stage-a:" + act
token = [line.split("=", 1)[1] for line in subprocess.run(
    ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")][0]
request = urllib.request.Request(
    "http://127.0.0.1:8766/v1/tools/call",
    data=json.dumps({"tool": "act.run", "args": {"act": act, "ticket_id": ticket}}).encode(),
    headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
    method="POST")
try:
    payload = json.load(urllib.request.urlopen(request, timeout=280))
except urllib.error.HTTPError as error:
    payload = json.load(error)
body = payload.get("result", {})
print(json.dumps({"act": act, "ticket": ticket, "http": payload.get("ok"),
                  "error": payload.get("error"), "detail": payload.get("detail"),
                  "state": body.get("state"), "receipt": body.get("receipt"),
                  "postcondition": body.get("postcondition"),
                  "evidence": body.get("evidence")}, indent=1, default=str)[:1400])
