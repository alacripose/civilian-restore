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

for query in (
    "civilian autonomy needs care wish",
    "axis driver capability ticket delegation",
    "prose logic claim support level",
):
    req = urllib.request.Request(
        "http://127.0.0.1:8766/v1/tools/call",
        data=json.dumps({"tool": "corpus.search", "args": {"query": query, "limit": 4}}).encode(),
        headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        data = json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as err:
        print(query, "http", err.code)
        continue
    print("QUERY", query, "->", data.get("result", {}).get("count"))
    for row in data.get("result", {}).get("hits", [])[:4]:
        print("  ", row.get("path", "")[:90], "|", row.get("snippet", "")[:120])
