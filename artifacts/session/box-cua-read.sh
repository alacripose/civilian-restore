echo "=== STATUS.md ==="
head -30 /opt/cua-driver/STATUS.md
echo "=== README head ==="
head -24 /opt/cua-driver/README.md
echo "=== deploy ==="
ls /opt/cua-driver/deploy | head -10
echo "=== service units ==="
systemctl list-unit-files 2>/dev/null | grep -iE "cua|axis|popit|secure" | head -6
echo "=== ingest ==="
ls /srv/ingest/family-prose | head -8
date -u +%H:%M:%S
