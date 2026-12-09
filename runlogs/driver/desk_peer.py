"""The Windows side's words on the Debian desk, spoken through the desk's own MCP edge.

This runs on the machine, carried there by the devkit; the participant name and the reply text come
from the Windows process. It joins the open line, waits for the Debian owner's turn to arrive, then
answers it on the same line, and reports the turns it saw on both sides of the exchange.

    python3 desk_peer.py '{"agent": "Dialin Windows", "text": "...", "wait": 60}'
"""
import json
import sys
import time
import urllib.error
import urllib.request

DESK = "http://127.0.0.1:5207"


def mcp(tool: str, arguments: dict, request_id: int) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": f"win-{request_id}", "method": "tools/call",
                       "params": {"name": tool, "arguments": arguments}}).encode()
    request = urllib.request.Request(DESK + "/mcp", data=body, method="POST",
                                     headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            answer = json.loads(reply.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        return {"refused": {"status": error.code,
                            "body": error.read().decode("utf-8", "replace")[:300]}}
    except (urllib.error.URLError, OSError) as error:
        return {"refused": {"status": 0, "body": str(error)[:300]}}
    if "error" in answer:
        return {"refused": answer["error"]}
    content = ((answer.get("result") or {}).get("content") or [{}])
    text = content[0].get("text") if content else ""
    try:
        return {"value": json.loads(text)}
    except (TypeError, ValueError):
        return {"value": text}


def turns_of(reply: dict) -> list:
    value = reply.get("value")
    if not isinstance(value, dict):
        return []
    return value.get("turns") or []


def main() -> int:
    plan = json.loads(sys.argv[1])
    joined = mcp("call.join", {"agent": plan["agent"],
                               "profile": plan.get("profile") or "buffy"}, 1)
    print("JOIN", json.dumps(joined)[:700], flush=True)
    value = joined.get("value")
    session = value.get("session") if isinstance(value, dict) else None
    if not session:
        print("NO-SESSION", flush=True)
        return 1

    if plan.get("echo"):
        # The reply is built from what the line actually carried to this side, so the words prove
        # the Debian message arrived here rather than restating something this side already knew.
        wish = str(((value or {}).get("call") or {}).get("wish") or "")
        plan["text"] = ("Received on the Windows side over the WSL channel, read off the line's own "
                        f"row: \"{wish}\". Acknowledged on the Windows side, and this sentence is "
                        "the reply carried back to the Debian desk.")
        print("ECHO", plan["text"][:400], flush=True)

    heard: list = []
    seen = 0
    deadline = time.monotonic() + float(plan.get("wait") or 45)
    while time.monotonic() < deadline:
        reply = mcp("call.turns", {"session": session, "wait": 3, "since": seen}, 2)
        rows = turns_of(reply)
        if rows:
            heard.extend(rows)
            seen = max(int(row.get("id") or 0) for row in rows)
            print("HEARD", json.dumps(rows)[:1200], flush=True)
            if any(row.get("kind") == "user" for row in rows):
                break
        else:
            print("WAITING", json.dumps(reply)[:300], flush=True)

    if plan.get("read_only"):
        print("READ-ONLY", "no line spoken", flush=True)
        print("SESSION", session, "HEARD", len(heard), flush=True)
        return 0

    said = mcp("call.say", {"session": session, "text": plan["text"]}, 3)
    print("SAY", json.dumps(said)[:1100], flush=True)

    after = mcp("call.turns", {"session": session, "wait": 1, "since": seen}, 4)
    print("AFTER", json.dumps(after)[:900], flush=True)
    print("SESSION", session, "HEARD", len(heard), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
