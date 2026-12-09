R=/srv/deadlock-classic/project/deadlock-classic
S=/srv/deadlock-classic/state/deadlock-classic
cd "$R" || exit 1
runuser -u alacrity -- env HOME=/home/alacrity /srv/deadlock-classic/venv/bin/python -m classic.cli civilian talk --root "$S" --resident civ01 --speaker player --text "Viscous, name one thing you know about yourself from the game files." --match scratch-match-0005
runuser -u alacrity -- env HOME=/home/alacrity /srv/deadlock-classic/venv/bin/python -m classic.cli civilian talk --root "$S" --resident civ01 --speaker bot:alpha --text "Viscous, how do you go cubical when they push you?" --match scratch-match-0005
tail -2 "$S/residents/civ01/knowledge.jsonl"
date -u +%H:%M:%S
