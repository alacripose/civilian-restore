echo "=== host ==="
hostname; uptime | cut -c1-90
echo "=== listeners ==="
ss -lun | grep -E "27115|27131" || echo "no engine udp"
ss -ltn | grep -E "8797|8798" || echo "no host ports"
echo "=== cloudflared ==="
pgrep -a cloudflared | head -3 || echo "no cloudflared"
echo "=== host.json url ==="
python3 -c "import json;d=json.load(open('/srv/deadlock-classic/session/host.json'));print(d.get('url'));print('session',d.get('session_id'));print('map',d.get('map'))" 2>/dev/null || echo "no host.json"
echo "=== engine process ==="
pgrep -af "deadlock.exe" | head -2 | cut -c1-140 || echo "no engine process"
echo "=== civilian store ==="
python3 -c "import json,collections,pathlib; p=pathlib.Path('/srv/deadlock-classic/state/deadlock-classic/residents/civ01/knowledge.jsonl'); k=collections.Counter(json.loads(l).get('kind') for l in p.read_text(encoding='utf-8',errors='replace').splitlines()); print(dict(k))"
date -u +%H:%M:%S
