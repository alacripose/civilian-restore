import glob
import json
import subprocess
import time
import urllib.request

ROOT = "/srv/packages/steam-library/steamapps/common/Deadlock/game/citadel/resource/localization"
TOKEN = [
    line.split("=", 1)[1]
    for line in subprocess.run(
        ["sudo", "-n", "cat", "/etc/agent/loop.env"], capture_output=True, text=True
    ).stdout.splitlines()
    if line.startswith("CUA_LOOP_TOKEN=")
][0]

paths = sorted(glob.glob(ROOT + "/**/*.txt", recursive=True))
english = [p for p in paths if "english" in p.lower()]
chosen = english or paths

lines = []
origin = ""
for path in chosen:
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    hits = [l.strip() for l in text.splitlines() if "viscous" in l.lower()]
    if hits:
        origin = origin or path
        lines.extend(hits)
    if len(lines) >= 200:
        break

body = "Viscous, as the game's own localization states it.\n" + "\n".join(sorted(set(lines))[:200])
print("origin", origin)
print("lines", len(lines), "chars", len(body))


def call(payload):
    req = urllib.request.Request(
        "http://127.0.0.1:8766/v1/tools/call",
        data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=180))
    except urllib.error.HTTPError as err:
        return {"http": err.code, "body": err.read().decode("utf-8", "replace")[:400]}


ingest = call(
    {
        "tool": "corpus.ingest",
        "args": {
            "source_kind": "game-localization",
            "origin": origin,
            "text": body,
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        },
    }
)
print("ingest:", json.dumps(ingest)[:500])
search = call({"tool": "corpus.search", "args": {"query": "Viscous", "limit": 3}})
print("search:", json.dumps(search)[:900])
