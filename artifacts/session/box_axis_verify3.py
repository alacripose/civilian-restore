import json
import subprocess
import urllib.error
import urllib.request

token = [line.split("=", 1)[1] for line in subprocess.run(
    ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")][0]
BASE = "http://127.0.0.1:8766"


def call(path, body=None):
    request = urllib.request.Request(
        BASE + path, method="GET" if body is None else "POST",
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        return 200, json.load(urllib.request.urlopen(request, timeout=30))
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)


before = call("/v1/axis/state")[1]
code, opened = call("/v1/tools/call", {"tool": "axis.ticket", "args": {
    "ticket_id": "ticket:axis-round3", "agent_id": "driver:self",
    "purpose": "wish:wish-round3", "verb": "axis.selftest", "declared_cells": 2,
    "opened_tick": 20, "closes_tick": 90, "commitment": "commit:round3", "world": "world:box"}})
ticket = opened.get("result", {})
print("open", code, ticket.get("state"), ticket.get("digest"))
code, spent = call("/v1/tools/call", {"tool": "axis.spend", "args": {
    "ticket_id": "ticket:axis-round3", "decision_id": "decision:round3-1"}})
print("spend", code, spent.get("result", {}).get("cells"))
code, closed = call("/v1/tools/call", {"tool": "axis.close", "args": {
    "ticket_id": "ticket:axis-round3", "state": "HELD", "tick": 22,
    "why": "axis surface answers", "witness": "witness:/v1/axis/state"}})
print("close", code, closed.get("result", {}).get("state"), closed.get("result", {}).get("digest"))
code, again = call("/v1/tools/call", {"tool": "axis.close", "args": {
    "ticket_id": "ticket:axis-round3", "state": "HELD", "tick": 23,
    "witness": "witness:second"}})
print("close-again", code, again.get("error"))
code, unknown = call("/v1/tools/call", {"tool": "axis.spend", "args": {
    "ticket_id": "ticket:never-existed", "decision_id": "decision:x"}})
print("unknown-ticket", code, unknown.get("error"))
after = call("/v1/axis/state")[1]
print("rows", before["rows"], "->", after["rows"], "tickets", after["tickets"],
      "open", after["open"], "held", after["held"], "cells", after["cells_spent"])
