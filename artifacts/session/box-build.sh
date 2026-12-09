#!/bin/sh
G=/srv/packages/steam-library/steamapps/common/Deadlock
cat "$G/game/steam.inf" 2>/dev/null
echo ---
ls -l "$G/game/bin/win64/deadlock.exe"
ls "$G/game/bin/win64" | wc -l
date -u +%H:%M:%S
