#!/bin/sh
tail -40 /srv/deadlock-classic/session/server-27115.log 2>/dev/null
echo ---
ls -l /srv/deadlock-classic/session/
date -u +%H:%M:%S
