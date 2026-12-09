for f in /tmp/*.log; do
  if grep -ql "loaddll" "$f" 2>/dev/null; then echo "== $f"; grep "Loaded L" "$f" | tail -5; echo "--- tail ---"; tail -6 "$f"; fi
done
ls -l /tmp/dw-t2.out && tail -6 /tmp/dw-t2.out
date -u +%H:%M:%S
