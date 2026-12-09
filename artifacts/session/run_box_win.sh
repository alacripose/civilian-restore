#!/bin/sh
# usage: sh artifacts/session/run_box_win.sh <box-script> [remote-file-to-pull]
set -e
src="$1"
pull="$2"
key="/c/Users/ala/AppData/Local/Temp/boxkey2"
b64=$(base64 -w0 "$src")
ssh -i "$key" -o BatchMode=yes -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@192.168.0.15 \
  "echo $b64 | base64 -d > /tmp/box-step.sh && sh /tmp/box-step.sh"
if [ -n "$pull" ]; then
  scp -q -i "$key" -o BatchMode=yes -o StrictHostKeyChecking=no \
    root@192.168.0.15:"$pull" "artifacts/session/$(basename "$pull")"
fi
