G=/srv/packages/steam-library/steamapps/common/Deadlock
for i in 1 2 3 4 5 6; do
  sleep 20
  if ss -lun | grep -q 27115; then echo "udp 27115 OPEN at $(date -u +%H:%M:%S)"; break; fi
  echo "still closed $(date -u +%H:%M:%S)"
done
ss -lun | grep -E "27115|27015" || echo "no udp listener"
pgrep -af "deadlock.exe" | head -2
ls -l "$G/game/citadel/console.log" 2>/dev/null && tail -20 "$G/game/citadel/console.log"
tail -8 /tmp/ge-run.out
date -u +%H:%M:%S
