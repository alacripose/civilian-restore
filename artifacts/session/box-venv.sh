#!/bin/sh
set -e
cd /srv/deadlock-classic/project/deadlock-classic
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3-venv >/dev/null 2>&1 || DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3.13-venv >/dev/null 2>&1 || true
rm -rf /srv/deadlock-classic/venv
python3 -m venv /srv/deadlock-classic/venv
/srv/deadlock-classic/venv/bin/pip install -q --upgrade pip
/srv/deadlock-classic/venv/bin/pip install -q -r requirements.txt cryptography
/srv/deadlock-classic/venv/bin/python -c "import blake3, cryptography; print('deps-ok')"
/srv/deadlock-classic/venv/bin/python -m unittest discover -s tests -q 2>&1 | tail -4
grep -E "BytesDownloaded|BytesStaged" /srv/packages/steam-library/steamapps/appmanifest_1422450.acf
date -u +%H:%M:%S
