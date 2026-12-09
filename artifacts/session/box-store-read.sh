S=/srv/deadlock-classic/state/deadlock-classic
D="$S/residents/civ01"
ls -l "$D"
echo "--- last 3 knowledge rows ---"
tail -3 "$D/knowledge.jsonl" | cut -c1-400
echo "--- learned vs localization counts ---"
grep -c '"localization"' "$D/knowledge.jsonl" 2>/dev/null
grep -c '"conversation"\|"dialogue"\|"player"' "$D/knowledge.jsonl" 2>/dev/null
echo "--- signature files ---"
ls -l "$D"/*.sig "$D"/*signature* 2>/dev/null || echo "no separate sig files"
date -u +%H:%M:%S
