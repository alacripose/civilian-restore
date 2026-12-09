#!/bin/sh
R=/srv/deadlock-classic/project/deadlock-classic
echo "--- server state ---"
ss -lun | grep -E "2713[0-9]" || echo "no scratch udp listeners"
pgrep -af "deadworks|wineserver" | head -5 || true
echo "--- copy provenance ---"
ls -a "$R" | head -18
echo "--- WSL references in the copy ---"
grep -rIl "wsl.exe\|/mnt/c/\|Microsoft\\\\WindowsApps" "$R" --include="*.py" --include="*.json" --include="*.md" 2>/dev/null | head -10
echo "--- config ---"
sed -n '1,40p' "$R/classic/config.py" 2>/dev/null
echo "--- git ---"
cd "$R" && git status --short 2>/dev/null | head -5 && git rev-parse --short HEAD 2>/dev/null
du -sh "$R" /srv/deadlock-classic/state
date -u +%H:%M:%S
