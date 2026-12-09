#!/bin/sh
set -e
cd /srv/deadlock-classic/project/deadlock-classic
python3 -c "import blake3, cryptography; print('deps-ok')"
python3 -m unittest discover -s tests -q 2>&1 | tail -5
grep -E "BytesDownloaded|BytesStaged" /srv/packages/steam-library/steamapps/appmanifest_1422450.acf
du -sh /srv/packages/steam-library/steamapps
date -u +%H:%M:%S
