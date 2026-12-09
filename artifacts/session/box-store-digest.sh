S=/srv/deadlock-classic/state/deadlock-classic/residents/civ01
echo "--- b3sum ---"
command -v b3sum || echo "b3sum-absent"
[ -x "$(command -v b3sum)" ] && b3sum "$S/knowledge.jsonl" || sha256sum "$S/knowledge.jsonl"
echo "--- counts ---"
python3 -c "import json,collections; k=collections.Counter(); s=collections.Counter(); [ (k.update([r.get('kind')]), s.update([r.get('speaker')])) for r in (json.loads(l) for l in open('$S/knowledge.jsonl',encoding='utf-8',errors='replace')) ]; print(json.dumps({'kinds':dict(k),'speakers':dict(s),'rows':sum(k.values())},sort_keys=True))"
echo "--- store files ---"
ls -l "$S" | head -8
date -u +%H:%M:%S
