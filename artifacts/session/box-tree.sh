#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
ls "$G" | head -8
echo ---
ls "$G/game/bin" 2>/dev/null
echo ---
ls "$G/game/bin/win64" 2>/dev/null | grep -iE "deadworks|deadlock|citadel" | head
ls "$G/game/bin/linuxsteamrt64" 2>/dev/null | grep -iE "deadworks|deadlock|citadel" | head
echo ---
ls "$G/game/citadel/maps" 2>/dev/null | head -5
echo ---
du -sh "$G"
date -u +%H:%M:%S
