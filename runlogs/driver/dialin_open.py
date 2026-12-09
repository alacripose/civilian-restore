"""Dial both parties in on the Debian desk and open the line that carries the round trip.

Runs on the machine, through the desk's own routes. A stale line for the same agent is retired by
hangup first, because the desk allows one open line per agent and a refusal names the line holding it.
"""
import json
import urllib.error
import urllib.request

DESK = "http://127.0.0.1:5207"
WISH = "dial-in round trip from the Debian desk to the Windows side over the WSL channel"
PROOF = "the Windows side's spoken reply on this line"
AGENT = "Dialin Windows"


def post(path: str, body: dict, timeout: int = 120) -> dict:
    request = urllib.request.Request(DESK + path, data=json.dumps(body).encode(),
                                     method="POST",
                                     headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            return {"status": reply.status, "body": json.loads(reply.read().decode("utf-8"))}
    except urllib.error.HTTPError as error:
        text = error.read().decode("utf-8", "replace")
        try:
            return {"status": error.code, "body": json.loads(text)}
        except ValueError:
            return {"status": error.code, "body": text[:400]}


def open_line() -> dict:
    body = {"civilian": "Alacrity", "agent": AGENT, "wish": WISH, "proof": PROOF,
            "minutes": 30, "allow_multiple": True}
    opened = post("/api/toast/call/open", body)
    refusal = ((opened.get("body") or {}).get("refused") or {})
    if opened.get("status") == 409 and refusal.get("code") == "call-open":
        stale = str(refusal.get("detail") or "")
        print("retire", stale, json.dumps(post("/api/toast/call/close",
                                                {"id": stale, "hangup": True}))[:300])
        opened = post("/api/toast/call/open", body)
    return opened


def main() -> int:
    for name, kind in (("Alacrity", "human"), (AGENT, "agent")):
        row = post("/api/toast/dialin", {"name": name, "role": kind, "kind": kind})
        print("dialin", name, row.get("status"))

    opened = open_line()
    print("OPEN", opened.get("status"), json.dumps(opened.get("body"))[:700])
    call = ((opened.get("body") or {}).get("call") or {})
    print("CALL", call.get("id"), call.get("state"), "opening", len(call.get("opening") or []),
          "task", call.get("task_id"))
    for row in call.get("opening") or []:
        print("OPENING", json.dumps(row)[:400])
    return 0 if opened.get("status") == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
