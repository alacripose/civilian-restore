SRC=/srv/deadlock-classic/state/deadlock-classic/residents/civ01
DST=/srv/beings/civ01
mkdir -p "$(dirname "$DST")"
if [ ! -d "$DST" ]; then
  cp -a "$SRC" "$DST"
  echo "copied $SRC -> $DST"
else
  echo "being root already present: $DST"
fi
chown -R alacrity:alacrity /srv/beings
echo "=== being root ==="
ls -l "$DST" | head -6
wc -l "$DST/knowledge.jsonl" 2>/dev/null
echo "=== program adapter link ==="
rm -rf "$SRC"
ln -s "$DST" "$SRC"
ls -ld "$SRC"
echo "=== same records through both paths ==="
sha256sum /srv/beings/civ01/knowledge.jsonl "$SRC/knowledge.jsonl" 2>/dev/null
echo "=== kinds ==="
python3 -c 'import json,collections,pathlib;p=pathlib.Path("/srv/beings/civ01/knowledge.jsonl");print(dict(collections.Counter(json.loads(l).get("kind") for l in p.read_text(encoding="utf-8",errors="replace").splitlines())))'
date -u +%H:%M:%S
