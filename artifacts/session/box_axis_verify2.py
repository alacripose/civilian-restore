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


code, opened = call("/v1/tools/call", {"tool": "axis.ticket", "args": {
    "ticket_id": "ticket:axis-round2", "agent_id": "driver:self",
    "purpose": "wish:wish-round2", "verb": "axis.selftest", "declared_cells": 2,
    "opened_tick": 10, "closes_tick": 90, "commitment": "commit:round2", "world": "world:box"}})
ticket = opened.get("result", {})
print("ticket", code, ticket.get("state"), ticket.get("digest"))
code, spent = call("/v1/tools/call", {"tool": "axis.spend", "args": {
    "ticket_id": "ticket:axis-round2", "decision_id": "decision:round2-1"}})
print("spend", code, spent.get("result", {}).get("cells"))
code, closed = call("/v1/tools/call", {"tool": "axis.close", "args": {
    "ticket_id": "ticket:axis-round2", "state": "HELD", "tick": 12,
    "why": "axis surface answers", "witness": "witness:/v1/axis/state"}})
print("close", code, closed.get("result", {}).get("state"), closed.get("result", {}).get("digest"))
code, refusal = call("/v1/tools/call", {"tool": "axis.close", "args": {
    "ticket_id": "ticket:axis-round2", "state": "HELD", "tick": 13}})
print("double-close", code, refusal.get("error"))
code, st = call("/v1/axis/state")
print("state", code, {k: st[k] for k in ("rows", "tickets", "open", "held", "cells_spent")})
