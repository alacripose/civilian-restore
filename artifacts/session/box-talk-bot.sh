R=/srv/deadlock-classic/project/deadlock-classic
S=/srv/deadlock-classic/state/deadlock-classic
cd "$R" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity /srv/deadlock-classic/venv/bin/python -m classic.cli civilian talk --root "$S" --resident civ01 --speaker bot:warden --text "Viscous, that cube dodge was clean - how do you keep your goo stacked?" --match scratch-match-0005
tail -1 "$S/residents/civ01/knowledge.jsonl"
date -u +%H:%M:%S
