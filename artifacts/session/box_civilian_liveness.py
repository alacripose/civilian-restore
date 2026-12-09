import json
import re
import subprocess
import urllib.request

env = subprocess.run(["sudo", "-n", "cat", "/etc/agent/loop.env"],
                     capture_output=True, text=True, timeout=30).stdout
token = None
for line in env.splitlines():
    match = re.match(r"^([A-Z_]+)=(.*)$", line.strip())
    if match and "TOKEN" in match.group(1):
        token = match.group(2).strip().strip('"').strip("'")
request = urllib.request.Request("http://127.0.0.1:8766/v1/state",
                                 headers={"Authorization": f"Bearer {token}"})
with urllib.request.urlopen(request, timeout=20) as response:
    payload = json.load(response)

autonomy = payload.get("autonomy") or {}
mind = autonomy.get("mind") or {}
print(json.dumps({
    "ok": payload.get("ok"),
    "documents": payload.get("documents"),
    "corpus": (payload.get("corpus") or "")[:20],
    "autonomy_state": autonomy.get("state"),
    "tick": mind.get("tick"),
    "wish_index": autonomy.get("wish_index"),
    "next_wish_in_s": autonomy.get("next_wish_in_s"),
    "token_present": bool(token),
}, indent=1))

axis = urllib.request.Request("http://127.0.0.1:8766/v1/axis/state",
                              headers={"Authorization": f"Bearer {token}"})
with urllib.request.urlopen(axis, timeout=20) as response:
    state = json.load(response)
print(json.dumps({"axis_state": state.get("state"), "format": state.get("format"),
                  "axis_count": state.get("axis_count")}, indent=1))
