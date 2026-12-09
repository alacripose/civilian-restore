#!/bin/sh
S=/home/alacrity/.steam/debian-installation
CP=/srv/packages/steam-library/steamapps/compatdata/1422450
echo "--- userdata ---"
ls "$S/userdata" 2>/dev/null
ls "$S/userdata"/*/config/shortcuts.vdf 2>/dev/null || echo "no shortcuts.vdf"
echo "--- steamclient dlls in prefix ---"
find "$CP/pfx/drive_c" -maxdepth 4 -iname "steamclient*.dll" 2>/dev/null | head -5
find "/srv/packages/steam-library/steamapps/common/Proton 9.0 (Beta)" -iname "steamclient64*" 2>/dev/null | head -5
echo "--- steam pipe ---"
find "$S" -maxdepth 1 -iname "*pipe*" 2>/dev/null
ls -l "$S/config/config.vdf" 2>/dev/null
echo "--- compat tool mapping ---"
grep -A3 -i "CompatToolMapping" "$S/config/config.vdf" 2>/dev/null | head -12
date -u +%H:%M:%S
