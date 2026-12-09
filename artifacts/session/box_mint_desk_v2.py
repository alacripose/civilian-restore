import json
import subprocess
import urllib.error
import urllib.request

token = [line.split("=", 1)[1] for line in subprocess.run(
    ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")][0]


def call(body):
    request = urllib.request.Request(
        "http://127.0.0.1:8766/v1/tools/call", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
        method="POST")
    try:
        return 200, json.load(urllib.request.urlopen(request, timeout=60))
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


for act, verb in (("manifest.sign", "manifest.sign"), ("session.connect", "session.connect")):
    code, payload = call({"tool": "axis.ticket", "args": {
        "ticket_id": "ticket:stage-a:" + act + ".v2", "agent_id": "driver:self",
        "purpose": "wish:stage-a-engine-tunnel-session", "verb": verb, "declared_cells": 2,
        "opened_tick": 300, "closes_tick": 4000, "commitment": "commit:stage-a",
        "world": "world:desktop"}})
    result = payload.get("result", {})
    print(act, code, result.get("digest") or payload.get("error"))
