#!/bin/bash
# Runs on the Windows side. Stages two files the RealVNC viewer and the ssh tunnel need, in a
# restricted temp folder outside the project: the ssh identity and the obfuscated VNC password.
# It never prints either file's bytes.
set -eu
TMPDIR_WIN="/c/Users/ala/AppData/Local/Temp/civilian-vnc"
mkdir -p "$TMPDIR_WIN"
wsl.exe -d Debian -e bash -lc 'cat /root/m0/id_ed25519' > "$TMPDIR_WIN/id_ed25519"
wsl.exe -d Debian -e bash -lc 'ssh -o BatchMode=yes -o StrictHostKeyChecking=no -i /root/m0/id_ed25519 root@192.168.0.15 cat /root/.vnc/view.pass' > "$TMPDIR_WIN/view.pass"
chmod 600 "$TMPDIR_WIN/id_ed25519" "$TMPDIR_WIN/view.pass"
echo "== staged"; ls -l "$TMPDIR_WIN"
echo "== digests"; sha256sum "$TMPDIR_WIN/id_ed25519" "$TMPDIR_WIN/view.pass" | cut -c1-16,67-
