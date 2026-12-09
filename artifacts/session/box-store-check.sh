echo "=== being root ==="
ls -la /srv/beings/civ01 2>/dev/null | head -10
echo "=== state tree ==="
ls -la /srv/deadlock-classic/state/deadlock-classic 2>/dev/null | head -12
ls -la /srv/deadlock-classic/state 2>/dev/null | head -8
echo "=== every knowledge.jsonl on the box ==="
find /srv /home/alacrity -name "knowledge.jsonl" -o -name "*.jsonl" -path "*civ01*" 2>/dev/null | head -20
echo "=== residents dirs ==="
find /srv -maxdepth 6 -type d -name "residents" 2>/dev/null | head
date -u +%H:%M:%S
