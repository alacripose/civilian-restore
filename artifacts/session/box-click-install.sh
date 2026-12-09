#!/bin/sh
set -e
export DISPLAY=:0
export XAUTHORITY=/home/alacrity/.Xauthority
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority xdotool mousemove 640 470 click 1
sleep 2
import -window root /tmp/install-pick.png
runuser -u alacrity -- env HOME=/home/alacrity DISPLAY=:0 XAUTHORITY=/home/alacrity/.Xauthority xdotool mousemove 577 587 click 1
sleep 6
import -window root /tmp/install-start.png
sleep 20
import -window root /tmp/install-progress.png
date -u +%H:%M:%S
ls -l /srv/packages/steam-library/steamapps/ 2>/dev/null | head -5
grep -E '"StateFlags"|"BytesDownloaded"|"BytesToDownload"|"installdir"' /srv/packages/steam-library/steamapps/appmanifest_1422450.acf 2>/dev/null
