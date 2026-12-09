import glob
import json
import re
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

for path in sorted(glob.glob("/opt/cua-driver/tools/*.py")):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    if "speech-act" not in text and "shape:" not in text:
        continue
    print("==", path)
    for line in text.splitlines():
        if re.search(r"(speech-act|shape:|SHAPE|ACT_)", line) and len(line) < 160:
            print("  ", line.strip())

req = urllib.request.Request(
    "http://127.0.0.1:8766/v1/tools/call",
    data=json.dumps({"tool": "corpus.search", "args": {"query": "citadel_gc_hero_names", "limit": 5}}).encode(),
    headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"},
    method="POST",
)
try:
    print("index check:", json.dumps(json.load(urllib.request.urlopen(req, timeout=120)))[:600])
except urllib.error.HTTPError as err:
    print("index check http", err.code, err.read().decode()[:300])
