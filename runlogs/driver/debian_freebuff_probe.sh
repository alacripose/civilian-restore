#!/bin/bash
# Runs on the Debian machine. Finds the Linux Desktop artifact Freebuff publishes.
set -u
echo "== /download"
curl -sL -m 15 https://freebuff.com/download | grep -oE 'https://[^"'"'"' ]+\.(AppImage|deb|tar\.gz|zip)' | sort -u | head -10
echo "== homepage hrefs naming download"
curl -sL -m 15 https://freebuff.com/ | grep -oE 'href="[^"]*download[^"]*"' | sort -u | head -20
echo "== desktop api"
curl -sL -m 15 https://freebuff.com/api/download/desktop | head -c 500
echo
echo "== releases api"
curl -sL -m 15 https://freebuff.com/api/releases | head -c 500
echo
