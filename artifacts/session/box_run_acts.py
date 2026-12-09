import json
import subprocess
import urllib.error
import urllib.request

token = [line.split("=", 1)[1] for line in subprocess.run(
    ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")][0]
BASE = "http://127.0.0.1:8766"
ACTS = ("engine.launch", "tunnel.matchmaking.start", "tunnel.game.start", "relay.serve")


def call(path, body=None, timeout=260):
    request = urllib.request.Request(
        BASE + path, method="GET" if body is None else "POST",
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        return 200, json.load(urllib.request.urlopen(request, timeout=timeout))
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)


for act in ACTS:
    code, payload = call("/v1/tools/call", {"tool": "act.run", "args": {
        "act": act, "ticket_id": "ticket:stage-a:" + act}})
    body = payload.get("result", {})
    print(act, code, body.get("state"), body.get("receipt"), "|", body.get("postcondition"))

code, replay = call("/v1/tools/call", {"tool": "act.run", "args": {
    "act": "engine.launch", "ticket_id": "ticket:stage-a:engine.launch"}})
print("replay", code, replay.get("error"), "|", replay.get("detail"))

code, wrong = call("/v1/tools/call", {"tool": "act.run", "args": {
    "act": "relay.serve", "ticket_id": "ticket:stage-a:engine.launch"}})
print("mismatch", code, wrong.get("error"))
