import json
import subprocess
import urllib.error
import urllib.request

token = [line.split("=", 1)[1] for line in subprocess.run(
    ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")][0]
BASE = "http://127.0.0.1:8766"


def call(path, body=None, timeout=280):
    request = urllib.request.Request(
        BASE + path, method="GET" if body is None else "POST",
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        return 200, json.load(urllib.request.urlopen(request, timeout=timeout))
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)


code, minted = call("/v1/tools/call", {"tool": "axis.ticket", "args": {
    "ticket_id": "ticket:stage-a:engine.launch.v2", "agent_id": "driver:self",
    "purpose": "wish:stage-a-engine-tunnel-session", "verb": "engine.launch",
    "declared_cells": 2, "opened_tick": 200, "closes_tick": 4000,
    "commitment": "commit:stage-a", "world": "world:box"}})
print("mint", code, minted.get("result", {}).get("digest") or minted.get("error"))
code, ran = call("/v1/tools/call", {"tool": "act.run", "args": {
    "act": "engine.launch", "ticket_id": "ticket:stage-a:engine.launch.v2"}}, timeout=280)
body = ran.get("result", {})
print("engine.launch", code, body.get("state"), body.get("receipt"), "|", body.get("postcondition"))
print("evidence", json.dumps(body.get("evidence", {}))[:300], ran.get("error"), ran.get("detail"))
