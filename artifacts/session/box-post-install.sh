#!/bin/sh
set -e
grep -E "StateFlags|BytesDownloaded|BytesToDownload" /srv/packages/steam-library/steamapps/appmanifest_1422450.acf
du -sh /srv/packages/steam-library/steamapps/downloading 2>/dev/null || true
echo ---
G=/srv/packages/steam-library/steamapps/common/Deadlock
ls "$G" 2>/dev/null | head -6
echo ---
ls "$G/game/bin" 2>/dev/null
ls "$G/game/bin/win64" 2>/dev/null | head -6
echo ---
ls "$G/game/citadel/maps" 2>/dev/null | head -6
echo ---
ls "$G/game/citadel/resource/localization" 2>/dev/null | head -6
echo ---
ls /srv/deadlock-classic/project/deadlock-classic/*.pem /srv/deadlock-classic/project/deadlock-classic/*.key /srv/deadlock-classic/project/deadlock-classic/*trust*.json 2>/dev/null
date -u +%H:%M:%S
