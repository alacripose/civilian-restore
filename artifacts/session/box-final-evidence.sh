S=/srv/deadlock-classic/state/deadlock-classic
echo "=== socket ==="
ss -lun | grep 27115
ss -ltn | grep -E "8797|8798"
echo "=== civilian.json ==="
cat "$S/residents/civ01/civilian.json"
echo "=== store kinds ==="
python3 -c "import json,collections,pathlib; k=collections.Counter(json.loads(l).get('kind') for l in pathlib.Path('$S/residents/civ01/knowledge.jsonl').read_text(encoding='utf-8',errors='replace').splitlines()); print(dict(k))"
echo "=== chat rows ==="
grep -c '"kind": "chat"' "$S/residents/civ01/knowledge.jsonl"
date -u +%H:%M:%S
