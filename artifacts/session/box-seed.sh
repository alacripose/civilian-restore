R=/srv/deadlock-classic/project/deadlock-classic
G=/srv/packages/steam-library/steamapps/common/Deadlock
S=/srv/deadlock-classic/state/deadlock-classic
cd "$R" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity /srv/deadlock-classic/venv/bin/python -m classic.cli civilian seed \
  --root "$S" --resident civ01 --hero haze --localization "$G/game/citadel/resource/localization" \
  --body debian-proton --match match-0004 2>&1 | tail -20
echo "--- store readback ---"
find "$S" -name "*.jsonl" | head -5
wc -l "$S"/civ01/knowledge.jsonl 2>/dev/null || find "$S" -name knowledge.jsonl -exec wc -l {} +
date -u +%H:%M:%S
