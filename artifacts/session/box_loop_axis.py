import json
import pathlib
import shutil
import subprocess
import sys
import urllib.request

LOOP = pathlib.Path("/opt/cua-driver/tools/cua_loop.py")
BACKUP = LOOP.with_suffix(".py.pre-axis")

TOOLS_ANCHOR = '                    {"name": "task.resume", "args": ["task_id"]},\n'
TOOLS_ADD = (
    '                    {"name": "axis.state", "args": []},\n'
    '                    {"name": "axis.vocab", "args": []},\n'
    '                    {"name": "axis.ticket", "args": ["ticket_id", "agent_id", "purpose", "verb", '
    '"declared_cells", "opened_tick", "closes_tick", "commitment", "world", "presenter", "verb_basis"]},\n'
    '                    {"name": "axis.spend", "args": ["ticket_id", "decision_id"]},\n'
    '                    {"name": "axis.close", "args": ["ticket_id", "state", "tick", "why", "witness"]},\n'
)

GET_ANCHOR = '            if self.path in ("/health", "/v1/state"):\n'
GET_ADD = (
    '            if self.path == "/v1/axis/state":\n'
    '                import cua_ticket\n'
    '                self._send(200, cua_ticket.state())\n'
    '                return\n'
)

POST_ANCHOR = ('                    elif tool == "corpus.search":\n'
               '                        result = search_corpus(args.get("query", ""), int(args.get("limit", 5)))\n')
POST_ADD = (
    '                    elif tool.startswith("axis."):\n'
    '                        import cua_ticket\n'
    '                        result = _axis_tool(tool, args, cua_ticket)\n'
)

HELPER = '''

def _axis_tool(tool, args, cua_ticket):
    path = cua_ticket.TICKETS
    rows = []
    if path.is_file():
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if tool == "axis.state":
        return cua_ticket.state()
    if tool == "axis.vocab":
        return {"axis_count": cua_ticket.AXIS_COUNT, "ladders": cua_ticket.LADDERS,
                "bare_claimants": list(cua_ticket.BARE_CLAIMANTS)}
    if tool == "axis.ticket":
        row = cua_ticket.ticket(
            str(args.get("ticket_id", "")), str(args.get("agent_id", "")),
            str(args.get("purpose", "")), str(args.get("verb", "")),
            int(args.get("declared_cells", 1)), int(args.get("opened_tick", 0)),
            int(args.get("closes_tick", 0)), str(args.get("commitment", "")),
            str(args.get("world", "")), str(args.get("presenter", "")),
            str(args.get("verb_basis", "")))
        return cua_ticket.emit(row)
    if tool == "axis.spend":
        for row in reversed(rows):
            if row.get("ticket") == args.get("ticket_id") and row.get("state") == "OPEN":
                return cua_ticket.emit(cua_ticket.spend(row, str(args.get("decision_id", ""))))
        raise Refusal("TicketUnknown", "no open ticket " + str(args.get("ticket_id")))
    if tool == "axis.close":
        for row in reversed(rows):
            if row.get("ticket") == args.get("ticket_id") and row.get("state") == "OPEN":
                closed = cua_ticket.close(row, str(args.get("state", "HELD")), int(args.get("tick", 0)),
                                          str(args.get("why", "")), str(args.get("witness", "")))
                return cua_ticket.emit(closed)
        raise Refusal("TicketUnknown", "no open ticket " + str(args.get("ticket_id")))
    raise Refusal("tool-unknown", tool)
'''

VERIFY = r'''
import json, subprocess, urllib.request
token = [line.split("=", 1)[1] for line in subprocess.run(
    ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")][0]
base = "http://127.0.0.1:8766"
def call(path, body=None):
    request = urllib.request.Request(base + path, method="GET" if body is None else "POST",
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        return 200, json.load(urllib.request.urlopen(request, timeout=30))
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)
code, tools = call("/v1/tools")
names = [row["name"] for row in tools["tools"]]
print("tools", code, "axis:", [n for n in names if n.startswith("axis.")])
code, opened = call("/v1/tools/call", {"tool": "axis.ticket", "args": {
    "ticket_id": "ticket:axis-selftest-1", "agent_id": "driver:self",
    "purpose": "wish:wish-axis-selftest", "verb": "axis.selftest", "declared_cells": 2,
    "opened_tick": 1, "closes_tick": 99, "commitment": "commit:axis-selftest", "world": "world:box"}})
print("ticket", code, opened.get("state"), opened.get("digest"))
code, spent = call("/v1/tools/call", {"tool": "axis.spend", "args": {
    "ticket_id": "ticket:axis-selftest-1", "decision_id": "decision:axis-1"}})
print("spend", code, spent.get("cells"))
code, closed = call("/v1/tools/call", {"tool": "axis.close", "args": {
    "ticket_id": "ticket:axis-selftest-1", "state": "HELD", "tick": 5,
    "why": "axis surface answers", "witness": "witness:/v1/axis/state"}})
print("close", code, closed.get("state"), closed.get("digest"))
code, st = call("/v1/axis/state")
print("state", code, {k: st[k] for k in ("tickets", "open", "held", "cells_spent")})
code, refusal = call("/v1/tools/call", {"tool": "axis.close", "args": {
    "ticket_id": "ticket:axis-selftest-1", "state": "HELD", "tick": 6}})
print("double-close", code, refusal.get("error") or refusal.get("code"))
'''

def patch() -> int:
    text = LOOP.read_text(encoding="utf-8")
    if "axis.state" in text and "/v1/axis/state" in text:
        print("already patched")
        return 0
    for anchor in (TOOLS_ANCHOR, GET_ANCHOR, POST_ANCHOR):
        if anchor not in text:
            print("anchor missing:", anchor.splitlines()[0][:60])
            return 1
    if not BACKUP.exists():
        shutil.copy2(LOOP, BACKUP)
    text = text.replace(TOOLS_ANCHOR, TOOLS_ANCHOR + TOOLS_ADD, 1)
    text = text.replace(GET_ANCHOR, GET_ADD + GET_ANCHOR, 1)
    text = text.replace(POST_ANCHOR, POST_ANCHOR + POST_ADD, 1)
    marker = "\nclass Refusal(Exception):\n"
    if marker in text:
        text = text.replace(marker, HELPER + marker, 1)
    else:
        text = text + "\n" + HELPER
    LOOP.write_text(text, encoding="utf-8")
    print("patched", LOOP)
    return 0


if __name__ == "__main__":
    if "--verify" in sys.argv:
        pathlib.Path("/tmp/axis_verify.py").write_text(VERIFY, encoding="utf-8")
        import runpy
        runpy.run_path("/tmp/axis_verify.py")
        raise SystemExit(0)
    raise SystemExit(patch())
