import json
import subprocess
import urllib.error
import urllib.request

TOKEN = [
    line.split("=", 1)[1]
    for line in subprocess.run(
        ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True
    ).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")
][0]
BASE = "http://127.0.0.1:8766"
HEAD = {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"}


def post(path, payload, timeout=240):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(payload).encode(), headers=HEAD, method="POST"
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=timeout))
    except urllib.error.HTTPError as err:
        return {"http": err.code, "body": err.read().decode("utf-8", "replace")[:500]}


found = post("/v1/tools/call", {"tool": "corpus.search", "args": {"query": "Viscous the goo", "limit": 5}})
print("search:", json.dumps(found)[:800])

asked = post(
    "/v1/chat/completions",
    {
        "model": "resident",
        "messages": [
            {
                "role": "user",
                "content": "You are the civilian who is about to enter the Deadlock match as Viscous. "
                "From the localization document now in your corpus, say what you know about yourself: "
                "who Viscous is, what the body does, and what you do not know yet.",
            }
        ],
        "stream": False,
    },
)
print("answer:", json.dumps(asked)[:1200])
