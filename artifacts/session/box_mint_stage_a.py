import json
import subprocess
import urllib.error
import urllib.request

token = [line.split("=", 1)[1] for line in subprocess.run(
    ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")][0]
BASE = "http://127.0.0.1:8766"

ACTS = (
    ("engine.launch", "dedicated server 127.0.0.1:27115 under GE-Proton11-14", "probe:host-proton-log"),
    ("tunnel.matchmaking.start", "quick tunnel to the match host", "probe:tunnel-health"),
    ("tunnel.game.start", "relay tunnel to the match host", "probe:relay-health"),
    ("relay.serve", "udp-over-wss relay bound", "probe:relay-health"),
    ("manifest.sign", "match manifest dual signature", "probe:keys-match"),
    ("session.connect", "windows client to the scratch session", "probe:session-connection"),
)


def call(path, body=None):
    request = urllib.request.Request(
        BASE + path, method="GET" if body is None else "POST",
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        return 200, json.load(urllib.request.urlopen(request, timeout=30))
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)


for index, (act, scope, evidence) in enumerate(ACTS):
    code, payload = call("/v1/tools/call", {"tool": "axis.ticket", "args": {
        "ticket_id": "ticket:stage-a:" + act,
        "agent_id": "driver:self",
        "purpose": "wish:stage-a-engine-tunnel-session",
        "verb": act,
        "declared_cells": 2,
        "opened_tick": 100 + index,
        "closes_tick": 4000,
        "commitment": "commit:stage-a",
        "world": "world:box"}})
    result = payload.get("result", {})
    print(act, code, result.get("ticket") or payload.get("error"), result.get("digest") or payload.get("detail"))

code, state = call("/v1/axis/state")
print("open", state["open"], "tickets", state["tickets"])
