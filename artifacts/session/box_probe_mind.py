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
        return {"http": err.code, "body": err.read().decode("utf-8", "replace")[:400]}


for query in ("Viscous", "Viscous goo body"):
    hits = post("/v1/tools/call", {"tool": "corpus.search", "args": {"query": query, "limit": 5}})
    rows = hits.get("result", {}).get("hits", [])
    print("QUERY", query, "->", hits.get("result", {}).get("count"))
    for row in rows[:5]:
        print("   ", row.get("doc_id", "")[:110], "|", row.get("snippet", "")[:90])

for question in ("Who are you?", "What is your name and condition right now?"):
    answer = post(
        "/v1/chat/completions",
        {"model": "resident", "messages": [{"role": "user", "content": question}], "stream": False},
    )
    choice = (answer.get("choices") or [{}])[0].get("message", {}).get("content", "")
    print("Q:", question, "| cua:", json.dumps(answer.get("cua"))[:120])
    print("A:", choice[:400])
