#!/bin/bash
# Runs on the physical Debian machine. Which capture tools exist, is the network up, is there room.
set -u
for b in xwd convert magick ffmpeg maim scrot import grim spectacle ksnip; do
  command -v "$b" >/dev/null && echo "have:$b"
done
echo "== network"
curl -s -m 8 -o /dev/null -w "freebuff.com:%{http_code}\n" https://freebuff.com/ 2>&1
curl -s -m 8 -o /dev/null -w "download:%{http_code}\n" -L https://freebuff.com/api/desktop/download/linux-appimage 2>&1
echo "== disk"
df -h /home | tail -1
echo "== os"
. /etc/os-release && echo "$PRETTY_NAME"
